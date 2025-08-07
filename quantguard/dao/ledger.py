from quantguard.dao.clickhouse import ClickHouseConnector
from clickhouse_driver.errors import Error as ClickhouseError
from dataclasses import dataclass, asdict
from quantguard.common.enums import LedgerType
import logging

loggger = logging.getLogger(__name__)

db = ClickHouseConnector()


@dataclass
class Ledger:
    name: str  # 账户名
    exchange: str  # 交易所
    asset: str  # 统计资产币种
    symbol: str  # 交易对
    ts: int  # 时间戳
    market_type: str  # 交易市场类型
    market_id: str  # 交易所ID
    trade_id: str  # 交易ID
    order_id: str  # 订单ID
    ledger_type: LedgerType  # 账目类型
    amount: float  # 金额
    info: str  # 原始信息
    created_at: int  # 创建时间
    u_time: int
    c_time: int
    def to_dict(self):
        return asdict(self)

    @classmethod
    def __tablename__(self):
        return "ledger"


class LedgerDao:
    columns = 'name,exchange,asset,symbol,ts,market_type,market_id,trade_id,order_id,ledger_type,amount,info,created_at,u_time,c_time'
    @staticmethod
    def insert(ledgers: list[Ledger]) -> bool:
        query = f"""
            INSERT INTO {Ledger.__tablename__()}
            (name, exchange, asset, symbol, ts, market_type, market_id, trade_id, order_id, ledger_type, amount, info, created_at,c_time, u_time)
            VALUES
            """
        params = []
        for ledger in ledgers:
            row = build_insert_params(ledger)
            params.append(f"{row}")
        sql = f"{query} {','.join(params)}"
        try:
            db.execute(sql)
            return True
        except ClickhouseError as e:
            logging.error(f"insert ledger sql: {sql}, error: {e}")
        except Exception as e:
            logging.error(
                f"insert ledger sql: {sql}, an unexpected error occurred: {e}"
            )
        return False

    @staticmethod
    def get_by_market_id(market_id: str, ledger_type: str) -> Ledger:
        query = f"SELECT {LedgerDao.columns} FROM {Ledger.__tablename__()} WHERE market_id = '{market_id}' and ledger_type = '{ledger_type}'"
        result = db.execute(query)
        if result:
            return Ledger(*result[0])
        return None

    @staticmethod
    def get_sum_commission(ledgers: list[Ledger]) -> list:
        if not ledgers or len(ledgers) == 0:
            return []
        values = []
        for item in ledgers:
            values.append(f"('{item.order_id}', '{item.exchange}', '{item.name}')")
        query = f"""
                    SELECT 
                        name,
                        exchange,
                        order_id,
                        SUM(amount) AS amount
                    FROM {Ledger.__tablename__()}
                    where (order_id, exchange, name) IN ({','.join(values)})
                    and ledger_type = '{LedgerType.COMMISSION_FEE.value}'
                    GROUP BY  name, exchange, order_id
--                     HAVING COUNT(*) >= 2
                """
        rows, column_types = db.execute(query, with_column_types=True)
        column_names = [col[0] for col in column_types]  # 提取列名

        # 转换为 list[dict]
        result = [dict(zip(column_names, row)) for row in rows]
        if not result or len(result) == 0:
            return None
        return result

    @staticmethod
    def get_by_order_ids(order_ids: list[str], ledger_type: str, account_name: str) -> list[Ledger]:
        if len(order_ids) == 0:
            return []
        query = (f"SELECT {LedgerDao.columns} FROM {Ledger.__tablename__()} Final "
                 f"WHERE order_id in %(values)s "
                 f"and ledger_type = '{ledger_type}' and name = '{account_name}'")

        try:
            result = db.execute(query, {'values': tuple(order_ids)})
            if result:
                return [Ledger(*x) for x in result]
        except ClickhouseError as e:
            logging.error(f"insert ledger sql: {query}, error: {e}")
        except Exception as e:
            logging.error(
                f"insert ledger sql: {query}, an unexpected error occurred: {e}"
            )
        return []


def build_insert_params(ledger: Ledger) -> str:
    return (
        ledger.name,
        ledger.exchange,
        ledger.asset,
        ledger.symbol,
        ledger.ts,
        ledger.market_type,
        ledger.market_id,
        ledger.trade_id,
        ledger.order_id,
        ledger.ledger_type,
        ledger.amount,
        ledger.info,
        ledger.created_at,
        ledger.c_time,
        ledger.u_time
    )

if __name__ == "__main__":
    query = """
                select name,exchange,order_id, amount from ledger
            """
    row,result = db.execute(query,with_column_types=True)
    loggger.info(result)
