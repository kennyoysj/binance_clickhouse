import json
import time
from dataclasses import is_dataclass

from quantguard.common.enums import MarketType, DimensionEnum
from quantguard.exchange.message import Order as Message
from quantguard.exchange.binance.parser.base import BaseParse
from quantguard.dao.order import Order as Base

class Order(Message, BaseParse):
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
        orders = self.info.get("data")
        meta = self.meta
        all_orders = []
        if market_type == MarketType.UFUTURES.value:
            all_orders.extend(self.get_ufutures_http_orders(orders, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_orders.extend(self.get_spot_http_orders(orders, meta))
        return all_orders

    def _parse_ws_pm_info(self, exchange: str, market_type: str) -> list:
        orders = self.info.get("data")
        meta = self.meta
        all_orders = []
        if market_type == MarketType.UFUTURES.value:
            all_orders.extend(self.get_ufutures_orders(orders, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_orders.extend(self.get_spot_orders(orders, meta))
        return all_orders

    def _parse_http_classic_info(self, exchange: str, market_type: str) -> list:
        orders = self.info.get("data")
        meta = self.meta
        all_orders = []
        if market_type == MarketType.UFUTURES.value:
            all_orders.extend(self.get_ufutures_http_orders(orders, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_orders.extend(self.get_spot_http_orders(orders, meta))
        return all_orders

    def _parse_ws_classic_info(self, exchange: str, market_type: str) -> list[Base]:
        orders = self.info.get("data")
        meta = self.meta
        all_orders = []
        if market_type == MarketType.UFUTURES.value:
            all_orders.extend(self.get_ufutures_orders(orders, meta))
        elif market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            all_orders.extend(self.get_spot_orders(orders, meta))
        return all_orders

    def get_spot_http_orders(self, orders, meta):
        all_orders = []
        for each in orders:
            symbol = each["symbol"]
            quote_asset = each.get("quote")
            base_asset = symbol.replace(quote_asset, '')
            cummulativeQuoteQty = float(each.get("cummulativeQuoteQty"))
            executedQty = float(each.get("executedQty"))
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "base_asset": base_asset,  # 基础资产
                "quote_asset": quote_asset,  # 计价资产
                "market_order_id": each.get("orderId"),  # 交易所订单ID
                "custom_order_id": each.get('clientOrderId'),  # 自定义订单ID
                "ts": each.get("time"),  # 下单时间
                "origin_price": each.get("price"),  # 下单价格
                "origin_quantity": each.get("origQty"),  # 下单数量
                "total_average_price": cummulativeQuoteQty/executedQty if executedQty > 0 else 0.0,  # 总成交均价
                "total_filled_quantity": executedQty,  # 总成交数量
                "operation": "",  # 操作
                "order_side": each.get("side").lower(),  # 订单方向
                "order_time_in_force": each.get("timeInForce"),  # 订单有效期
                "reduce_only": 0 if each.get("side").lower() == "buy" else 1,  # 是否只减仓
                "order_type": self.parse_order_type(each.get("type")),  # 订单类型
                "order_state": self.parse_order_state(each.get("status")),  # 订单状态
                "dimension": DimensionEnum.QUANTITY.value,  # 交易量维度
                "commission": 0,  # 手续费
                "contract_size": float(each.get('origQty')) / each.get("amount"),  # 合约大小
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("workingTime") if each.get("workingTime") else each.get("time"),  # 交易所创建时间
                "u_time": each.get("updateTime")  # 交易所更新时间
            }
            order = Base(**data)
            all_orders.append(order)
        return all_orders

    def get_ufutures_http_orders(self, orders, meta):
        all_orders = []
        for each in orders:
            symbol = each["symbol"]
            quote_asset = each.get("quote")
            base_asset = symbol.replace(quote_asset, '')
            order_side = each.get("side")
            position_side = each.get("positionSide")
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "base_asset": base_asset,  # 基础资产
                "quote_asset": quote_asset,  # 计价资产
                "market_order_id": each.get("orderId"),  # 交易所订单ID
                "custom_order_id": each.get('clientOrderId'),  # 自定义订单ID
                "ts": each.get("time"),  # 下单时间
                "origin_price": each.get("price"),  # 下单价格
                "origin_quantity": each.get("origQty"),  # 下单数量
                "total_average_price": each.get("avgPrice"),  # 总成交均价
                "total_filled_quantity": each.get("executedQty"),  # 总成交数量
                "operation": self.get_operation(order_side, position_side),  # 操作
                "order_side": self.parse_order_side(position_side),  # 订单方向
                "order_time_in_force": each.get("timeInForce"),  # 订单有效期
                "reduce_only": each.get("reduceOnly"),  # 是否只减仓
                "order_type": self.parse_order_type(each.get("type")),  # 订单类型
                "order_state": self.parse_order_state(each.get("status")),  # 订单状态
                "dimension": DimensionEnum.QUANTITY.value,  # 交易量维度
                "commission": 0,  # 手续费
                "contract_size": float(each.get('origQty')) / each.get("amount"),  # 合约大小
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("time"),  # 交易所创建时间
                "u_time": each.get("updateTime")  # 交易所更新时间
            }
            order = Base(**data)
            all_orders.append(order)
        return all_orders

    def get_ufutures_orders(self, orders: dict, meta: dict) -> list[Base]:
        all_orders = []
        for each in orders:
            symbol = each["s"]
            quote_asset = each['N']
            base_asset = symbol.replace(quote_asset, '')
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "base_asset": base_asset,  # 基础资产
                "quote_asset": quote_asset,  # 计价资产
                "market_order_id": each.get("i"),  # 交易所订单ID
                "custom_order_id": each.get("c"),  # 自定义订单ID
                "ts": each.get("T"),  # 下单时间
                "origin_price": each.get("p"),  # 下单价格
                "origin_quantity": each.get("q"),  # 下单数量
                "total_average_price": each.get("ap"),  # 总成交均价
                "total_filled_quantity": each.get("z"),  # 总成交数量
                "operation": self.get_operation(each.get("S"), each.get("ps")),  # 操作
                "order_side": self.parse_order_side(each.get("ps")),  # 订单方向
                "order_time_in_force": each.get("f"),  # 订单有效期
                "reduce_only": each.get("R"),  # 是否只减仓
                "order_type": self.parse_order_type(each.get("o")),  # 订单类型
                "order_state": self.parse_order_state(each.get("X")),  # 订单状态
                "dimension": DimensionEnum.QUANTITY.value,  # 交易量维度
                "commission": each.get("n"),  # 手续费
                "contract_size": float(each.get('q'))/each.get("amount"),  # 合约大小
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("T"),  # 交易所创建时间
                "u_time": each.get("T")  # 交易所更新时间
            }
            order = Base(**data)
            all_orders.append(order)
        return all_orders

    def get_spot_orders(self, orders: dict, meta: dict) -> list[Base]:
        all_orders = []
        for each in orders:
            symbol = each["s"]
            quote_asset = "USDT"
            base_asset = symbol.replace(quote_asset, '')
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "base_asset": base_asset,  # 基础资产
                "quote_asset": quote_asset,  # 计价资产
                "market_order_id": each.get("i"),  # 交易所订单ID
                "custom_order_id": each.get("c"),  # 自定义订单ID
                "ts": each.get("T"),  # 下单时间
                "origin_price": each.get("p"),  # 下单价格
                "origin_quantity": each.get("q"),  # 下单数量
                "total_average_price": float(each.get("Z"))/float(each.get("z")) if (float(each.get("z")) > 0) else 0,  # 总成交均价
                "total_filled_quantity": each.get("z"),  # 总成交数量
                "operation": "",  # 操作
                "order_side": each.get("S").lower(),  # 订单方向
                "order_time_in_force": each.get("f"),  # 订单有效期
                "reduce_only": 0 if each.get("S").lower == 'buy' else 1,  # 是否只减仓
                "order_type": self.parse_order_type(each.get("o")),  # 订单类型
                "order_state": self.parse_order_state(each.get("X")),  # 订单状态
                "dimension": DimensionEnum.QUANTITY.value,  # 交易量维度
                "commission": each.get("n"),  # 手续费
                "contract_size": float(each.get('q'))/each.get("amount"),  # 合约大小
                "info": json.dumps(each),  # 原始信息
                "created_at": int(time.time() * 1000),  # 创建时间
                "c_time": each.get("O"),  # 交易所创建时间
                "u_time": each.get("T")  # 交易所更新时间
            }
            position = Base(**data)
            all_orders.append(position)
        return all_orders

    def parse_order_state(self, o_state) -> str:
        state_dict = {
            "NEW": "open",
            "PARTIALLY_FILLED": "open",
            "ACCEPTED": "open",
            "FILLED": "closed",
            "CANCELED": "canceled",
            "CANCELLED": "canceled",
            "PENDING_CANCEL": "canceling",
            "REJECTED": "rejected",
            "EXPIRED": "expired",
            "EXPIRED_IN_MATCH": "expired"
        }
        return state_dict.get(o_state)

    def parse_order_side(self, side: str) -> str:
        order_side_dict = {
            "long": "buy",
            "short": "sell"
        }
        return order_side_dict.get(side.lower())

    def parse_order_type(self, o_type: str) -> str:
        d_type = o_type.lower()
        if d_type == 'limit_maker':
            d_type = 'limit'
        return d_type

    def get_operation(self, o_side:str,position_side:str) -> str:
        operation_dict = {
            "long_buy": "open",
            "short_buy": "close",
            "long_sell": "close",
            "short_sell": "open"
        }
        return operation_dict.get(f"{position_side.lower()}_{o_side.lower()}")

if __name__ == "__main__":
    order = Order("1",{},{})

    if is_dataclass(order):
        print(f"dataclass:{order.__class__}.{order.__class__.__name__}")