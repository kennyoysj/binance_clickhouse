import logging

from quantguard.exchange.binance.binance import BinanceUnion
from quantguard.exchange.okx.union import Union as OKXUnion
from quantguard.exchange.gate.ufutures import UFutures as GATEUFutures
from quantguard.config.account import Account, ExchangeName, MarketType
from quantguard.exchange.exchange import Exchange
from quantguard.config import settings

logger = logging.getLogger(__name__)


class Worker:
    def __init__(self, account: Account, work_type="producer"):
        if account is not None:
            self.name = account.name
            self.account: Account = account
            self.exchange: Exchange = self.create_exchange(account, work_type)
            self.work_type = work_type

    def create_exchange(self, account: Account, work_type) -> Exchange:
        config = {
            "apiKey": account.access_key,
            "secret": account.secret_key,
            "enableRateLimit": True,
            "work_type": work_type
        }
        # # 如果设置了代理，添加到配置中
        if settings.PROXY_URL:
            config["proxies"] = {
                "http": settings.PROXY_URL,
                "https": settings.PROXY_URL,
            }

        # 目前可能只有okx需要
        if account.passphrase:
            config["password"] = account.passphrase

        if account.exchange == ExchangeName.OKX.value:
            return OKXUnion(account.name, config)
        if account.exchange == ExchangeName.BINANCE.value:
            return BinanceUnion(account.name, config)

        elif account.exchange == ExchangeName.GATE.value:
            if account.market == MarketType.UFUTURES.value:
                return GATEUFutures(account.name, config)
        raise Exception(f"account {account.name} exchange {account.exchange} market {account.market} not supported")

    async def run(self, func: callable):
        await func()
