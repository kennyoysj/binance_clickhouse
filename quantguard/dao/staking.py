from dataclasses import dataclass
import time
from typing import List
from quantguard.dao.clickhouse import ClickHouseConnector

@dataclass
class StakingBalance:
    exchange: str
    account: str
    asset: str
    amount: float
    latest_interest: float
    total_interest: float
    apy: float
    timestamp: int

    @staticmethod
    def batch_insert(staking_balances: List['StakingBalance']) -> None:
        """批量插入 staking 数据到数据库"""
        if not staking_balances:
            return
            
        current_time = int(time.time() * 1000)
        values = []
        for balance in staking_balances:
            values.append(
                f"('{balance.exchange}', '{balance.account}', '{balance.asset}', {balance.amount}, "
                f"{balance.latest_interest}, {balance.total_interest}, "
                f"{balance.apy}, {balance.timestamp}, {current_time})"
            )
            
        query = f"""
        INSERT INTO quantguard.staking_balance 
        (exchange, account, asset, amount, latest_interest, total_interest, apy, 
         timestamp, created_at)
        VALUES {','.join(values)}
        """
        
        try:
            ClickHouseConnector().execute(query)
        except Exception as e:
            raise Exception(f"Error inserting staking balances: {e}")
