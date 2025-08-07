import logging

import numpy as np
import pandas as pd
from quantguard.config.account import init_account
from quantguard.worker.worker import Worker
from quantguard.config import settings
from quantguard.dao.clickhouse import ClickHouseConnector

logger = logging.getLogger(__name__)

DEFAULT_PORTFOLIO = """
    WITH
        '{time_format}' AS date_format,
        array({accounts}) as accounts,  
        IF('{time_format}'='%Y-%m-%d', 1, 24) as hours,
        basic_asset_record AS (
                SELECT
                    date,
                    total as asset,
                    transfer
                FROM
                (
                       SELECT 
                           CASE
                             WHEN hours = 1 THEN formatDateTime(toDate('{begin}') + number, date_format) 
                             WHEN hours = 24 THEN formatDateTime(toDateTime('{begin}') + number * 3600, date_format)    
                           END AS date
                       FROM (SELECT arrayJoin(range(0, 365 * 20 * hours  + 1)) AS number) 
                       WHERE
                           CASE 
                            WHEN hours = 1 THEN toDate('{begin}') + number <= toDate(now()) 
                            WHEN hours = 24 THEN toDateTime('{begin}') + number * 3600 <= toDateTime(now())
                           END
                ) day
                LEFT JOIN
                (
                        SELECT day, avg(total) AS total
                        FROM
                        (
                            SELECT
                                formatDateTime(toDateTime(created_at / 1000), date_format) AS day,
                                sum(total * price) AS total
                            FROM balance_snapshot
                            FINAL
                            WHERE name IN accounts
                            GROUP BY day, created_at
                        ) GROUP BY day
                ) balance on day.date = balance.day
                LEFT JOIN
                (
                        select
                            formatDateTime(toDateTime(created_at / 1000), date_format) as day,
                            sum(IF(ledger_type == 'transfer_out', -1 * amount, amount)) as transfer
                        from ledger final
                            where name in accounts and asset = 'USDT' and ledger_type in ('transfer_out', 'transfer_in')
                        group by day
                ) ledger on day.date = ledger.day
        )
    
    select date, asset, transfer from quantguard.portfolio_share final 
    where date <= formatDateTime(toDate('{begin}') - INTERVAL 1 day, date_format) 
    and portfolio = '{portfolio}' order by date
    
    UNION ALL
    
    select 
        date, 
        ifNull(asset, 0) as asset,
        ifNull(transfer, 0) as transfer
    from basic_asset_record order by date
"""

DEFAULT_BEGIN = "2025-03-23"
TIME_DAILY = "%Y-%m-%d"
TIME_HOURLY = "%Y-%m-%d %H:00:00"

QUERY_ARGS = {
    "mm-gate-daniel": {
        "time_format": TIME_DAILY,
        "begin": DEFAULT_BEGIN,
        "portfolio": 'mm-gate-daniel',
        "accounts": ",".join([f"'{row}'" for row in ['gate-danielbot01']]),
    },
    "misprice-daniel": {
        "time_format": TIME_DAILY,
        "begin": DEFAULT_BEGIN,
        "portfolio": 'misprice-daniel',
        "accounts": ",".join([f"'{row}'" for row in ['gate-daniel-song', 'okx-daniel-song']]),
    },
    "okx-show": {
        "time_format": TIME_DAILY,
        "begin": '2024-11-13',
        "portfolio": 'okx-show',
        "accounts": ",".join([f"'{row}'" for row in ['okx-show']]),
    },

    "okx-danielbot-hourly": {
        "time_format": TIME_HOURLY,
        "begin": '2024-11-01',
        "portfolio": 'okx-danielbot',
        "accounts": ",".join([f"'{row}'" for row in ['okx-danielbot']]),
    },
    "okx-danielbot1-hourly": {
        "time_format": TIME_HOURLY,
        "begin": '2024-11-01',
        "portfolio": 'okx-danielbot1',
        "accounts": ",".join([f"'{row}'" for row in ['okx-danielbot1']]),
    },
    "gate-danielbot01-hourly": {
        "time_format": TIME_HOURLY,
        "begin": '2024-11-01',
        "portfolio": 'gate-danielbot01',
        "accounts": ",".join([f"'{row}'" for row in ['gate-danielbot01']]),
    },
}

