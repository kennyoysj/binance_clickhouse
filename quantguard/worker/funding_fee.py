import logging
from quantguard.config.account import Account, ExchangeName, MarketType
from quantguard.worker.worker import Worker
from quantguard.config import settings
from quantguard.dao.funding_fee import FundingFee
from quantguard.exchange.okx.union import Union as OKXUnion

logger = logging.getLogger(__name__)

class FundingFeeWorker(Worker):
    """资金费率同步 worker"""
    
    def __init__(self, account: Account):
        super().__init__(account, settings.CRONTABS.BILL_SYNC)
        self.name = "funding_fee"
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
            # 获取资金费率数据
            funding_fees = self.exchange.fetch_funding_fee()
            if funding_fees:
                # 批量写入数据库
                FundingFee.batch_insert(funding_fees)
                logger.info(f"Successfully synced {len(funding_fees)} funding fees")
        except Exception as e:
            logger.error(f"Error syncing funding fees: {e}")
            logger.exception(e)
