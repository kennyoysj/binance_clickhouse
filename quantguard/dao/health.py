
from quantguard.dao.clickhouse import ClickHouseConnector
from dataclasses import dataclass, asdict

import logging

logger = logging.getLogger(__name__)

db = ClickHouseConnector()


@dataclass
class Health:
    name: str   # 账户名
    status: str  # 完成状态
    ts: int  # 心跳任务时间

    def to_dict(self):
        return asdict(self)

    @classmethod
    def __tablename__(self):
        return "health"


class HealthDao:
    @staticmethod
    def upsert_health(name: str, status: str, ts: int) -> bool:
        """
            心跳任务完成情况
        """
        table = Health.__tablename__()

        query = f"""
                INSERT INTO {table} (name, status, ts)
                values ('{name}', {status}, '{ts}')
                """
        try:
            db.execute(query)
            return True
        except Exception as e:
            logger.error(
                f"Upsert failed for {name}@{ts}. "
                f"Error: {str(e)}\nQuery: {query}"
            )
            return False


    @staticmethod
    def get_health_list_by_name_time(name: str, start_ts: int, end_ts: int) -> list[Health]:
        columns = "name, status, ts"
        table = Health.__tablename__()
        query = f"""
                select {columns} from {table} FINAL 
                WHERE name = '{name}' AND ts < {end_ts} and ts > {start_ts}
                """
        result = db.execute(query)
        ress = []
        for row in result:
            ress.append(Health(*row))
        return ress