# 默认将每个账号组成一个 portfolio
# 同名 portfolio 存在不覆盖，上面的配置更高优先级
accounts = init_account()
for name, account in accounts.items():
    if name in QUERY_ARGS:
        continue

    QUERY_ARGS[name] = {
        "time_format": TIME_DAILY,
        "begin": DEFAULT_BEGIN,
        "portfolio": name,
        "accounts": ",".join([f"'{row}'" for row in [name]]),
    }


def _d(val, default):
    if pd.isna(val):
        return default
    if np.isinf(val):
        return default
    return val


class ShareWorker(Worker):
    def __init__(self, portfolio):
        super().__init__(None, settings.CRONTABS.BILL_SUMMARY)
        self.portfolio = portfolio

    async def run(self):
        logger.info(f"start generate shares worker")
        await super().run(self.start)

    def __match_portfolio(self, portfolio):
        if self.portfolio == "*":
            return True
        elif self.portfolio == portfolio:
            return True
        return False

    async def start(self):
        for portfolio, args in QUERY_ARGS.items():
            if not self.__match_portfolio(portfolio):
                continue

            query = DEFAULT_PORTFOLIO.format(**args)
            try:
                await self.sync_portfolio(portfolio, query)
            except Exception as e:
                raise e
                logger.error(e)

    async def sync_portfolio(self, portfolio, query):
        db = ClickHouseConnector()
        result = db.execute(query)
        df = pd.DataFrame(result, columns=['date', 'asset', 'transfer'])
        df['shares'] = 0
        df['net'] = 0.0
        first_not_zero_index = (df['asset'].notna() & (df['asset'] != 0)).idxmax()

        def rolling_back_first_valid(df, i, column):
            value = df.at[i, column]
            if value == 0 or pd.isna(value):
                for j in range(i - 1, -1, -1):
                    prev_value = df.at[j, column]
                    if prev_value != 0 and not pd.isna(prev_value):
                        return prev_value
                return 0
            return value

        for i in range(len(df)):
            df.at[i, 'asset'] = df.at[i, 'asset'] if df.at[i, 'asset'] != 0 else \
                rolling_back_first_valid(df, i, 'asset')

        for i in range(len(df)):
            if i < first_not_zero_index:
                continue
            if i == first_not_zero_index:
                df.at[i, 'shares'] = int(
                    _d(df.at[i, 'asset'] if df.at[i, 'transfer'] == 0 else df.at[i, 'transfer'], 0))
            else:
                previous_asset = df.at[i - 1, 'asset']
                previous_shares = df.at[i - 1, 'shares']
                transfer = df.at[i, 'transfer']

                df.at[i, 'shares'] = int(_d(previous_shares + (transfer / (previous_asset / previous_shares)), 0))
            df.at[i, 'net'] = df.at[i, 'asset'] / df.at[i, 'shares']
        df = df.dropna()

        if len(df) == 0:
            return

        msg = f"generate shares for portfolio {portfolio} " \
              f"first_day:{df.at[first_not_zero_index, 'date']}" \
              f"\n{df.head(10)} \n{df.tail(50).to_string()}"
        logger.info(msg)

        table_name = "quantguard.portfolio_share"
        insert_statements = []
        for _, row in df.iterrows():
            sql = f"('{portfolio}', '{row['date']}', {row['asset']}, {row['transfer']}, {row['shares']}, {row['net']})"
            insert_statements.append(sql)

        pre = f"INSERT INTO {table_name} (portfolio, date, asset, transfer, shares, net) VALUES "
        sql = pre + ",".join(insert_statements)
        logger.info(sql)
        db.execute(f"ALTER table {table_name} DELETE WHERE portfolio = '{portfolio}'")
        ret = db.execute(sql)
        msg = f"insert or update {len(df)}(memory):{ret}(returns) shares for portfolio {portfolio}"
        logger.info(msg)
