import json
from abc import abstractmethod
from dataclasses import dataclass, asdict

TOPIC = "iobc.ds.binance.order|trade|balance|position.ws|http"


# message 结构体：对所有的数据体(订单、仓位...)进行封装、解析
# {
#   "topic": "" # 消息topic
#
#   meta 是数据的描述数据，eg: market_type|account_name
#   meta 代表了消息生产者提供的一些数据上下文信息
#   "meta": {"KEY0": "", "KEY1": ""}
#
#   info 是获取的原始数据, 全部处理成数组
#   "info": [
#       {"KEY0": "", "KEY1": ""},
#       {"KEY0": "", "KEY1": ""},
#   ]
# }
# producer 生产上面的数据，info 从交易所获取，并附带 meta 上下文
# 处理方式有2种：
# 1. 直接调用 parser 解析后写入数据库
# 2. 需要将
@dataclass
class Message:
    """
    meta: {
        "exchange": ExchangeName.BINANCE.value,
        "market_type": market_type,
        "is_portfolio_margin": self.is_portfolio_margin,
    },
    topic: iobc.ds.binance.ledger.http,
    info: []
    """
    topic: str
    meta: dict
    info: dict

    def to_dict(self):
        return asdict(self)

    @abstractmethod
    def parse(self) -> list:
        raise Exception("PLEASE IMPLEMENT ME")

    def _parse_object(self, obj: dict):
        raise Exception("PLEASE IMPLEMENT ME")

    def serialize(self) -> str:
        """将消息序列化为字节流"""
        return json.dumps(asdict(self))

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        """从字典反序列化成 Order 对象"""
        return cls(**data)  # 假设字段名和字典 key 一致


class FundingFee(Message):
    pass


class Balance(Message):
    pass


class Position(Message):
    pass


class Order(Message):
    pass


class Ledger(Message):
    pass


class FailBack(Message):
    """
        {"acc","end_ts","duration"}
    """
    pass

# TODO IMPLEMENT
# 每个交易所需要解析对应的数据结构体
# BN 参考这里的描述解析：https://github.com/cybernonce/quantguard/blob/ouyang_binance/quantguard/exchange/BN/doc/%E6%95%B0%E6%8D%AEHTTPApi%E6%95%B0%E6%8D%AE%E5%AF%B9%E6%8E%A5%E6%96%87%E6%A1%A3.md
