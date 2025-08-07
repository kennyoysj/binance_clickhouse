from quantguard.dao.balance import Balance
from quantguard.dao.position import Position
from quantguard.dao.order import Order, DimensionEnum
from quantguard.dao.ledger import Ledger, LedgerType
from quantguard.exchange.exchange import Exchange
from quantguard.common.enums import MarketType
import time
import logging
from ccxt import gate
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


class UFutures(Exchange):
    def __init__(self, account_name: str, config: dict):
        super().__init__("gate", account_name, config)
        self.exchange: gate = self.exchange

    def fetch_balance(self, created_at: int) -> list[Balance]:
        ccxt_balance = self.exchange.fetch_balance(params={"type": "swap"})
        # Doc: https://www.gate.io/docs/developers/apiv4/#query-futures-account
        # ufutrues 账号内部的非 USDT 资产会被忽略
        # gate.ufutures 账户余额不支持拉取非 USDT 之外的资产，这个很奇怪
        # TODO fix
        #
        # print(f"account {self.account_name} balance: {ccxt_balance}")
        balance = Balance(
            name=self.account_name,
            exchange=self.exchange_id,
            asset="USDT",
            total=ccxt_balance["USDT"]["total"],
            available=ccxt_balance["USDT"]["free"],
            frozen=ccxt_balance["USDT"]["used"],
            borrowed=0,
            ts=int(ccxt_balance["info"][0]["update_time"]) * 1000,
            unrealized_pnl=ccxt_balance["info"][0]["unrealised_pnl"],
            price=1,
            info=json.dumps(ccxt_balance["info"]),
            created_at=created_at,
        )
        return [balance]

    def fetch_position(self, created_at: int) -> list[Position]:
        ccxt_position = super()._fetch_positions()
        # print(f"account {self.account_name} position: {ccxt_position}")
        positions = []
        for pos in ccxt_position:
            # "DOGE/USDT:USDT"
            base_asset = pos["symbol"].split("/")[0]
            quote_asset = pos["symbol"].split("/")[1].split(":")[0]
            position = Position(
                name=self.account_name,
                exchange=self.exchange_id,
                market_type=MarketType.UFUTURES.value,
                base_asset=base_asset,
                quote_asset=quote_asset,
                ts=pos["timestamp"] if pos["timestamp"] else 0,
                # dimension=pos["side"] if pos["side"] else "",
                dimension=DimensionEnum.QUANTITY.value,
                quantity=float(pos["info"]["size"]) * float(pos["contractSize"]),
                average_price=pos["entryPrice"],
                unrealized_pnl=pos["unrealizedPnl"],
                liquidation_price=pos["liquidationPrice"],
                contract_size=pos["contractSize"],
                info=json.dumps(pos["info"]),
                created_at=created_at,
            )
            positions.append(position)
        return positions

    def parse_operate(self, is_close: bool, is_reduce_only: bool):
        if is_reduce_only:
            return "close"
        if is_close:
            return "close"
        return "open"

    def fetch_order(self, interval, created_at: int = 0) -> list[Order]:
        since, end = super().get_time_range(interval)
        # open order 有bug
        # MM 持续下单会导致同步一直在循环, 账号 gate-mm-daniel
        #open_orders = self.loop_fetch_open_orders(since=since)
        open_orders = [] 
        closed_orders = self.loop_fetch_closed_orders(since=since)
        all_orders = open_orders + closed_orders

        orders = []
        for order in all_orders:
            # 'symbol': 'DOGE/USDT:USDT'
            base_asset = order["symbol"].split("/")[0]
            quote_asset = order["symbol"].split("/")[1].split(":")[0]

            market_type = MarketType.UFUTURES.value
            contract_size = self.fetch_symbol_contract_size(order["symbol"])

            # 自定义id去除t-开头 t-1629782400000
            cId = order["clientOrderId"]
            if cId.startswith("t-"):
                cId = cId[2:]

            item = Order(
                name=self.account_name,
                exchange=self.exchange_id,
                market_type=market_type,
                base_asset=base_asset,
                quote_asset=quote_asset,
                market_order_id=order["id"],
                custom_order_id=cId,
                ts=order["timestamp"],
                origin_price=order["price"],
                origin_quantity=float(order["amount"]) * contract_size,  # 委托数量 > 0
                total_average_price=(
                    order["average"] if order["average"] else 0
                ),  # 总成交均价
                total_filled_quantity=float(order["filled"])
                                      * contract_size,  # 成交数量 > 0
                # last_average_price=order["info"]["fill_price"],  # 最新成交价格
                # last_filled_quantity=float(order["info"]["size"]) * contract_size,  # 最新成交数量, sell为-1
                order_side=order["side"],
                operation=self.parse_operate(
                    order["info"]["is_close"], order["info"]["is_reduce_only"]
                ),
                order_time_in_force=order["timeInForce"],
                reduce_only=order["info"]["is_reduce_only"],
                order_type=order["type"],
                order_state=order["status"],
                dimension=DimensionEnum.QUANTITY.value,
                commission=0,
                contract_size=contract_size,
                info=json.dumps(order["info"]),
                created_at=int(time.time() * 1000),
            )
            orders.append(item)
        return orders

    def loop_fetch_open_orders(self, since=None, offset=0):
        all_open_orders = []

        while True:
            open_orders = self.exchange.fetch_open_orders(
                since=since, params={"type": "swap"}
            )

            if len(open_orders) == 0:
                break

            last_time = open_orders[-1]["timestamp"]
            logger.info(
                f"length: {len(open_orders)}, data_time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(last_time / 1000))}, since {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(since / 1000))}"
            )

            all_open_orders.extend(open_orders)

            if last_time < since:
                break

            offset += len(open_orders)

        return all_open_orders

    def loop_fetch_closed_orders(self, since=None, offset=0):
        all_closed_orders = []

        while True:
            closed_orders = self.exchange.fetch_closed_orders(
                since=since, params={"type": "swap", "offset": offset}
            )

            if len(closed_orders) == 0:
                break

            last_time = closed_orders[-1]["timestamp"]
            logger.info(
                f"length: {len(closed_orders)}, data_time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(last_time / 1000))}, since {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(since / 1000))}"
            )

            all_closed_orders.extend(closed_orders)

            if last_time < since:
                break

            offset += len(closed_orders)

            # 为避免触发API限速，可以添加适当的延迟
            time.sleep(0.4)  # 假设当前接口限制：5次/2秒

        return all_closed_orders

    def loop_fetch_my_trades(self, since=None, offset=0):
        all_trades = []

        while True:
            # 获取当前批次的交易数据
            my_trades = self.exchange.fetch_my_trades(
                since=since, params={"type": "swap", "offset": offset}
            )

            if len(my_trades) == 0:
                break

            # 追加当前批次的交易数据到 all_trades 列表中
            all_trades.extend(my_trades)

            last_time = my_trades[-1]["timestamp"]
            logger.info(
                f"trades length: {len(my_trades)}, data_time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(last_time / 1000))}, since {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(since / 1000))}"
            )

            # 如果获取到的最后一笔交易的时间戳小于 since，终止循环
            if last_time < since:
                break

            # 更新 offset 以获取下一批数据
            offset += len(my_trades)
            time.sleep(0.4)

        return all_trades

    def divide_time_ranges(self, start_time_ms):
        # 将给定的毫秒时间戳转换为 datetime 对象
        start_time = datetime.fromtimestamp(start_time_ms / 1000)
        # 获取当前时间并转换为毫秒时间戳
        current_time = datetime.now()
        # 定义 29 天的时间间隔
        delta = timedelta(days=29)
        # 存储时间范围组合
        time_ranges = []
        # 循环生成时间区间
        while start_time < current_time:
            # 计算结束时间
            end_time = min(start_time + delta, current_time)

            # 将时间区间以毫秒时间戳的形式存储
            time_ranges.append(
                {
                    "start": int(start_time.timestamp() * 1000),
                    "end": int(end_time.timestamp() * 1000),
                }
            )
            # 更新开始时间为下一个区间的起点
            start_time = end_time
        return time_ranges

    def fetch_ledger(self, interval, created_at: int = 0) -> list[Ledger]:
        since, end = super().get_time_range(interval)
        ledgers = []

        trades_since, end = super().get_time_range(interval)
        my_trades = self.loop_fetch_my_trades(since=trades_since)
        map_my_trades = {}
        for trade in my_trades:
            map_my_trades[trade["info"]["trade_id"]] = trade["info"]["order_id"]

        time_ranges = self.divide_time_ranges(since)
        for time_range in time_ranges:
            logger.info(f"{self.account_name} fetch_ledgers_T time_range: {time_range}")
            ledgers.extend(
                self.fetch_ledgers_time_range(
                    time_range["start"], time_range["end"], map_my_trades
                )
            )
        return ledgers

    def fetch_ledgers_time_range(
            self, from_time: int, to_time: int, map_my_trades: dict
    ):
        offset = 0
        ledgers = []
        while True:
            params = {"type": "swap", "offset": offset}
            params["from"] = int(from_time / 1000)
            params["to"] = int(to_time / 1000)
            ccxt_ledgers = self.exchange.fetch_ledger(params=params)

            if len(ccxt_ledgers) == 0:
                break

            for ledger in ccxt_ledgers:
                item = self.build_ledger(
                    ledger, map_my_trades.get(ledger["info"]["trade_id"])
                )
                if not item:
                    continue
                ledgers.append(item)

            last_time = ccxt_ledgers[-1]["timestamp"]
            logger.info(
                f"length: {len(ccxt_ledgers)}, fee length: {len(ledgers)}, data_time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(last_time / 1000))}, since {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(from_time / 1000))}"
            )

            # 如果获取到的最后一个账单的时间戳小于 since，终止循环
            if last_time < from_time:
                break
            # 更新offset以获取下一批数据
            offset += len(ccxt_ledgers)
        return ledgers

    def build_ledger(self, ledger, order_id):
        contract = ledger["info"].get("contract", "")
        if not contract or "_" not in contract:
            asset = ""
            symbol = ""
        else:
            asset = contract.split("_")[1]
            symbol = contract.replace("_", "-")
        item = Ledger(
            name=self.account_name,
            exchange=self.exchange_id,
            asset=asset,
            symbol=symbol,
            ts=ledger["timestamp"],
            market_type=MarketType.UFUTURES.value,
            # market_id="%s_%s" % (time.time_ns(), ledger["info"]["trade_id"]),
            market_id="%s_%s_%s_%s"
                      % (
                          ledger["timestamp"],
                          ledger["info"]["balance"],
                          ledger["info"]["trade_id"],
                          symbol,
                      ),
            trade_id=ledger["info"]["trade_id"],
            order_id=order_id if order_id else "",
            ledger_type="",
            amount=float(ledger["info"]["change"]),
            info=json.dumps(ledger["info"]),
            created_at=int(time.time() * 1000),
        )
        if ledger["type"] == "trade" and ledger["info"]["type"] == "pnl":
            item.ledger_type = LedgerType.TRADE_PNL.value
            return item
        if ledger["type"] == "fee" and ledger["info"]["type"] == "fund":
            item.ledger_type = LedgerType.FUNDING_FEE.value
            return item
        if ledger["type"] == "fee" and ledger["info"]["type"] == "fee":
            item.ledger_type = LedgerType.COMMISSION_FEE.value
            return item
        return None
