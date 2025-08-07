from quantguard.dao.balance import Balance
from quantguard.dao.position import Position
from quantguard.dao.order import Order, DimensionEnum
from quantguard.dao.ledger import Ledger, LedgerType
from quantguard.dao.funding_fee import FundingFee
from quantguard.exchange.exchange import Exchange
from quantguard.common.enums import MarketType
from ccxt import okx
import time
import copy
import logging
import json
import pytz
from datetime import datetime

logger = logging.getLogger(__name__)


def pt(timestamp: int):
    timezone = pytz.timezone('UTC')
    format = '%Y-%m-%d %H:%M:%S %Z'
    return datetime.fromtimestamp(timestamp / 1000, pytz.utc).astimezone(timezone).strftime(format)


MarketTypeConvert = {
    "SPOT": MarketType.SPOT.value,
    "MARGIN": MarketType.MARGIN.value,
    "SWAP": MarketType.UFUTURES.value,
}


class Union(Exchange):
    def __init__(self, account_name: str, config: dict):
        config["options"] = {
            "defaultType": MarketType.UFUTURES.value,
        }
        super().__init__("okx", account_name, config)
        self.exchange: okx = self.exchange
        
    async def fetch_staking_balance(self):
        """获取 Staking 余额和收益信息"""
        try:
            response = self.exchange.privateGetFinanceStakingDefiEthBalance()
            apy_response = self.exchange.publicGetFinanceStakingDefiEthApyHistory({'days': 1})
            
            if response and response.get('data') and response['data']:
                data = response['data'][0]
                apy = float(apy_response['data']
                            [0]['rate']) if apy_response and apy_response.get('data') and apy_response['data'] else 0.0
                
                from quantguard.dao.staking import StakingBalance
                # 安全地获取数据，如果值为空则使用默认值
                amt = data.get('amt', '0')
                latest_interest = data.get('latestInterestAccrual', '0')
                total_interest = data.get('totalInterestAccrual', '0')
                ts = data.get('ts')
                
                # 确保时间戳有效
                if not ts:
                    ts = int(time.time() * 1000)
                    
                return [StakingBalance(
                    exchange='okx',
                    account=self.account_name,
                    asset='ETH',
                    amount=float(amt),
                    latest_interest=float(latest_interest),
                    total_interest=float(total_interest),
                    apy=apy,
                    timestamp=ts
                )]
        except Exception as e:
            logger.error(f"Error fetching staking balance: {e}")
            return []

    def fetch_balance(self, created_at: int) -> list[Balance]:
        ccxt_balance = self.exchange.fetch_balance()
        data = ccxt_balance["info"]["data"][0]
        balances: list[Balance] = []
        for asset in data["details"]:
            balance = Balance(
                name=self.account_name,
                exchange=self.exchange_id,
                asset=asset["ccy"].upper(),
                total=float(asset["eq"]),
                available=float(asset["cashBal"] if asset["cashBal"] else 0),
                frozen=float(asset["frozenBal"] if asset["frozenBal"] else 0),
                borrowed=float(asset["liab"] if asset["liab"] else 0),
                unrealized_pnl=float(asset["upl"] if asset["upl"] else 0),
                price=float(asset["eqUsd"]) / float(asset["eq"]),
                ts=ccxt_balance["timestamp"],
                created_at=created_at,
                info=json.dumps(asset),
            )
            balances.append(balance)
        return balances

    def fetch_position(self, created_at: int) -> list[Position]:
        ccxt_position = super()._fetch_positions()
        positions = []
        for pos in ccxt_position:
            # 'symbol': 'DOGE/USDT:USDT'
            base_asset = pos["symbol"].split("/")[0]
            quote_asset = pos["symbol"].split("/")[1].split(":")[0]

            position = Position(
                name=self.account_name,
                exchange=self.exchange_id,
                market_type="",
                base_asset=base_asset,
                quote_asset=quote_asset,
                dimension=DimensionEnum.QUANTITY.value,
                quantity=0,
                contract_size=0,
                ts=pos["info"]["cTime"],
                average_price=pos["info"]["avgPx"],
                unrealized_pnl=pos["info"]["upl"],
                liquidation_price=pos["info"]["liqPx"],
                info=json.dumps(pos["info"]),
                created_at=created_at,
            )

            if pos["info"]["instType"] == "SWAP":
                position.market_type = MarketType.UFUTURES.value
                position.quantity = float(pos["info"]["pos"]) * pos["contractSize"]
            elif pos["info"]["instType"] == "MARGIN":
                position.market_type = MarketType.MARGIN.value
                position.contract_size = 1
                if pos["info"]["posCcy"] == base_asset:
                    position.quantity = float(pos["info"]["pos"])
                else:
                    position.quantity = float(pos["info"]["liab"])
            else:
                continue

            positions.append(position)
        return positions

    def parse_operate(self, operate: str, reduceOnly: bool) -> str:
        if reduceOnly:
            return "close"
        if operate == "buy":
            return "open"
        elif operate == "sell":
            return "close"
        return operate

    def fetch_order(self, interval, created_at: int = 0) -> list[Order]:
        all_orders = []
        for mp in MarketTypeConvert.keys():
            all_orders += self.loop_fetch_orders(interval, mp)

        orders = []
        # 一个订单可能对应多个trade, 订单1715876098503593985
        for order in all_orders:
            ccxt_order = self.exchange.parse_order(order)
            if "SWAP" in ccxt_order["symbol"]:
                base_asset = ccxt_order["symbol"].split("-")[0]
                quote_asset = ccxt_order["symbol"].split("-")[1]
            else:
                base_asset = ccxt_order["symbol"].split("/")[0]
                quote_asset = ccxt_order["symbol"].split("/")[1].split(":")[0]
            _market_type = self.__market_type(ccxt_order["info"]["instType"])

            contract_size = self.fetch_symbol_contract_size(
                f"{base_asset}/{quote_asset}:{quote_asset}"
            )
            if _market_type in [MarketType.SPOT, MarketType.MARGIN]:
                contract_size = 1

            item = Order(
                name=self.account_name,
                exchange=self.exchange_id,
                market_type=_market_type,
                base_asset=base_asset,
                quote_asset=quote_asset,
                market_order_id=ccxt_order["id"],
                custom_order_id=(
                    ccxt_order["clientOrderId"]
                    if ccxt_order["clientOrderId"] is not None
                    else ""
                ),
                ts=ccxt_order["timestamp"],
                origin_price=ccxt_order["price"],
                origin_quantity=float(ccxt_order["amount"]) * contract_size,  # 委托数量, 合约为张数
                total_average_price=ccxt_order["average"] if ccxt_order["average"] else 0,
                total_filled_quantity=float(ccxt_order["filled"]) * contract_size,  # 成交数量，合约为张数
                order_side=ccxt_order["side"],
                operation=self.parse_operate(
                    ccxt_order["side"], ccxt_order["reduceOnly"]
                ),
                order_time_in_force=(
                    ccxt_order["timeInForce"] if ccxt_order["timeInForce"] else ""
                ),
                reduce_only=True if ccxt_order["reduceOnly"] else False,
                order_type=ccxt_order["type"],
                order_state=ccxt_order["status"],
                dimension=DimensionEnum.QUANTITY.value,
                commission=ccxt_order["fee"]["cost"],
                contract_size=contract_size,
                info=json.dumps(order),
                created_at=int(time.time() * 1000),
            )
            orders.append(item)
        return orders

    def loop_fetch_orders(self, fetch_seconds, market_type):
        begin, end = super().get_time_range(fetch_seconds)
        all_orders = []
        last_id = None
        last_ts = end
        while True:
            params = {"instType": market_type}
            if last_id:
                params["after"] = last_id
            else:
                params["end"] = end

            time.sleep(0.4)  # 当前接口限制：5次/2秒
            # 结果为 cTime 时间倒序
            # after 则时间往更早的时间翻页
            resp = self.exchange.private_get_trade_orders_history_archive(params=params)

            orders = resp["data"]
            all_orders += orders

            msg = f"fetch history order end:{end}({pt(end)}) last_timestamp:{last_ts}({pt(last_ts)}) " \
                  f"duration:{fetch_seconds}S current page got {len(orders)} rows by args {params} "
            logger.info(msg)

            if len(orders) < 100:
                break

            last_ts = int(orders[-1]["cTime"])
            last_id = orders[-1]["ordId"]
            if last_ts <= begin:
                break

        return all_orders

    def fetch_ledger(self, interval, created_at: int = 0) -> list[Ledger]:
        ledgers: list[Ledger] = []

        origin_ledgers = []
        for mp in MarketTypeConvert.keys():
            origin_ledgers += self.fetch_origin_ledgers_T(interval, mp)

        for ledger in origin_ledgers:
            ledger_items = self.build_ledger(ledger)
            if ledger_items:
                ledgers += ledger_items

        return ledgers

    def fetch_origin_ledgers_T(self, fetch_seconds, market_type):
        begin, end = super().get_time_range(fetch_seconds)
        last_id = None
        last_ts = end
        ledgers = []

        while True:
            params = {"method": "privateGetAccountBillsArchive", "instType": market_type}
            if last_id:
                params["after"] = last_id
            else:
                params["end"] = end
            time.sleep(0.4)  # 当前接口限制：5次/2秒

            # 返回结果是正序
            # 0 是最早的时间, after 最早的时间表示忘更早的时间翻页, 这个 after 也是很懵
            ccxt_ledgers = self.exchange.fetch_ledger(params=params)
            ledgers += ccxt_ledgers
            msg = f"fetch history leger since:{end}({pt(end)}) last_timestamp:{last_ts}({pt(last_ts)}) duration:{fetch_seconds}S " \
                  f"got {len(ccxt_ledgers)} rows by args {params}"
            logger.info(msg)

            if len(ccxt_ledgers) < 100:
                break
            if ccxt_ledgers[0]["timestamp"] < begin:
                break

            last_id = ccxt_ledgers[0]["id"]
            last_ts = ccxt_ledgers[0]["timestamp"]

        return ledgers

    def __market_type(self, inst_type):
        tp = MarketTypeConvert.get(inst_type, None)
        if tp is None:
            raise Exception(f"no support market type found {inst_type}")
        return tp

    def build_ledger(self, ledger) -> list[Ledger]:
        # okx的ledger一条记录可能包含  fee, pnl
        ledgers: list[Ledger] = []

        ledger_type = ledger["info"]["type"]
        symbol = ledger["symbol"] if ledger.get("symbol", "") else ""
        if symbol:
            symbol = symbol.replace("/", "-").split(":")[0]

        market_type = self.__market_type(ledger["info"]["instType"])
        item = Ledger(
            name=self.account_name,
            exchange=self.exchange_id,
            asset=ledger["currency"],
            symbol=symbol,
            ts=ledger["timestamp"],
            market_type=market_type,
            market_id=ledger["id"],
            trade_id="",
            order_id="",
            ledger_type=ledger_type,
            amount=0,
            info=json.dumps(ledger["info"]),
            created_at=int(time.time() * 1000),
        )
        if ledger_type == "8":  # 资金费率
            fund = copy.deepcopy(item)
            fund.ledger_type = LedgerType.FUNDING_FEE.value
            fund.amount = float(ledger["info"]["pnl"])
            ledgers.append(fund)
            return ledgers

        if ledger_type != "2":  # 忽略掉非交易相关的ledger
            return None

        # 仓位余额, 该数据实际场景中无意思
        # if ledger["info"]["posBalChg"] != "0":
        #     position = copy.deepcopy(item)
        #     position.ledger_type = LedgerType.POSITION_CHANGE.value
        #     position.amount = float(ledger["info"]["posBalChg"]) * -1
        #     ledgers.append(position)

        # 交易手续费
        commission = copy.deepcopy(item)
        commission.ledger_type = LedgerType.COMMISSION_FEE.value
        commission.amount = float(ledger["info"]["fee"])
        commission.trade_id = ledger["info"]["tradeId"]
        commission.order_id = ledger["info"]["ordId"]
        ledgers.append(commission)

        # 买入没有pnl
        if ledger["info"]["subType"] == "1" and float(ledger["info"]["pnl"]) == 0:
            return ledgers

        trade_pnl = copy.deepcopy(item)
        trade_pnl.ledger_type = LedgerType.TRADE_PNL.value
        trade_pnl.amount = float(ledger["info"]["pnl"])
        trade_pnl.trade_id = ledger["info"]["tradeId"]
        trade_pnl.order_id = ledger["info"]["ordId"]
        ledgers.append(trade_pnl)
        return ledgers

    def fetch_funding_fee(self) -> list[FundingFee]:
        """获取当前所有永续合约的资金费率信息"""
        try:
            # 先获取所有永续合约的交易对列表
            params = {'instType': 'SWAP'}
            instruments = self.exchange.publicGetPublicInstruments(params)
            
            if not instruments or 'data' not in instruments:
                logger.error("Failed to fetch instruments from OKX")
                return []
            
            funding_fees = []
            for inst in instruments['data']:
                try:
                    inst_id = inst['instId']
                    # 获取该交易对的资金费率
                    params = {'instId': inst_id}
                    response = self.exchange.publicGetPublicFundingRate(params)
                    
                    if not response or 'data' not in response or not response['data']:
                        continue
                        
                    rate_info = response['data'][0]
                    # 解析交易对
                    base_asset, quote_asset, _ = inst_id.split('-')
                    
                    # 获取资金费率相关信息
                    funding_rate = float(rate_info['fundingRate'])
                    funding_time = int(rate_info['fundingTime'])
                    
                    # OKX的资金费率结算周期是8小时
                    period = 8 * 60 * 60 * 1000  # 8小时转换为毫秒
                    
                    funding_fee = FundingFee(
                        exchange=self.exchange_id,
                        base_asset=base_asset,
                        quote_asset=quote_asset,
                        ddl=funding_time,
                        period=period,
                        value=funding_rate
                    )
                    funding_fees.append(funding_fee)
                    logger.info(f"Fetched funding rate for {inst_id}: {funding_rate}")
                except (KeyError, ValueError) as e:
                    logger.error(f"Error parsing funding rate data for {inst_id}: {e}")
                    continue
            
            return funding_fees
            
        except Exception as e:
            logger.error(f"Error fetching funding fees: {e}")
            return []
