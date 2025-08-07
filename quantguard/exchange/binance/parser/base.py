from abc import abstractmethod
from re import T
from typing import Type, Any

from quantguard.common.enums import ExchangeName
from quantguard.exchange.message import Message


class BaseParse(Message):

    def get_price(self, asset: str, price: dict) -> float:
        if asset == "USDT":
            each_price = 1.0
        else:
            symbol = asset + "/USDT"
            each_price = float(price.get(symbol, {}).get('lastPrice', 0.0))
        return each_price

    def parse(self) -> list:
        exchange = self.meta.get("exchange")
        market_type = self.meta.get("market_type")
        is_portfolio_margin = self.meta.get("is_portfolio_margin")
        topic = self.topic
        if is_portfolio_margin:  # 是否是统一账号
            if topic.find("http") > -1:
                return self._parse_http_pm_info(exchange, market_type)
            else:
                return self._parse_ws_pm_info(exchange, market_type)
        else:
            if topic.find("http") > -1:
                return self._parse_http_classic_info(exchange, market_type)
            else:
                return self._parse_ws_classic_info(exchange, market_type)

    @staticmethod
    def build_message(clazz: Type[T], info: Any, topic: str, type: str, account_name, is_profile_margin) -> T:
        kwargs = {
            "info": {
                "data": info
            },
            "topic": topic,
            "meta": {
                "exchange": ExchangeName.BINANCE.value,
                "acc": account_name,
                "market_type": type,
                "is_portfolio_margin": is_profile_margin,
            }
        }
        res = clazz(**kwargs)
        return res
    @abstractmethod
    def _parse_http_pm_info(self, exchange: str, market_type: str) -> list:
        raise Exception("method not implemented")

    @abstractmethod
    def _parse_ws_pm_info(self, exchange: str, market_type: str) -> list:
        raise Exception("method not implemented")

    @abstractmethod
    def _parse_http_classic_info(self, exchange: str, market_type: str) -> list:
        raise Exception("method not implemented")

    @abstractmethod
    def _parse_ws_classic_info(self, exchange: str, market_type: str) -> list:
        raise Exception("method not implemented")
