from dataclasses import dataclass
import time
from typing import List
from quantguard.dao.clickhouse import ClickHouseConnector


@dataclass
class FundingFee:
    name: str
    exchange: str
    base_asset: str
    quote_asset: str
    ddl: int  # 到期时间
    period: int  # 结算周期（秒）
    value: float  # 资金费率值
    c_time: int

    @staticmethod
    def batch_insert(funding_fees: List['FundingFee']) -> bool:
        """批量插入资金费率数据到数据库"""
        if not funding_fees:
            return

        current_time = int(time.time() * 1000)
        values = []
        for fee in funding_fees:
            values.append(
                f"('{fee.exchange}', '{fee.base_asset}', '{fee.quote_asset}', {fee.ddl}, {fee.period}, {fee.value}, {fee.c_time if fee.c_time > 0 else current_time})")

        query = f"""
        INSERT INTO quantguard.funding_fee 
        (exchange, base_asset, quote_asset, ddl, period, value, c_time)
        VALUES {','.join(values)}
        """

        try:
            ClickHouseConnector().execute(query)
        except Exception as e:
            raise Exception(f"Error inserting funding fees: {e}")
        return True
