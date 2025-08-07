import logging
from quantguard.worker.worker import Worker
from quantguard.config import settings
from quantguard.config.account import init_account
from quantguard.dao.clickhouse import ClickHouseConnector

logger = logging.getLogger(__name__)

SYNC_TURNOVER = """
    INSERT INTO quantguard.portfolio_turnover
    WITH 
        array({accounts}) as accounts, 
        '{portfolio}' as portfolio
        
    SELECT
        portfolio,
        D as date,
        ord.V AS volume,
        ledger.trade_pnl AS pnl,
        ledger.commission_fee AS commission,
        ledger.funding_fee AS funding
    FROM
    (
        SELECT
            formatDateTime(toDateTime((ts + 28800000) / 1000), '%Y-%m-%d') AS D,
            floor(sum(total_average_price * total_filled_quantity), 0) AS V
        FROM order final
        WHERE name in accounts
        GROUP BY D
    ) AS ord
    FULL OUTER JOIN
    (
        SELECT
            formatDateTime(toDateTime((ts + 28800000) / 1000), '%Y-%m-%d') AS D,
            floor(sum(IF(ledger_type = 'trade_pnl', amount, 0)), 4) AS trade_pnl,
            floor(sum(IF(ledger_type = 'commission_fee', amount, 0)), 4) AS commission_fee,
            floor(sum(IF(ledger_type = 'funding_fee', amount, 0)), 4) AS funding_fee
        FROM ledger final
        WHERE name in accounts
        GROUP BY D
    ) AS ledger ON ord.D = ledger.D
    ORDER BY D ASC
"""

QUERY_ARGS = {}

# 默认将每个账号组成一个 portfolio
# 同名 portfolio 存在不覆盖，上面的配置更高优先级
accounts = init_account()
for name, account in accounts.items():
    if name in QUERY_ARGS:
        continue

    QUERY_ARGS[name] = {
        "sql": SYNC_TURNOVER,
        "accounts": ",".join([f"'{row}'" for row in [name]]),
        "portfolio": name
    }


class TurnoverWorker(Worker):
    def __init__(self, portfolio):
        super().__init__(None, settings.CRONTABS.BILL_SUMMARY)
        self.portfolio = portfolio

    def __match_portfolio(self, portfolio):
        if self.portfolio == "*":
            return True
        elif self.portfolio == portfolio:
            return True
        return False

    async def run(self):
        logger.info(f"start daily sql worker")
        await super().run(self.start)

    async def start(self):
        name = "sync_turnover"
        for portfolio, args in QUERY_ARGS.items():
            if not self.__match_portfolio(portfolio):
                continue
            sql = args["sql"].format(**args)
            db = ClickHouseConnector()
            msg = f"Run SQL for name:{name} portfolio:{portfolio}"
            logger.info(msg)
            logger.info(sql)
            db.execute(sql)
