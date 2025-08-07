# 当前文件记录了dao相关的一些公共定义， 枚举值，数据类，等
from enum import Enum


# 枚举值
# ledger_type: "funding_fee|transfer_in|transfer_out|deposit|withdraw|deposit_sub|withdraw_sub"
class LedgerType(Enum):
    FUNDING_FEE = "funding_fee"
    TRADE_PNL = "trade_pnl"
    POSITION_CHANGE = "position_change"
    COMMISSION_FEE = "commission_fee"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    DEPOSIT = "deposit"
    WITHDRAW = "withdraw"
    DEPOSIT_SUB = "deposit_sub"
    WITHDRAW_SUB = "withdraw_sub"

    def parse_bn(self, info):
        parse_dict = {
            "FUNDING_FEE": self.TRADE_PNL.value,
            "TRADE_PNL": self.TRADE_PNL.value,
            "COMMISSION_FEE": self.COMMISSION_FEE.value,
        }
        return parse_dict.get(info["type"])


class EventType(str, Enum):
    UNHANDLED_ERROR_EVENT = "error_event"
    TIMEOUT_ERROR_EVENT = "timeout_event"
    CONNECT_EVENT = "connect_event"


# 交易量维度
class DimensionEnum(Enum):
    LOT = "Lot"  # 张
    QUANTITY = "Quantity"  # 币


# 交易所名称
class ExchangeName(str, Enum):
    OKX = "okx"
    GATE = "gate"
    BINANCE = "binance"


# 交易市场类型
class MarketType(str, Enum):
    UFUTURES = "UFUTURES"
    SPOT = "SPOT"
    MARGIN = "MARGIN"
    OPTION = "OPTION"
    MARGIN_PRO = "PM"


class MessageTopic(str, Enum):
    BINANCE_BALANCE_TOPIC = "iobc.ds.binance.balance.http"
    BINANCE_POSITION_TOPIC = "iobc.ds.binance.position.http"
    BINANCE_TRADES_TOPIC = "iobc.ds.binance.trade.http"
    BINANCE_LEDGER_TOPIC = "iobc.ds.binance.ledger.http"
    BINANCE_ORDERS_TOPIC = "iobc.ds.binance.order.http"
    BINANCE_FAIL_BACK_TOPIC = "iobc.ds.binance.failback.http"

    WS_BINANCE_TRADES_TOPIC = "iobc.ds.binance.trade.ws"
    WS_BINANCE_ORDERS_TOPIC = "iobc.ds.binance.order.ws"


class HealthStatus(int, Enum):
    SUCCESS = 1
    FAIL = 0
