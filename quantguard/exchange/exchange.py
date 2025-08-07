from asyncio import AbstractEventLoop
from typing import Callable, Any

import ccxt
from abc import ABC

import datetime
import time
import logging

from quantguard.common.enums import EventType
from quantguard.exchange.message import Order, Ledger, Balance, Position, FundingFee, Message

logger = logging.getLogger(__name__)


def get_now_timestamp() -> int:
    """获取UTC时间戳"""
    return int(time.time() * 1000)


class Callback:
    def on_order(self, orders: list[Order]):
        raise Exception("PLEASE IMPLEMENT ME")

    def on_ledger(self, ledgers: list[Ledger]):
        raise Exception("PLEASE IMPLEMENT ME")

    # balance 、 position 、 ledger 暂不支持 websocket
    # 这几个结构的数据走 HTTP 就好了，不搞这么复杂
    # 实现过程中 double check 一下这个逻辑吧，应该是没有必要的
    def on_balance(self, balances: list[Balance]):
        raise Exception("NOT SUPPORT BALANCE WEBSOCKET CALLBACK")

    def on_position(self, positions: list[Position]):
        raise Exception("NOT SUPPORT POSITION WEBSOCKET CALLBACK")

    def on_funding_fee(self, fees: list[FundingFee]):
        raise Exception("NOT SUPPORT FUNDING FEE WEBSOCKET CALLBACK")

    def on_event(self, event: EventType, data: Any):
        raise Exception("NOT SUPPORT FUNDING FEE WEBSOCKET CALLBACK")


class Interface(Callback):
    # HTTP fetch functions
    def fetch_balance(self, created_at: int = 0, **kwargs) -> list[Balance]:
        raise Exception("PLEASE IMPLEMENT ME")

    def fetch_position(self, created_at: int = 0, **kwargs) -> list[Position]:
        raise Exception("PLEASE IMPLEMENT ME")

    def fetch_order(self, interval, created_at: int = 0, **kwargs) -> list[Order]:
        raise Exception("PLEASE IMPLEMENT ME")

    def fetch_order_by_list(self, orders: list[Order]) -> list[Order]:
        raise Exception("PLEASE IMPLEMENT ME")

    def fetch_ledger(self, interval, created_at: int = 0, **kwargs) -> list[Ledger]:
        raise Exception("PLEASE IMPLEMENT ME")

    def fetch_funding_fee(self, interval, created_at: int, **kwargs) -> list[FundingFee]:
        raise Exception("PLEASE IMPLEMENT ME")

    def event_subscribe(self, loop: AbstractEventLoop, call: Callback, **kwargs):
        raise Exception("PLEASE IMPLEMENT ME")


class Exchange(ABC, Interface):
    def __init__(self, exchange_id: str, account_name: str, config: dict):
        self.exchange_id = exchange_id
        self.account_name = account_name
        self.exchange: ccxt.Exchange = getattr(ccxt, exchange_id)(config)

        # TODO 基于这个创建不同的客户端
        # self.market_types = ["SPOT", "UFUTURES", "CMFUTURES"]

    def _fetch_positions(self):
        return self.exchange.fetch_positions()

    def get_time_range(self, seconds) -> (int, int):
        # TODO 每个交易所的时间戳的时区是不一样的
        # TODO fix
        now = datetime.datetime.now()
        begin = now - datetime.timedelta(seconds=abs(seconds))
        time_range = [int(begin.timestamp() * 1000), int(now.timestamp() * 1000)]
        logger.info(f"{time_range}, {now}")
        return time_range

    def fetch_symbol_contract_size(self, symbol):
        result = self.exchange.load_markets()
        for key in result.keys():
            if symbol == key:
                # print(f"key {key}, value {result[key]['contractSize']}")
                return result[key]["contractSize"]
        # 张数拿不到，异常处理
        e = Exception(
            f"account: {self.account_name}, exchange: {self.exchange_id}, symbol {symbol} contract size not found"
        )
        logger.error(e)
        return 1

    def is_cur_day(self, last_time):
        last_date = time.strftime("%Y-%m-%d", time.localtime(last_time / 1000))
        current_date = time.strftime("%Y-%m-%d", time.localtime(time.time()))
        return last_date == current_date
