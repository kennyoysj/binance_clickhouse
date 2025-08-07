import asyncio
import copy
import logging
import time
from asyncio import AbstractEventLoop

from re import T
from threading import Lock
from typing import Type, Any, Callable

import ccxt

import quantguard.dao
from quantguard.common.enums import MarketType, MessageTopic, ExchangeName, EventType
from quantguard.config import settings
from quantguard.exchange.binance.common.binanceEnum import parse_market
from quantguard.exchange.binance.parser import *
from quantguard.exchange.exchange import Exchange, Callback
import ccxt.pro

"""
这里是数据处理层，需要和各个数据连接层进行连接完成数据的相关操作，如果要在此处实现定期抢占并发送消息的方法方法必须保证在account层面是单例并且不会被随意销毁
"""

all_symbols = settings.TRADE_SYMBOLS

logger = logging.getLogger(__name__)


class BinanceUnion(Exchange):

    def __init__(self, account_name: str, config: dict):
        """
        初始化时导入相应的需要连接的类
        """
        super().__init__(ExchangeName.BINANCE, account_name, config)
        logger.info(config)
        self.account_name = account_name
        self.config = config
        self._lock = Lock()
        self.ws_map: dict[str, ccxt.pro.binance] = {}
        self.client_map: dict[str, ccxt.binance] = {}
        try:
            self.exchange: ccxt.binance
            self.exchange.papi_get_account()
            self.is_profile_margin = True
            self.limit = 500
        except ccxt.OperationRejected as e:
            logger.info(f"判断是否统一账号结果: {e}")
            self.is_profile_margin = False
            self.limit = 1000
        self.market_types = [MarketType.SPOT.value, MarketType.UFUTURES.value, MarketType.MARGIN.value]
        self._loop: AbstractEventLoop | None = None
        self.call_back: Callback | None = None
        self.connected_num = 0
        if config.get("work_type", "producer") == "producer":
            self.init_client()

    def get_key(self, market_type: str):
        return self.account_name + market_type + "1" if self.is_profile_margin else "0"

    def init_client(self):
        for market_type in self.market_types:
            _config = copy.deepcopy(self.config)
            _config = self._build_config(_config, market_type)
            client = ccxt.binance(_config)
            self.client_map[market_type] = client

    def _build_config(self, config: dict, market_type=None) -> dict:
        """
            创建连接配置
        """
        api_key = config.get("apiKey")
        api_secret = config.get("secret")
        if market_type:
            defaultType = market_type
        else:
            defaultType = MarketType.SPOT.value
        init_config = {
            'apiKey': api_key,
            'secret': api_secret,
            'options': {
                'defaultType': parse_market(defaultType),
                # 'spot' 现货, 'future' 期货(永续), 'margin' 保证金, 'delivery' 交割, 'option' 期权, 'unified'
                'adjustForTimeDifference': True,  # 自动调整时差
                'WS_HEARTBEAT_INTERVAL': 500,
                'listenKeyRefreshRate': 1200000
            },  # 合约交易
            'enableRateLimit': config.get("enableRateLimit"),
        }
        return init_config

    def init_websocket(self) -> None:
        logger.info(f"{self.account_name} websocket 初始化")
        tasks = []
        for market_type in self.market_types:
            if self.is_profile_margin and market_type == MarketType.MARGIN.value:
                continue
            ws = ccxt.pro.binance(self._build_config(self.config, market_type))
            ws.on_connected = self.on_connect
            self.ws_map[market_type] = ws
        for market_type in self.market_types:
            ws = self.ws_map.get(market_type)
            if ws:
                task = asyncio.create_task(self.watch_orders_loop(ws, market_type))
        logger.info(f"数据订阅完成")

    def on_connect(self, client, message=None):
        logger.info(f"{self.account_name} connected, url:{client.url}, message: {message}")
        with self._lock:
            self.connected_num += 1
            if self.connected_num == len(self.ws_map.keys()):
                self.call_back.on_event(EventType.CONNECT_EVENT, "success")

    async def watch_orders_loop(self, ws: ccxt.pro.binance, market_type=None) -> None:
        if self.is_profile_margin and market_type == MarketType.UFUTURES.value:
            param = self.init_param()
        elif self.is_profile_margin and market_type == MarketType.MARGIN.value:
            return
        else:
            param = {}
        while True:
            try:
                logger.info(f"开始获取订单")
                orders = await ws.watch_orders(params=param)  # 监听订单事件
                logger.info(f"订单数据获取{orders}")
                try:
                    await ws.load_markets()
                except:
                    pass
                for order in orders:
                    order_info = order['info']
                    symbol = ws.market(order.get("symbol"))
                    amount = symbol.get('precision').get("amount")
                    order_info["amount"] = amount
                    order_info["quote"] = symbol.get("quote")
                    all_orders = [order_info]
                    if self.is_profile_margin and order_info.get("e") == "executionReport" and market_type == MarketType.UFUTURES.value:
                        order_market = MarketType.MARGIN.value
                    else:
                        order_market = market_type
                    parse_order = self._build_message(Order, all_orders, MessageTopic.WS_BINANCE_ORDERS_TOPIC.value,
                                                order_market)
                    self.on_order([parse_order])
                    trades = order.get('trades')
                    all_trades = []
                    for trade in trades:
                        trade_info = trade['info']
                        symbol = ws.market(trade.get("symbol"))
                        amount = symbol.get('precision').get("amount")
                        trade_info["amount"] = amount
                        trade_info["quote"] = symbol.get("quote")
                        all_trades.append(trade_info)
                    if len(all_trades) > 0:
                        ledger = self._build_message(Ledger, all_trades, MessageTopic.WS_BINANCE_TRADES_TOPIC.value,
                                                     order_market)
                        self.on_ledger([ledger])
            except ccxt.pro.NetworkError as e:
                self.on_error(TimeoutError(e))
            except ccxt.pro.ExchangeError as e:
                self.on_error(TimeoutError(e))
            except Exception as e:
                self.on_error(e)

    def check_ws_alive(self):
        for ws in self.ws_map.values():
            asyncio.set_event_loop(self._loop)
            future = asyncio.run_coroutine_threadsafe(self._check_ws_alive(ws), self._loop)
            try:
                if not future.result():  # 正确获取Future的结果
                    return False
            except Exception:
                return False
        return True

    async def _check_ws_alive(self, ws: ccxt.pro.binance) -> bool:
        try:
            await ws.keep_alive_listen_key()
            return True
        except Exception as e:
            logger.exception(e)
            return False

    def fetch_balance(self, created_at: int = 0, **kwargs) -> list[Balance]:
        market_type = kwargs.get("market_type")
        market_types = []
        if market_type:
            market_types.append(market_type)
        else:
            market_types = self.market_types
        results = []
        for market_type in market_types:
            if market_type == MarketType.UFUTURES.value and self.is_profile_margin:
                result = self._fetch_account(market_type)
            else:
                result = self._fetch_balance(market_type)
            results.append(result)
        return results

    def _fetch_account(self, market_type) -> Balance:
        if self.is_profile_margin:
            client: ccxt.binance = self.client_map.get(market_type)
            result = client.papi_get_um_account()
            prices = client.fetch_tickers(symbols=all_symbols)
            all_prices = {}
            for key in prices.keys():
                each_price = prices.get(key)
                all_prices[key] = each_price["info"]
            info = {
                "balance": result,
                "price": all_prices
            }
            balance = self._build_message(Balance, info, MessageTopic.BINANCE_BALANCE_TOPIC, market_type)
            return balance
        return None

    def fetch_ledger(self, interval, created_at: int = 0, **kwargs) -> list[Ledger]:
        if interval > 7 * 24 * 60 * 60 * 1000:
            raise ccxt.OperationRejected("开始结束时间禁止超过7天")
        market_type = kwargs.get("market_type")
        market_types = []
        if market_type:
            market_types.append(market_type)
        else:
            market_types = self.market_types
        results = []
        for market_type in market_types:
            result = self._fetch_ledger(all_symbols, market_type, created_at, created_at + interval)
            results.append(result)
        return results

    def fetch_order(self, interval, created_at: int = 0, **kwargs) -> list[Order]:
        if interval > 7 * 24 * 60 * 60 * 1000:
            raise ccxt.OperationRejected("开始结束时间禁止超过7天")
        market_type = kwargs.get("market_type")
        market_types = []
        if market_type:
            market_types.append(market_type)
        else:
            market_types = self.market_types
        results = []
        for market_type in market_types:
            result = self._fetch_order(all_symbols, market_type, created_at,
                                       created_at + interval)
            results.append(result)
        return results

    def fetch_order_by_list(self, orders: list[quantguard.dao.Order]) -> list[Order]:
        all_orders = []
        if self.is_profile_margin:
            param = self.init_param()
        else:
            param = {}
        for each in orders:
            market_type = each.market_type
            client = self.client_map.get(market_type)
            order = client.fetch_order(each.market_order_id, each.base_asset + each.quote_asset, params=param)
            info = order["info"]
            symbol = client.market(order.get("symbol"))
            amount = symbol.get('precision').get("amount")
            info["amount"] = amount
            info["quote"] = symbol.get("quote")
            each_order = self._build_message(Order, [info], MessageTopic.BINANCE_ORDERS_TOPIC.value, market_type)
            all_orders.append(each_order)
        return all_orders

    def fetch_position(self, created_at: int = 0, **kwargs) -> list[Position]:
        market_type = kwargs.get("market_type")
        market_types = []
        if market_type:
            market_types.append(market_type)
        else:
            market_types = self.market_types
        results = []
        for market_type in market_types:
            if(market_type == MarketType.MARGIN.value or market_type == MarketType.SPOT.value):
                continue
            result = self._fetch_position(market_type)
            results.append(result)
        return results

    def fetch_funding_fee(self, interval, created_at: int = 0, **kwargs) -> list[FundingFee]:
        market_type = kwargs.get("market_type")
        market_types = []
        if market_type:
            market_types.append(market_type)
        else:
            market_types = self.market_types
        results = []
        for market_type in market_types:
            result = self._fetch_funding_fee(market_type, created_at - interval, created_at)
            results.append(result)
        return results

    def event_subscribe(self, _loop: AbstractEventLoop, call_back: Callable, **kwargs):
        self.call_back = call_back
        if self._loop:
            return
        if not _loop:
            raise Exception("loop不能为空")
        self._loop = _loop
        self.init_websocket()

    def on_error(self, e: Exception):
        if isinstance(e, TimeoutError) :
            logger.error(f"binance network error: {e}")
            self.call_back.on_event(EventType.TIMEOUT_ERROR_EVENT, e)
        else:
            self.call_back.on_event(EventType.UNHANDLED_ERROR_EVENT, e)

    def on_order(self, orders: list[Order]):
        self.call_back.on_order(orders)

    def on_ledger(self, ledgers: list[Ledger]):
        self.call_back.on_ledger(ledgers)

    def _fetch_balance(self, market_type) -> Balance:
        params = {
            "type": parse_market(market_type)
        }
        if self.is_profile_margin and market_type == MarketType.MARGIN.value:
            params = self.init_param(params)
        client = self.client_map.get(market_type)
        logger.debug(f"_fetch_balance: {market_type}, client:{client}, params: {params}")
        result = client.fetch_balance(params=params)
        prices = client.fetch_tickers(symbols=all_symbols)
        all_prices = {}
        for key in prices.keys():
            each_price = prices.get(key)
            all_prices[key] = each_price["info"]
        info = {
            "balance": result["info"],
            "price": all_prices
        }
        balance = self._build_message(Balance, info, MessageTopic.BINANCE_BALANCE_TOPIC, market_type)
        return balance

    def _fetch_position(self, market_type) -> Position:
        params = {
            "type": parse_market(market_type)
        }
        if market_type == MarketType.UFUTURES.value:
            params["subType"] = "linear"
        else:
            params["subType"] = "inverse"
        params = self.init_param(params)

        client = self.client_map.get(market_type)
        results = client.fetch_positions_risk(params=params)
        infos = []
        for each in results:
            info = each["info"]
            symbol_info = client.market(info.get("symbol"))
            amount = symbol_info.get('precision').get("amount")
            info["amount"] = amount
            info["quote"] = symbol_info.get("quote")
            infos.append(info)
        position = self._build_message(Position, infos, MessageTopic.BINANCE_POSITION_TOPIC, market_type)
        return position

    def _fetch_order(self, symbols, market_type, start_ts, end_ts) -> Order:
        all_orders = []
        for symbol in symbols:
            orders = self.fetch_all_orders(symbol, start_ts, end_ts, market_type)
            all_orders.extend(orders)
        return self._build_message(Order, all_orders, MessageTopic.BINANCE_ORDERS_TOPIC.value, market_type)

    def fetch_all_orders(self, symbol: str, start_time: int, end_time: int, market_type: str):
        """获取指定时间范围内的所有订单（自动处理分页和限流）"""
        all_orders = []
        end_timestamp = end_time
        while True:
            try:
                # Binance单次最多返回1000条订单
                params = {
                    'limit': self.limit,
                    'type': parse_market(market_type)
                }
                if end_timestamp:
                    params['until'] = end_timestamp
                if self.is_profile_margin and market_type in (MarketType.UFUTURES.value, MarketType.MARGIN.value):
                    params = self.init_param(params)
                client = self.client_map.get(market_type)
                orders = client.fetch_orders(symbol, start_time, params["limit"], params)
                if not orders:
                    break
                for order in orders:
                    info = order["info"]
                    symbol_info = client.market(order.get("symbol"))
                    amount = symbol_info.get('precision').get("amount")
                    info["amount"] = amount
                    info["quote"] = symbol_info.get("quote")
                    all_orders.append(info)
                logger.info(f"已获取 {len(orders)} 条订单，最新时间: {orders[-1]['datetime']}")

                # 更新查询起始时间为最后订单的时间+1ms（避免重复）
                start_time = orders[-1]['timestamp'] + 1

                # 达到结束时间或者数量没有到满(说明该时间段的orders已经全部取出)则退出
                if (end_timestamp and start_time >= end_timestamp) or len(orders) < self.limit:
                    break

                # 严格遵守API限速
                time.sleep(client.rateLimit / 1000)

            except ccxt.NetworkError as e:
                logger.info(f"网络错误: {e}, 10秒后重试...")
                time.sleep(10)
            except ccxt.ExchangeError as e:
                logger.info(f"交易所错误: {e}")
                if 'Too many requests' in str(e):
                    time.sleep(60)
                else:
                    break
        return all_orders

    def _fetch_ledger(self, symbols, market_type, start_ts, end_ts) -> Ledger:
        all_trades = []
        for symbol in symbols:
            # 获取时间段内的更新过的成交明细用于给订单更新数据（也需要将传入时间内的成交更新）
            client = self.client_map.get(market_type)
            trades = self.fetch_all_trades(symbol, start_ts, end_ts, market_type, client)
            all_trades.extend(trades)
        ledger = self._build_message(Ledger, all_trades, MessageTopic.BINANCE_TRADES_TOPIC.value, market_type)
        return ledger

    def fetch_all_trades(self, symbol, start_time: int, end_time: int, market_type: str, client: ccxt.binance) -> list[
        dict]:
        """
            获取指定币对的所有成交
            :return 成交列表
        """
        since = start_time
        to = end_time
        step = 7 * 24 * 3600 * 1000  # 开始结束时间不得超过7天
        end_timestamp = to if (to - since) < step else since + step
        all_trades = []
        index = 10
        # change_orders = {}
        limit = self.limit
        while index > 0:
            index -= 1
            try:
                param = {
                    "until": end_timestamp,
                    "type": parse_market(market_type)
                }
                if self.is_profile_margin and market_type in (MarketType.UFUTURES.value, MarketType.MARGIN.value):
                    param = self.init_param(param)
                trades = client.fetch_my_trades(symbol, since=since, limit=limit, params=param)
                for each in trades:
                    all_trades.append(each["info"])
                if len(trades) < limit:  # 说明该时间段的trades数据已经全部获取
                    since = end_timestamp + 1
                else:
                    since = trades[-1]["timestamp"] + 1
                if since >= end_timestamp:
                    if end_timestamp >= to:
                        break
                    end_timestamp = to if (to - since) < step else since + step
            except Exception as e:
                logger.error(e)
        return all_trades

    def _fetch_funding_fee(self, market_type, start_ts, end_ts) -> FundingFee:
        param = {
            "type": parse_market(market_type),
            "since": start_ts,
            "until": end_ts
        }
        if market_type == MarketType.SPOT.value or market_type == MarketType.MARGIN.value:
            return self._build_message(FundingFee, [], MessageTopic.BINANCE_LEDGER_TOPIC, market_type)
        elif market_type == MarketType.UFUTURES.value:
            param["subType"] = "linear"
        param = self.init_param(param)
        limit = self.limit
        client = self.client_map.get(market_type)
        funding_rates = client.fetch_funding_intervals()
        funding_fees = client.fetch_funding_history(since=param["since"], limit=limit, params=param)
        all_fees = []
        for each in funding_fees:
            info = each["info"]
            period = int(funding_rates.get(each["symbol"], {}).get("info", {}).get('fundingIntervalHours'))
            info["period"] = period * 60 * 60
            all_fees.append(info)
        return self._build_message(FundingFee, all_fees, MessageTopic.BINANCE_LEDGER_TOPIC, market_type)

    def _build_message(self, clazz: Type[T], info: Any, topic: str, type: str) -> T:
        kwargs = {
            "info": {
                "data": info
            },
            "topic": topic,
            "meta": {
                "exchange": ExchangeName.BINANCE.value,
                "acc": self.account_name,
                "market_type": type,
                "is_portfolio_margin": self.is_profile_margin,
            }
        }
        res = clazz(**kwargs)
        return res

    def init_param(self, param: dict = None):
        if param is None:
            return {
                "portfolioMargin": self.is_profile_margin
            }
        param["portfolioMargin"] = self.is_profile_margin
        return param
