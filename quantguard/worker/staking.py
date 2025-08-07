import logging
from quantguard.config.account import Account
from quantguard.worker.worker import Worker
from quantguard.config import settings
from quantguard.dao.staking import StakingBalance
from quantguard.exchange.okx.union import Union as OKXUnion

logger = logging.getLogger(__name__)

class StakingWorker(Worker):
    """Staking 数据同步 worker"""
    
    def __init__(self, account: Account):
        super().__init__(account, settings.CRONTABS.BILL_SYNC)
        self.name = "staking"
        if account is None:
            # 如果没有指定账户，使用默认的OKX账户
            config = {
                "enableRateLimit": True,
            }
            if settings.PROXY_URL:
                config["proxies"] = {
                    "http": settings.PROXY_URL,
                    "https": settings.PROXY_URL,
                }
            self.exchange = OKXUnion("default", config)
        
    async def run(self):
        logger.info(f"start {self.name} worker")
        await super().run(self.start)
        
    async def start(self):
        try:
            # 获取 ETH staking 数据
            staking_data = await self.exchange.fetch_staking_balance()
            if staking_data:
                # 批量写入数据库
                StakingBalance.batch_insert(staking_data)
                logger.info(f"Successfully synced {len(staking_data)} staking balances")
        except Exception as e:
            logger.error(f"Error syncing staking data: {e}")
