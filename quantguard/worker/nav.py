import logging
import numpy as np
import pandas as pd
from quantguard.config.account import init_account
from quantguard.worker.worker import Worker
from quantguard.config import settings
from quantguard.dao.clickhouse import ClickHouseConnector

logger = logging.getLogger(__name__)

# daniel-readonly
MINUTE_name_SQL = """
WITH
    '{time_format}' AS date_format,
    array({accounts}) as accounts,
    basic_asset_record AS (
        SELECT
            date,
            asset,
            transfer,
            balance.name
        FROM (
            SELECT
                formatDateTime(toDateTime('{start}') + number * 60, date_format) AS date
            FROM (
                SELECT arrayJoin(range(0, {minute_count})) AS number
            )
            WHERE toDateTime('{start}') + number * 60 > toDateTime('{latest}')
              AND toDateTime('{start}') + number * 60 <= now()
        ) minutes
        inner JOIN (
            SELECT
                formatDateTime(toDateTime(created_at / 1000), date_format) AS day,
                sum(total * price) AS asset,
                name
            FROM balance_snapshot FINAL
            WHERE name IN accounts
            GROUP BY day,name
        ) balance ON minutes.date = balance.day 
        LEFT JOIN (
            SELECT
                formatDateTime(ts, date_format) as day,
                sum(IF(type == 'withdraw', -1 * amount, amount)) as transfer,
                name
            FROM transaction
            WHERE  asset_type = 'USDT' AND type in ('deposit', 'withdraw')
            GROUP BY day,name
        ) transaction ON minutes.date = transaction.day and balance.name = transaction.name
    )
SELECT balance.name, date, asset, transfer
FROM basic_asset_record
ORDER BY date, balance.name
"""


DEFAULT_BEGIN = "2025-06-01"
TIME_MINUTELY = "%Y-%m-%d %H:%M:00"

def get_latest_nav_date(db, name):
    sql = f"SELECT max(ts) FROM quantguard.nav WHERE name='{name}'"
    result = db.execute(sql)
    if result and result[0][0]:
        ts = pd.Timestamp(result[0][0])
        if ts <= pd.Timestamp("2010-01-02"):  # 允许一天偏差，确保兼容所有时区
            return None
        return ts
    else:
        return None

def _d(val, default):
    if pd.isna(val):
        return default
    if np.isinf(val):
        return default
    return val

class MinuteNavWorker(Worker):
    def __init__(self, name):
        super().__init__(None, settings.CRONTABS.BILL_SUMMARY)
        self.name = name
        self.accounts = init_account()
        self.db = ClickHouseConnector()
        print(self.accounts)

    async def run(self):
        logger.info(f"Start generate share worker for {self.name}")
        await super().run(self.start)

    def __match_name(self, name):
        return self.name == "*" or self.name == name

    async def start(self):
        for name, account in self.accounts.items():
            if not self.__match_name(name):
                continue

            # 获取最大已入库 date
            latest_date = get_latest_nav_date(self.db, name)
            if latest_date is not None:
                start_time = latest_date + pd.Timedelta(minutes=1)
            else:
                start_time = pd.Timestamp(DEFAULT_BEGIN)

            # 结束时间就是当前小时的最近整点
            now = pd.Timestamp.now().floor('H') + pd.Timedelta(hours=1) - pd.Timedelta(minutes=1)
            if start_time > now:
                logger.info(f"No new data to process for {name}, latest_date: {latest_date}")
                continue

            minute_count = int((now - start_time).total_seconds() // 60) + 1
            if minute_count <= 0:
                logger.info(f"No new minutes for {name}")
                continue

            args = {
                "time_format": TIME_MINUTELY,
                "start": start_time.strftime("%Y-%m-%d %H:%M:00"),
                "accounts": ",".join([f"'{row}'" for row in [name]]),
                "minute_count": minute_count,
                "latest": (latest_date.strftime("%Y-%m-%d %H:%M:00") if latest_date is not None else DEFAULT_BEGIN)
            }

            sql = MINUTE_name_SQL.format(**args)
            logger.info(f"SQL for {name}: {sql}")
            result = self.db.execute(sql)
            if not result:
                logger.info(f"No new minute data for {name}")
                continue

            df = pd.DataFrame(result, columns=['name', 'date', 'asset', 'transfer'])
            if df.empty:
                continue

            # 获取上一次的 share, nav, asset 继续递推
            prev_row = self.get_prev_nav_row(name, latest_date)
            share = prev_row.get('share', 0)
            nav = prev_row.get('nav', 1)  # 如果没有历史净值，默认1
            asset = prev_row.get('asset', 0)

            # 份额与净值递推
            share = None  # 用 None 而不是 0
            nav = None
            asset = None

            for i in range(len(df)):
                asset_now = float(df.at[i, 'asset'])
                tr = float(df.at[i, 'transfer'])
                # 初始时特殊处理
                if i == 0 or share in (None, 0, np.nan) or nav in (None, 0, np.nan):
                    # 若 asset_now 合法，则初始化
                    if pd.notna(asset_now) and asset_now > 0:
                        df.at[i, 'share'] = asset_now
                        df.at[i, 'nav'] = 1.0
                        share = asset_now
                        nav = 1.0
                    else:
                        df.at[i, 'share'] = np.nan
                        df.at[i, 'nav'] = np.nan
                else:
                    subscribe = tr if tr > 0 else 0
                    redeem = -tr if tr < 0 else 0
                    subscribe_share = subscribe / nav if nav and nav > 0 else 0
                    redeem_share = redeem / nav if nav and nav > 0 else 0
                    df.at[i, 'share'] = share + subscribe_share - redeem_share
                    if df.at[i, 'share'] > 0:
                        df.at[i, 'nav'] = asset_now / df.at[i, 'share']
                    else:
                        df.at[i, 'nav'] = nav  # 没份额净值就沿用
                    # 滚动变量
                    share = df.at[i, 'share']
                    nav = df.at[i, 'nav']
                    # 打印每步递推
                    print(f"row {i}: asset={asset_now}, subscribe={subscribe},subscribe_share={subscribe_share}. transfer={tr}, share={df.at[i, 'share']}, nav={df.at[i, 'nav']}")

            df = df.dropna()
            if len(df) == 0:
                continue

            self.insert_new_rows(name, df)
            logger.info(f"Inserted {len(df)} rows for {name}")

    def get_prev_nav_row(self, name, latest_date):
        if latest_date is None:
            return {'share': 0, 'nav': 1, 'asset': 0}
        sql = f"SELECT share, nav, asset FROM nav WHERE name='{name}' AND ts='{latest_date.strftime('%Y-%m-%d %H:%M:00')}'"
        result = self.db.execute(sql)
        if result:
            share, nav, asset = result[0]
            return {'share': share, 'nav': nav, 'asset': asset}
        else:
            return {'share': 0, 'nav': 1, 'asset': 0}

    def insert_new_rows(self, name, df):
        table_name = "nav"
        insert_statements = []
        for _, row in df.iterrows():
            # transfer为正则申购，负则赎回
            deposit = float(row['transfer']) if row['transfer'] > 0 else 0
            withdraw = -float(row['transfer']) if row['transfer'] < 0 else 0
            sql = f"('{name}', '{row['date']}', {deposit}, {withdraw}, {row['asset']}, {row['nav']}, {row['share']})"
            insert_statements.append(sql)
        if insert_statements:
            pre = f"INSERT INTO {table_name} (name, ts, deposit, withdraw, asset, nav, share) VALUES "
            sql = pre + ",".join(insert_statements)
            self.db.execute(sql)
