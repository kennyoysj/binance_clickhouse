from quantguard.common.enums import MarketType
from quantguard.exchange.message import FundingFee as Message
from quantguard.exchange.binance.parser.base import BaseParse
from quantguard.dao.funding_fee import FundingFee as Base


class FundingFee(Message, BaseParse):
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
        funding = self.info.get("data")
        meta = self.meta
        funding_fees = []
        if market_type == MarketType.UFUTURES.value:
            funding_fees.extend(self.get_ufuture_fundings(funding, meta))
        return funding_fees

    def _parse_http_classic_info(self, exchange: str, market_type: str) -> list[Base]:
        funding = self.info.get("data")
        meta = self.meta
        funding_fees = []
        if market_type == MarketType.UFUTURES.value:
            funding_fees.extend(self.get_ufuture_fundings(funding, meta))
        return funding_fees

    def get_ufuture_fundings(self, funding: dict, meta: dict) -> list[Base]:
        all_funds = []
        for each in funding:
            symbol = each["symbol"]
            quote_asset = each['asset']
            base_asset = symbol.replace(quote_asset, '')
            data = {
                "name": meta["acc"],
                "exchange": meta["exchange"],
                "base_asset": base_asset,
                "quote_asset": quote_asset,
                "ddl": int(each.get("time")),  # 到期时间
                "period": int(each.get("period")),  # 结算周期（秒）
                "value": float(each.get("income")),  # 资金费率值
                "c_time": int(each.get("time"))
            }
            each_funding = Base(**data)
            all_funds.append(each_funding)
        return all_funds
