from quantguard.dao.clickhouse import ClickHouseConnector
from clickhouse_driver.errors import Error as ClickhouseError
import logging
from dataclasses import dataclass, asdict, fields

loggger = logging.getLogger(__name__)

db = ClickHouseConnector()


@dataclass
class Balance:
    name: str
    exchange: str
    market_type: str
    asset: str
    total: float
    available: float
    frozen: float
    borrowed: float
    unrealized_pnl: float
    price: float
    ts: int
    info: str
    created_at: int
    u_time: int
    c_time: int

    def to_dict(self):
        return asdict(self)

    @classmethod
    def __tablename__(self):
        return "balance"

    @classmethod
    def __snapshot_tablename__(self):
        return "balance_snapshot"


class BalanceDao:
    columns = [f.name for f in fields(Balance)]
    @staticmethod
    def insert(balance: Balance) -> bool:
        query = f"""
        INSERT INTO {Balance.__tablename__()}
        (name, exchange, market_type,asset, total, available, frozen, borrowed, unrealized_pnl, price, ts, info, created_at, u_time, c_time)
        VALUES
        """
        params = build_inster_params(balance=balance)
        sql = f"{query} {params}"
        try:
            db.execute(sql)
            return True
        except ClickhouseError as e:
            logging.error(f"insert balance sql: {sql}, error: {e}")
        except Exception as e:
            logging.error(
                f"insert balance sql: {sql}, an unexpected error occurred: {e}"
            )
        return False

    @staticmethod
    def insert_batch(balances: list[Balance]) -> bool:
        if len(balances) == 0:
            return True
        insert = f"INSERT INTO {Balance.__tablename__()} ({','.join(BalanceDao.columns)}) VALUES"
        db.execute(insert, [asdict(p) for p in balances])
        return True

    @staticmethod
    def insert_snapshot_batch(balances: list[Balance]) -> bool:
        if len(balances) == 0:
            return True
        insert = f"INSERT INTO {Balance.__snapshot_tablename__()} ({','.join(BalanceDao.columns)}) VALUES"
        db.execute(insert, [asdict(p) for p in balances])
        return True

    @staticmethod
    def delete_not_exist(balances: list[Balance]) -> bool:
        if len(balances) == 0:
            return True
        values = []

        for item in balances:
            values.append(f"('{item.name}', '{item.exchange}', '{item.market_type}', '{item.asset}')")

        delete_sql = f"""
               ALTER TABLE {Balance.__tablename__()} DELETE 
               WHERE (name, exchange, market_type, asset) IN ({','.join(values)})
               """

        db.execute(delete_sql)
        return True

    @staticmethod
    def get_by_name(name: str) -> list[Balance]:
        query = f"SELECT {','.join(BalanceDao.columns)} FROM {Balance.__tablename__()} FINAL WHERE name = '{name}'"

        result = db.execute(query)
        balances = []
        for row in result:
            balances.append(Balance(*row))
        return balances

    @staticmethod
    def insert_snapshot(balance: Balance):
        query = f"""
        INSERT INTO {Balance.__snapshot_tablename__()}
        (name, exchange, market_type, asset, total, available, frozen, borrowed, unrealized_pnl, price, ts, info, created_at, u_time, c_time)
        VALUES
        """
        params = build_inster_params(balance=balance)
        sql = f"{query} {params}"
        try:
            db.execute(sql)
            return True
        except ClickhouseError as e:
            logging.error(f"insert snapshot balance sql: {sql}, error: {e}")
        except Exception as e:
            logging.error(
                f"insert snapshot balance sql: {sql}, an unexpected error occurred: {e}"
            )
        return False

    @staticmethod
    def get_snapshot_by_name(name: str) -> Balance:
        query = f"SELECT * FROM {Balance.__snapshot_tablename__()} WHERE name = %(name)s FINAL"
        result = ClickHouseConnector.execute(query, {"name": name})
        if result:
            return Balance(*result[0])
        return None

    @staticmethod
    def get_snapshot_by_name_and_ts(name: str, since: int) -> list[Balance]:
        query = f"SELECT * FROM {Balance.__snapshot_tablename__()} WHERE name = %(name)s AND ts >= %(ts)s FINAL"
        result = ClickHouseConnector.execute(query, {"name": name, "ts": since})
        return [Balance(*row) for row in result]


def build_inster_params(balance: Balance):
    return (
        balance.name,
        balance.exchange,
        balance.market_type,
        balance.asset,
        balance.total,
        balance.available,
        balance.frozen,
        balance.borrowed,
        balance.unrealized_pnl,
        balance.price,
        balance.ts,
        balance.info,
        balance.created_at,
        balance.u_time,
        balance.c_time
    )
