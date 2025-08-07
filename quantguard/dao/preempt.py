from quantguard.dao.clickhouse import ClickHouseConnector
from dataclasses import dataclass, asdict

from datetime import datetime

import logging

logger = logging.getLogger(__name__)

db = ClickHouseConnector()


@dataclass
class Preempt:
    name: str  # 账户名
    occupancy_marker: str
    ts: int  # 上一次抢占时间

    def to_dict(self):
        return asdict(self)

    @classmethod
    def __tablename__(self):
        return "preempt"


class PreemptDao:
    @staticmethod
    def try_acquire_task(name: str, occupancy_marker: str, timeout_seconds=20) -> bool:
        """
        简化版任务抢占
        逻辑：如果记录不存在/已过期/被当前标记占用 -> 抢占成功
        :return: True=抢占成功，False=抢占失败
        """
        current = PreemptDao.get_current_preempt(name)
        now_ts = int(datetime.now().timestamp())

        # CASE 1: 无记录或已过期 -> 直接抢占
        if not current or current.occupancy_marker == occupancy_marker or (now_ts - current.ts) > timeout_seconds:
            return PreemptDao.atomic_upsert(name, occupancy_marker, timeout_seconds)

        # CASE 3: 被其他标记占用且未过期 -> 抢占失败
        return False

    @staticmethod
    def get_current_preempt(name: str) -> Preempt | None:
        """查询当前Preempt记录"""
        query = f"""
            SELECT occupancy_marker, ts 
            FROM {Preempt.__tablename__()} FINAL
            WHERE name = %(name)s
            LIMIT 1
            """
        try:
            result = db.origin_execute(query, {'name': name})
            if result:
                marker, ts = result[0]
                return Preempt(name=name, occupancy_marker=marker, ts=ts)
            return None
        except Exception as e:
            logger.error(f"查询Preempt记录失败: {name} - {e}")
            return None

    @staticmethod
    def atomic_upsert(name: str, marker: str, timeout_sec=20) -> bool:
        """真正的原子化抢占操作（包含INSERT和UPDATE）"""
        query = f"""
        INSERT INTO {Preempt.__tablename__()} (name, occupancy_marker, ts, _version)
        SELECT 
            %(name)s,
            %(marker)s,
            toUnixTimestamp(now()),
            if(
                (SELECT _version FROM {Preempt.__tablename__()} FINAL 
                 WHERE name = %(name)s LIMIT 1),
                (SELECT _version + 1 FROM {Preempt.__tablename__()} FINAL 
                 WHERE name = %(name)s LIMIT 1),
                1
            )
        WHERE NOT EXISTS (
            SELECT 1 FROM {Preempt.__tablename__()} FINAL 
            WHERE name = %(name)s 
            AND occupancy_marker != '' 
            AND ts > toUnixTimestamp(now()) - %(timeout)s
        )
        """
        logger.info(query)
        try:
            affected = db.origin_execute(query, {
                'name': name,
                'marker': marker,
                'timeout': timeout_sec
            })
            return affected > 0
        except Exception as e:
            logger.error(f"原子抢占失败: {name} - {e}")
            return False
