import copy
import json
import time

from quantguard.common.enums import LedgerType, MarketType
from quantguard.exchange.binance.parser.base import BaseParse
from quantguard.exchange.message import Ledger as Message
from quantguard.dao.ledger import Ledger as Base


class Ledger(Message, BaseParse):
    """
    meta: {
        "exchange": ExchangeName.BINANCE.value,
        "market_type": market_type,
        "is_portfolio_margin": self.is_portfolio_margin,
    },
    topic: iobc.ds.binance.ledger.http,
    info:
    """

    def _parse_http_pm_info(self, exchange: str, market_type: str) -> list:
        ledgers = self.info.get("data")
        meta = self.meta
        all_ledger = []
        if market_type == MarketType.UFUTURES.value:
            all_ledger.extend(self.get_ufutures_http_ledger(ledgers, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_ledger.extend(self.get_spot_http_ledger(ledgers, meta))
        return all_ledger

    def _parse_ws_pm_info(self, exchange: str, market_type: str) -> list:
        orders = self.info.get("data")
        meta = self.meta
        all_ledger = []
        if market_type == MarketType.UFUTURES.value:
            all_ledger.extend(self.get_ufutures_ledger(orders, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_ledger.extend(self.get_spot_ledger(orders, meta))
        return all_ledger

    def _parse_http_classic_info(self, exchange: str, market_type: str) -> list:
        ledgers = self.info.get("data")
        meta = self.meta
        all_ledger = []
        if market_type == MarketType.UFUTURES.value:
            all_ledger.extend(self.get_ufutures_http_ledger(ledgers, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_ledger.extend(self.get_spot_http_ledger(ledgers, meta))
        return all_ledger

    def _parse_ws_classic_info(self, exchange: str, market_type: str) -> list:
        orders = self.info.get("data")
        meta = self.meta
        all_ledger = []
        if market_type == MarketType.UFUTURES.value:
            all_ledger.extend(self.get_ufutures_ledger(orders, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_ledger.extend(self.get_spot_ledger(orders, meta))
        return all_ledger

    def get_spot_http_ledger(self, orders: dict, meta: dict) -> list[Base]:
        all_ledgers = []
        for each in orders:
            symbol = each["symbol"]
            quote_asset = each.get("commissionAsset")
            trade_id = each.get("id")
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "asset": quote_asset,  # 统计资产币种
                "symbol": symbol,  # 交易对
                "ts": int(each.get("time")),
                "market_id": f"{meta.get('exchange')}_{trade_id}",  # 交易所ID
                "trade_id": trade_id,  # 交易ID
                "order_id": each.get("orderId"),  # 订单ID
                "ledger_type": LedgerType.COMMISSION_FEE.value,  # 账目类型
                "amount": float(each.get('commission')),  # 金额
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": int(each.get("time")),  # 交易所创建时间
                "u_time": int(each.get("time"))  # 交易所更新时间
            }
            commission_fee = Base(**data)
            all_ledgers.append(commission_fee)
        return all_ledgers

    def get_ufutures_http_ledger(self, orders: dict, meta: dict) -> list[Base]:
        all_ledgers = []
        for each in orders:
            symbol = each["symbol"]
            quote_asset = each.get("commissionAsset")
            trade_id = each.get("id")
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "asset": quote_asset,  # 统计资产币种
                "symbol": symbol,  # 交易对
                "ts": each.get("time"),
                "market_id": f"{meta.get('exchange')}_{trade_id}",  # 交易所ID
                "trade_id": trade_id,  # 交易ID
                "order_id": each.get("orderId"),  # 订单ID
                "ledger_type": LedgerType.COMMISSION_FEE.value,  # 账目类型
                "amount": each.get('commission'),  # 金额
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("time"),  # 交易所创建时间
                "u_time": each.get("time")  # 交易所更新时间
            }
            commission_fee = Base(**data)
            all_ledgers.append(commission_fee)
            pnl_data = copy.deepcopy(data)
            pnl_data["ledger_type"] = LedgerType.TRADE_PNL.value
            realizedPnl = float(each.get('realizedPnl'))
            pnl_data["amount"] = realizedPnl
            trade_pnl = Base(**pnl_data)
            all_ledgers.append(trade_pnl)
        return all_ledgers

    def get_ufutures_ledger(self, orders: dict, meta: dict) -> list[Base]:
        all_ledgers = []
        for each in orders:
            symbol = each["s"]
            quote_asset = each.get("N") if each.get("N") is not None else each.get("quote")
            trade_id = each.get("t")
            if trade_id is None or int(trade_id) == 0: # 没有trade_id说明没有成交
                continue
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "asset": quote_asset,  # 统计资产币种
                "symbol": symbol,  # 交易对
                "ts": each.get("T"),
                "market_id": f"{meta.get('exchange')}_{trade_id}",  # 交易所ID
                "trade_id": trade_id,  # 交易ID
                "order_id": each.get("i"),  # 订单ID
                "ledger_type": LedgerType.COMMISSION_FEE.value,  # 账目类型
                "amount": each.get("n"),  # 金额
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("T"),  # 交易所创建时间
                "u_time": each.get("T")  # 交易所更新时间
            }
            commission_fee = Base(**data)
            all_ledgers.append(commission_fee)
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "asset": quote_asset,  # 统计资产币种
                "symbol": symbol,  # 交易对
                "ts": each.get("T"),
                "market_id": f"{meta.get('exchange')}_{trade_id}",  # 交易所ID
                "trade_id": trade_id,  # 交易ID
                "order_id": each.get("i"),  # 订单ID
                "ledger_type": LedgerType.TRADE_PNL.value,  # 账目类型
                "amount": each.get("rp"),  # 金额
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("T"),  # 交易所创建时间
                "u_time": each.get("T")  # 交易所更新时间
            }
            trade_pnl = Base(**data)
            all_ledgers.append(trade_pnl)
        return all_ledgers

    def get_spot_ledger(self, orders: dict, meta: dict) -> list[Base]:
        all_ledgers = []
        for each in orders:
            symbol = each["s"]
            quote_asset = each.get("N") if each.get("N") is not None else each.get("quote")
            trade_id = each.get("t")
            if trade_id is None or int(trade_id) < 0:  # 没有trade_id说明没有成交
                continue
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "asset": quote_asset,  # 统计资产币种
                "symbol": symbol,  # 交易对
                "ts": each.get("T"),
                "market_id": f"{meta.get('exchange')}_{trade_id}",  # 交易所ID
                "trade_id": trade_id,  # 交易ID
                "order_id": each.get("i"),  # 订单ID
                "ledger_type": LedgerType.COMMISSION_FEE.value,  # 账目类型
                "amount": each.get("n"),  # 金额
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("T"),  # 交易所创建时间
                "u_time": each.get("T")  # 交易所更新时间
            }
            commission_fee = Base(**data)
            all_ledgers.append(commission_fee)
        return all_ledgers
