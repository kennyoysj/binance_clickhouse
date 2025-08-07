# 正常情况HTTP接口：调用所有的 binance 接口方法

# 正常情况 WEBSOCKET 接口数据返回

# 异常情况覆盖: 网络断网失去连接 on_event 相关处理
import unittest
from unittest.mock import MagicMock, patch
import asyncio
import ccxt
from ccxt import OperationRejected
import time

from quantguard.common.enums import MarketType, EventType
from quantguard.exchange.binance.binance import BinanceUnion
from quantguard.exchange.exchange import Interface, Exchange


class TestBinanceUnion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # This runs once before all tests
        cls.original_exchange_init = Exchange.__init__

    @classmethod
    def tearDownClass(cls):
        # Restore original __init__ after all tests
        Exchange.__init__ = cls.original_exchange_init

    def tearDown(self):
        # Cancel all pending tasks
        for task in asyncio.all_tasks(self.loop):
            task.cancel()

        # Close the loop
        self.loop.close()
        asyncio.set_event_loop(None)

    def setUp(self):
        self.config = {
            "apiKey": "test_key",
            "secret": "test_secret",
            "enableRateLimit": True
        }
        self.account_name = "test_account"

        # Create a complete mock for the exchange
        self.mock_exchange = MagicMock()

        # Create a proper mock for ccxt.binance
        self.mock_ccxt_binance = MagicMock()

        # Patch the Exchange.__init__ to properly initialize
        def mock_exchange_init(s, exchange_id, account_name, config: dict):
            s.exchange_id = exchange_id
            s.account_name = account_name
            s.exchange = self.mock_ccxt_binance  # Use our mock

        Exchange.__init__ = mock_exchange_init

        # Now initialize BinanceUnion with proper inheritance
        with patch('ccxt.binance', return_value=self.mock_ccxt_binance):
            self.binance_union = BinanceUnion(self.account_name, self.config)
            self.binance_union.exchange = self.mock_ccxt_binance  # Ensure it's set

        # Mock client_map
        self.binance_union.client_map = {
            MarketType.SPOT.value: MagicMock(),
            MarketType.UFUTURES.value: MagicMock(),
            MarketType.MARGIN.value: MagicMock()
        }

        # Mock callback
        self.mock_callback = MagicMock(spec=Interface)
        self.binance_union.call_back = self.mock_callback

        # Create a mock event loop
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.binance_union._loop = self.loop

    def test_initialization(self):
        # Test case 1: Portfolio margin account
        with patch('ccxt.binance') as mock_binance:
            mock_instance = MagicMock()
            mock_instance.papi_get_account.return_value = {}
            mock_binance.return_value = mock_instance

            # Use our custom Exchange.__init__
            Exchange.__init__ = lambda self, exchange_id, account_name, config: setattr(self, 'exchange', mock_instance)

            binance = BinanceUnion("test", self.config)
            self.assertTrue(binance.is_profile_margin)
            self.assertEqual(binance.limit, 500)

        # Test case 2: Regular account
        with patch('ccxt.binance') as mock_binance:
            mock_instance = MagicMock()
            mock_instance.papi_get_account.side_effect = OperationRejected("test")
            mock_binance.return_value = mock_instance

            # Use our custom Exchange.__init__
            Exchange.__init__ = lambda self, exchange_id, account_name, config: setattr(self, 'exchange', mock_instance)

            binance = BinanceUnion("test", self.config)
            self.assertFalse(binance.is_profile_margin)
            self.assertEqual(binance.limit, 1000)

    def test_build_config(self):
        # Test with market type
        config = self.binance_union._build_config(self.config, MarketType.SPOT.value)
        self.assertEqual(config['options']['defaultType'], 'spot')
        self.assertEqual(config['apiKey'], 'test_key')
        self.assertEqual(config['secret'], 'test_secret')

        # Test without market type
        config = self.binance_union._build_config(self.config)
        self.assertEqual(config['options']['defaultType'], 'spot')

    def test_init_client(self):
        with patch('ccxt.binance') as mock_binance:
            self.binance_union.init_client()
            self.assertEqual(len(self.binance_union.client_map), 3)
            self.assertIn(MarketType.SPOT.value, self.binance_union.client_map)
            self.assertIn(MarketType.UFUTURES.value, self.binance_union.client_map)
            self.assertIn(MarketType.MARGIN.value, self.binance_union.client_map)

    def test_fetch_balance(self):
        # Mock client responses
        mock_spot_client = self.binance_union.client_map[MarketType.SPOT.value]
        mock_spot_client.fetch_balance.return_value = {"info": {"spot_balance": "data"}}
        mock_spot_client.fetch_tickers.return_value = {"BTC/USDT": {"info": {"price": 50000}}}

        mock_futures_client = self.binance_union.client_map[MarketType.UFUTURES.value]
        mock_futures_client.papi_get_um_account.return_value = {"futures_balance": "data"}
        mock_futures_client.fetch_tickers.return_value = {"BTC/USDT": {"info": {"price": 50000}}}

        # Test fetching all balances
        balances = self.binance_union.fetch_balance()
        self.assertEqual(len(balances), 3)

        # Test fetching specific market type
        spot_balance = self.binance_union.fetch_balance(market_type=MarketType.SPOT.value)
        self.assertEqual(len(spot_balance), 1)
        self.assertEqual(spot_balance[0].info["data"]["price"]["BTC/USDT"]["price"], 50000)
        self.assertEqual(spot_balance[0].info["data"]["balance"]["spot_balance"], "data")

    def test_fetch_position(self):
        # Mock client responses
        mock_spot_client = self.binance_union.client_map[MarketType.SPOT.value]
        mock_spot_client.fetch_balance.return_value = {"info": {"spot_position": "data"}}

        mock_futures_client = self.binance_union.client_map[MarketType.UFUTURES.value]
        mock_futures_client.fetch_positions_risk.return_value = [{"info": {"futures_position": "data"}}]

        # Test fetching all positions
        positions = self.binance_union.fetch_position()
        self.assertEqual(len(positions), 1)

        # 现货没有仓位一说
        spot_position = self.binance_union.fetch_position(market_type=MarketType.SPOT.value)
        self.assertEqual(len(spot_position), 0)

    def test_fetch_order(self):
        # Mock client responses
        mock_client = self.binance_union.client_map[MarketType.SPOT.value]
        mock_client.fetch_orders.return_value = [{
            "info": {"order": "data"},
            "symbol": "BTC/USDT",
            "timestamp": 1234567890,
            "datetime": "2023-01-01"
        }]
        mock_client = self.binance_union.client_map[MarketType.UFUTURES.value]
        mock_client.fetch_orders.return_value = [{
            "info": {"order": "data"},
            "symbol": "BTC/USDT",
            "timestamp": 1234567890,
            "datetime": "2023-01-01"
        }]
        mock_client = self.binance_union.client_map[MarketType.MARGIN.value]
        mock_client.fetch_orders.return_value = [{
            "info": {"order": "data"},
            "symbol": "BTC/USDT",
            "timestamp": 1234567890,
            "datetime": "2023-01-01"
        }]

        # Test fetching orders
        now = int(time.time() * 1000)
        interval = 3600 * 1000  # 1 hour
        orders = self.binance_union.fetch_order(interval, now - interval)
        self.assertEqual(len(orders), 3)
        self.assertEqual(orders[0].info['data'][0]['order'], 'data')

        # Test with too large interval
        with self.assertRaises(ccxt.OperationRejected):
            self.binance_union.fetch_order(8 * 24 * 3600 * 1000, 0)

    def test_fetch_order_by_list(self):
        # Mock client and order data
        mock_client = self.binance_union.client_map[MarketType.SPOT.value]
        mock_client.fetch_order.return_value = {
            "info": {"order": "data"},
            "symbol": "BTC/USDT"
        }
        mock_client.market.return_value = {
            'precision': {'amount': 8},
            'quote': 'USDT'
        }

        # Test fetching orders by list
        orders = [
            MagicMock(market_type=MarketType.SPOT.value, market_order_id="123", base_asset="BTC", quote_asset="USDT")]
        result = self.binance_union.fetch_order_by_list(orders)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].info["data"][0]['order'], 'data')
        self.assertEqual(result[0].info["data"][0]['amount'], 8)
        self.assertEqual(result[0].info["data"][0]['quote'], 'USDT')

    def test_fetch_ledger(self):
        # Mock client responses
        mock_client = self.binance_union.client_map[MarketType.SPOT.value]
        mock_client.fetch_my_trades.return_value = [{
            "info": {"trade": "data"},
            "symbol": "BTC/USDT",
            "timestamp": 1234567890
        }]
        mock_client = self.binance_union.client_map[MarketType.UFUTURES.value]
        mock_client.fetch_my_trades.return_value = [{
            "info": {"trade": "data"},
            "symbol": "BTC/USDT",
            "timestamp": 1234567890
        }]
        mock_client = self.binance_union.client_map[MarketType.MARGIN.value]
        mock_client.fetch_my_trades.return_value = [{
            "info": {"trade": "data"},
            "symbol": "BTC/USDT",
            "timestamp": 1234567890
        }]
        # Test fetching ledger
        now = int(time.time() * 1000)
        interval = 3600 * 1000  # 1 hour
        ledger = self.binance_union.fetch_ledger(interval, now - interval)
        self.assertEqual(len(ledger), 3)
        self.assertEqual(ledger[0].info["data"][0]["trade"], 'data')
        # Test with too large interval
        with self.assertRaises(ccxt.OperationRejected):
            self.binance_union.fetch_ledger(8 * 24 * 3600 * 1000, 0)

    def test_fetch_funding_fee(self):
        # Mock client responses
        mock_client = self.binance_union.client_map[MarketType.UFUTURES.value]
        mock_client.fetch_funding_history.return_value = [{
            "info": {"funding": "data"},
            "symbol": "BTC/USDT"
        }]
        mock_client.fetch_funding_intervals.return_value = {
            "BTC/USDT": {"info": {"fundingIntervalHours": 8}}
        }

        # Test fetching funding fees
        now = int(time.time() * 1000)
        interval = 3600 * 1000  # 1 hour
        fees = self.binance_union.fetch_funding_fee(interval, now)
        self.assertEqual(len(fees), 3)
        self.assertEqual(fees[1].info["data"][0]["funding"], 'data')
        self.assertEqual(fees[1].info["data"][0]['period'], 28800)

    def test_event_subscribe(self):
        # Test event subscription
        mock_loop = MagicMock()
        self.binance_union.event_subscribe(mock_loop, self.mock_callback)

        # Should initialize websocket
        self.assertIsNotNone(self.binance_union._loop)
        self.assertIsNotNone(self.binance_union.call_back)

        # loop should not be None
        self.assertIsNone(self.binance_union.event_subscribe(None, self.mock_callback))

    @patch('ccxt.pro.binance')
    @patch('asyncio.create_task')
    def test_init_websocket(self, mock_create_task, mock_pro_binance):
        # Mock websocket client
        mock_ws = MagicMock()
        mock_ws.on_connected = MagicMock()  # Add this line
        mock_pro_binance.return_value = mock_ws

        # Create a mock coroutine for watch_orders_loop
        async def mock_watch_orders_loop():
            pass

        # Patch the watch_orders_loop method
        with patch.object(self.binance_union, 'watch_orders_loop',
                          side_effect=mock_watch_orders_loop):
            # Run the initialization
            self.binance_union.init_websocket()

            # Verify the websocket clients were created
            self.assertEqual(len(self.binance_union.ws_map), 2)

            # Verify on_connected callback was set
            self.assertEqual(mock_ws.on_connected,self.binance_union.on_connect)

            # Verify tasks were created
            self.assertEqual(mock_create_task.call_count, 2)

            # Verify the correct market types were used
            created_market_types = {
                call_args[0]  # market_type is second argument
                for call_args in mock_create_task.call_args_list
            }
            expected_market_types = {
                MarketType.SPOT.value,
                MarketType.UFUTURES.value
            }
            self.assertEqual(len(created_market_types), len(expected_market_types))

    def test_on_connect(self):
        # Test connection callback
        initial_connected_num = self.binance_union.connected_num

        # First connection
        self.binance_union.on_connect(MagicMock())
        self.assertEqual(self.binance_union.connected_num, initial_connected_num + 1)

        # Should not trigger success event until all connections are established
        self.mock_callback.on_event.assert_not_called()

        # Simulate all connections established
        self.binance_union.connected_num = len(self.binance_union.ws_map) - 1
        self.binance_union.on_connect(MagicMock())
        self.mock_callback.on_event.assert_called_with(EventType.CONNECT_EVENT, "success")

    def test_on_error(self):
        # Test timeout error
        timeout_error = TimeoutError("test timeout")
        self.binance_union.on_error(timeout_error)
        self.mock_callback.on_event.assert_called_with(EventType.TIMEOUT_ERROR_EVENT, timeout_error)

        # Test other errors
        other_error = Exception("test error")
        self.binance_union.on_error(other_error)
        self.mock_callback.on_event.assert_called_with(EventType.UNHANDLED_ERROR_EVENT, other_error)

    def test_on_order(self):
        # Test order callback
        test_order = MagicMock()
        self.binance_union.on_order([test_order])
        self.mock_callback.on_order.assert_called_with([test_order])

    def test_on_ledger(self):
        # Test ledger callback
        test_ledger = MagicMock()
        self.binance_union.on_ledger([test_ledger])
        self.mock_callback.on_ledger.assert_called_with([test_ledger])

    @patch('asyncio.create_task')
    @patch('ccxt.pro.binance')
    def test_watch_orders_loop(self, mock_pro_binance, mock_create_task):
        # 1. 准备mock数据
        mock_ws = MagicMock()
        mock_pro_binance.return_value = mock_ws

        # 预期的订单和交易数据
        expected_order = {
            "info": {"order": "data", "e": "executionReport", "amount": 8, "quote": "USDT"},
            "symbol": "BTC/USDT"
        }
        expected_trade = {
            "info": {"trade": "data", "amount": 8, "quote": "USDT"},
            "symbol": "BTC/USDT"
        }

        async def mock_watch_orders(params):
            if not hasattr(mock_watch_orders, 'count'):
                mock_watch_orders.count = 0
            mock_watch_orders.count += 1

            if mock_watch_orders.count == 1:
                return [{
                    "info": {"order": "data", "e": "executionReport"},
                    "trades": [{"info": {"trade": "data"}}],
                    "symbol": "BTC/USDT"
                }]
            else:
                raise asyncio.CancelledError("Test complete")

        # 2. 设置mock行为
        mock_ws.watch_orders = mock_watch_orders
        mock_ws.market.return_value = {
            'precision': {'amount': 8},
            'quote': 'USDT'
        }

        # 3. 创建并运行测试任务
        task = self.loop.create_task(
            self.binance_union.watch_orders_loop(mock_ws, MarketType.SPOT.value)
        )

        try:
            # 运行事件循环直到任务完成
            self.loop.run_until_complete(task)
        except asyncio.CancelledError:
            pass  # 预期的退出方式
        finally:
            # 4. 清理资源
            if not task.done():
                task.cancel()
                try:
                    self.loop.run_until_complete(task)
                except asyncio.CancelledError:
                    pass

        # 5. 验证结果
        # 验证on_order被调用，并检查参数
        self.mock_callback.on_order.assert_called_once()

        # 获取on_order的实际调用参数
        order_call_args = self.mock_callback.on_order.call_args[0][0]
        self.assertEqual(len(order_call_args), 1)  # 检查是否传入了1个订单

        # 验证订单内容
        actual_order = order_call_args[0].info['data'][0]
        self.assertEqual(actual_order['amount'], 8)
        self.assertEqual(actual_order['quote'], 'USDT')
        self.assertEqual(actual_order['order'], 'data')

        # 验证on_ledger被调用，并检查参数
        self.mock_callback.on_ledger.assert_called_once()

        # 获取on_ledger的实际调用参数
        ledger_call_args = self.mock_callback.on_ledger.call_args[0][0]
        self.assertEqual(len(ledger_call_args), 1)  # 检查是否传入了1个交易记录

        # 验证交易内容
        actual_trade = ledger_call_args[0].info['data'][0]
        self.assertEqual(actual_trade['amount'], 8)
        self.assertEqual(actual_trade['quote'], 'USDT')
        self.assertEqual(actual_trade['trade'], 'data')

    def test_check_ws_alive(self):
        # 1. 准备测试环境
        mock_ws1 = MagicMock()
        mock_ws2 = MagicMock()
        self.binance_union.ws_map = {
            MarketType.SPOT.value: mock_ws1,
            MarketType.UFUTURES.value: mock_ws2
        }

        # 2. 创建模拟的Future对象
        def create_mock_future(result):
            f = asyncio.Future()
            f.set_result(result)
            return f

        # 3. 模拟run_coroutine_threadsafe返回Future
        def mock_run_coroutine(coro, loop):
            # 立即执行协程获取结果
            try:
                result = self.loop.run_until_complete(coro)
                return create_mock_future(result)
            except Exception as e:
                f = asyncio.Future()
                f.set_exception(e)
                return f

        # 4. 测试全部成功的情况
        with patch('asyncio.run_coroutine_threadsafe', side_effect=mock_run_coroutine):
            with patch.object(self.binance_union, '_check_ws_alive', return_value=True):
                result = self.binance_union.check_ws_alive()
                self.assertTrue(result)  # 这里result是bool值

        # 5. 测试部分失败的情况
        with patch('asyncio.run_coroutine_threadsafe', side_effect=mock_run_coroutine):
            with patch.object(self.binance_union, '_check_ws_alive', side_effect=[True, False]):
                result = self.binance_union.check_ws_alive()
                self.assertFalse(result)  # 这里result是bool值

        # 6. 测试异常情况
        with patch('asyncio.run_coroutine_threadsafe', side_effect=mock_run_coroutine):
            with patch.object(self.binance_union, '_check_ws_alive', side_effect=Exception("Test error")):
                result = self.binance_union.check_ws_alive()
                self.assertFalse(result)  # 这里result是bool值


if __name__ == '__main__':
    unittest.main()