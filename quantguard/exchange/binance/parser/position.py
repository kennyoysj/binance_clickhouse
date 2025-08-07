import json
import time

from quantguard.common.enums import MarketType
from quantguard.exchange.message import Position as Message
from quantguard.exchange.binance.parser.base import BaseParse
from quantguard.dao.position import Position as Base

class Position(Message, BaseParse):
    """
    meta: {
        "exchange": ExchangeName.BINANCE.value,
        "market_type": market_type,
        "is_portfolio_margin": self.is_portfolio_margin,
    },
    topic: iobc.ds.binance.ledger.http,
    info:
    """

    def _parse_http_pm_info(self, exchange: str, market_type: str) -> list[Base]:
        positions = self.info.get("data")
        meta = self.meta
        all_position = []
        if market_type == MarketType.UFUTURES.value:
            all_position.extend(self.get_ufuture_positions(positions, meta))
        return all_position

    def _parse_http_classic_info(self, exchange: str, market_type: str) -> list[Base]:
        positions = self.info.get("data")
        meta = self.meta
        all_position = []
        if market_type == MarketType.UFUTURES.value:
            all_position.extend(self.get_ufuture_positions(positions, meta))
        return all_position

    def get_ufuture_positions(self, positions: dict, meta:dict) -> list[Base]:
        all_positions = []
        for each in positions:
            symbol = each["symbol"]
            quote_asset = each['quote']
            base_asset = symbol.replace(quote_asset, '')
            unRealizedProfit = each.get('unRealizedProfit')
            quantity = float(each.get('positionAmt'))
            data = {
                "name": meta.get("acc"),  # 账户名
                "exchange": meta.get("exchange"),  # 交易所
                "market_type": meta.get("market_type"),  # 交易市场类型
                "base_asset": base_asset,  # 基础资产
                "quote_asset": quote_asset,  # 计价资产
                "ts": int(each.get("updateTime")),  # 开仓时间
                "position_side": each.get('positionSide'),  # 仓位方向
                "dimension": "Quantity",  # 交易量维度
                "quantity": quantity,  # 仓位数量
                "average_price": float(each.get('entryPrice')),  # 开仓均价
                "unrealized_pnl": float(unRealizedProfit),  # 未实现盈亏 TODO 不需要记录已实现盈亏？
                "liquidation_price": float(each.get('liquidationPrice')),  # 爆仓价格
                "contract_size": quantity/each.get("amount"),  # 合约大小
                "info": json.dumps(each),
                "created_at": int(time.time() * 1000),  # 创建时间
                "u_time": int(each.get("updateTime")),
                "c_time": int(each.get("updateTime"))
            }
            position = Base(**data)
            all_positions.append(position)
        return all_positions
