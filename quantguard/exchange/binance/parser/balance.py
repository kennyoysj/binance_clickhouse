import json
import time

from quantguard.common.enums import MarketType
from quantguard.exchange.message import Balance as Message
from quantguard.exchange.binance.parser.base import BaseParse
from quantguard.dao.balance import Balance as Base

class Balance(Message, BaseParse):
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
        data = self.info.get("data")
        balance = data.get("balance")
        price = data.get("price")
        meta = self.meta
        all_balance = []
        if market_type == MarketType.UFUTURES.value:
            all_balance.extend(self.build_pm_ufuture_balances(balance, price, meta))
        if market_type == MarketType.SPOT.value:
            all_balance.extend(self.build_spot_balances(balance, price, meta))
        if market_type == MarketType.MARGIN.value:
            all_balance.extend(self.build_pm_margin_balances(balance, price, meta))
        return all_balance

    def _parse_http_classic_info(self, exchange: str, market_type: str) -> list[Base]:
        # 将Http获取并封装的balance转换成数据库数据并返回列表数据(可能只有一条)
        data = self.info.get("data")
        balance = data.get("balance")
        price = data.get("price")
        meta = self.meta
        all_balance = []
        if market_type == MarketType.SPOT.value:
            all_balance.extend(self.build_spot_balances(balance, price, meta))
        if market_type == MarketType.UFUTURES.value:
            all_balance.extend(self.build_ufuture_balances(balance, price, meta))
        if market_type == MarketType.MARGIN.value:
            all_balance.extend(self.build_margin_balanaces(balance, price, meta))
        return all_balance

    def build_spot_balances(self, balance: dict, price: dict, meta: dict) -> list[Base]:
        all_balance = []
        for each in balance.get("balances"):
            asset = each.get("asset")
            each_price = self.get_price(asset, price)
            total = float(each.get("free")) + float(each.get("locked"))
            if total == 0:
                continue
            data = {
                "name": meta.get("acc"),
                "exchange": meta.get("exchange"),
                "market_type": meta.get("market_type"),
                "asset": each.get("asset"),
                "total": total,
                "available": float(each.get("free")),
                "frozen": float(each.get("locked")),
                "borrowed": 0,
                "unrealized_pnl": 0,
                "price": float(each_price),
                "ts": int(balance.get('updateTime')),
                "info": json.dumps(balance),
                "created_at": int(time.time() * 1000),
                "u_time": int(balance.get('updateTime')),
                "c_time": int(balance.get('updateTime'))
            }
            each_balance = Base(**data)
            all_balance.append(each_balance)
        return all_balance

    def build_ufuture_balances(self, balance: dict, price: dict, meta:dict) -> list[Base]:
        all_balance = []
        for each in balance.get("assets"):
            asset = each.get("asset")
            each_price = self.get_price(asset, price)
            data = {
                "name": meta.get("acc"),
                "exchange": meta.get("exchange"),
                "market_type": meta.get("market_type"),
                "asset": each.get("asset"),
                "total": float(each.get("walletBalance")),
                "available": float(each.get("availableBalance")),
                "frozen": float(each.get("initialMargin")),
                "borrowed": 0,
                "unrealized_pnl": float(each.get("unrealizedProfit")),
                "price": float(each_price),
                "ts": int(each.get('updateTime')),
                "info": json.dumps(balance),
                "created_at": int(time.time() * 1000),
                "u_time": int(each.get('updateTime')),
                "c_time": int(each.get('updateTime'))
            }
            each_balance = Base(**data)
            all_balance.append(each_balance)
        return all_balance

    def build_margin_balanaces(self, balance: dict, price: dict, meta:dict) -> list[Base]:
        all_balance = []
        for each in balance.get('userAssets'):
            asset = each.get("asset")
            each_price = self.get_price(asset, price)
            total = float(each.get("free")) + float(each.get("locked")) + float(each.get("borrowed"))
            ts = int(time.time() * 1000)
            if total == 0:
                continue
            data = {
                "name": meta.get("acc"),
                "exchange": meta.get("exchange"),
                "market_type": meta.get("market_type"),
                "asset": each.get("asset"),
                "total": total,
                "available": float(each.get("free")),
                "frozen": float(each.get("locked")),
                "borrowed": float(each.get("borrowed")),
                "unrealized_pnl": 0,
                "price": float(each_price),
                "ts": ts,
                "info": json.dumps(balance),
                "created_at": ts,
                "u_time": ts,
                "c_time": ts
            }
            each_balance = Base(**data)
            all_balance.append(each_balance)
        return all_balance

    def build_pm_margin_balances(self, balances: list[dict], price: dict, meta:dict) -> list[Base]:
        all_balance = []
        for each in balances:
            asset = each.get("asset")
            each_price = self.get_price(asset, price)
            total = float(each.get('crossMarginAsset'))
            if total == 0:
                continue
            ts = int(each.get('updateTime'))
            data = {
                "name": meta.get("acc"),
                "exchange": meta.get("exchange"),
                "market_type": meta.get("market_type"),
                "asset": asset,
                "total": total,
                "available": float(each.get('crossMarginFree')),
                "frozen": float(each.get('crossMarginLocked')),
                "borrowed": float(each.get('crossMarginBorrowed')),
                "unrealized_pnl": 0,
                "price": each_price,
                "ts": ts,
                "info": json.dumps(each),
                "created_at": int(time.time() * 1000),
                "u_time": ts,
                "c_time": ts
            }
            each_balance = Base(**data)
            all_balance.append(each_balance)
        return all_balance

    def build_pm_ufuture_balances(self, balance: dict, price: dict, meta:dict) -> list[Base]:
        all_balance = []
        balances = balance.get("assets")
        for each in balances:
            asset = each.get("asset")
            each_price = self.get_price(asset, price)
            total = float(each.get('crossWalletBalance'))
            if total == 0:
                continue
            freeze = float(each.get('initialMargin'))
            ts = int(each.get('updateTime'))
            data = {
                "name": meta.get("acc"),
                "exchange": meta.get("exchange"),
                "market_type": meta.get("market_type"),
                "asset": asset,
                "total": total,
                "available": total - freeze + float(each.get('crossUnPnl')),
                "frozen": freeze,
                "borrowed": 0,
                "unrealized_pnl": float(each.get('crossUnPnl')),
                "price": each_price,
                "ts": ts,
                "info": json.dumps(each),
                "created_at": int(time.time() * 1000),
                "u_time": ts,
                "c_time": ts
            }
            each_balance = Base(**data)
            all_balance.append(each_balance)
        return all_balance
