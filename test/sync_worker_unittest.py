import asyncio
import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime

from quantguard.config.account import Account
from quantguard.common.enums import EventType, HealthStatus, ExchangeName, MarketType
from quantguard.exchange.exchange import Exchange
from quantguard.worker.sync.sync_v1 import SyncWorker, Sinker


class TestSyncWorker(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # 创建模拟Account
        self.mock_account = MagicMock(spec=Account)
        self.mock_account.name = "test_account"
        self.mock_account.access_key = "test_key"
        self.mock_account.secret_key = "test_secret"
        self.mock_account.passphrase = None
        self.mock_account.exchange = ExchangeName.BINANCE.value
        self.mock_account.market = MarketType.SPOT.value

        # 创建事件循环
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)

        # 创建SyncWorker实例
        self.worker = SyncWorker(
            account=self.mock_account,
            order_seconds=3600,
            ledger_seconds=3600,
            tables={"balance", "position", "funding_fee"},
            loop=self.loop,
            worker_type="producer"
        )

        # Mock Exchange和依赖项
        self.mock_exchange = MagicMock(spec=Exchange)
        self.worker.exchange = self.mock_exchange
        self.mock_exchange.exchange_id = ExchangeName.BINANCE.value

        # Mock Scheduler
        self.worker.scheduler = MagicMock()

        # Mock Sinker
        self.worker.sinker = MagicMock()

    async def asyncTearDown(self):
        # 清理事件循环
        tasks = [t for t in asyncio.all_tasks(self.loop) if not t.done()]
        for task in tasks:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        self.loop.close()
        asyncio.set_event_loop(None)

    @patch('quantguard.worker.sync.sync_v1.BackgroundScheduler')
    @patch('quantguard.worker.sync.sync_v1.QueueSync')
    @patch('quantguard.worker.sync.sync_v1.Sinker')
    async def test_init_producer(self, mock_sinker, mock_queue, mock_scheduler):
        """测试producer模式初始化"""
        # 准备mock scheduler实例
        mock_scheduler_instance = MagicMock()
        mock_scheduler.return_value = mock_scheduler_instance

        # 准备mock sinker实例
        mock_sinker_instance = MagicMock()
        mock_sinker.return_value = mock_sinker_instance

        # 重置worker状态
        self.worker.sinker = None

        # 执行初始化
        self.worker.init()

        # 验证scheduler是否被正确初始化
        mock_scheduler.assert_called_once()

        # 验证sinker是否被正确初始化
        mock_sinker.assert_called_once_with(self.mock_account.name, self.mock_exchange)

        # 验证是否添加了3个job
        self.assertEqual(mock_scheduler_instance.add_job.call_count, 3,
                         "应该添加3个定时任务：flush、fail_back_check、open_order_check")

        # 验证队列消费是否设置
        mock_queue.consume.assert_called_once()

    @patch('quantguard.worker.sync.sync_v1.QueueSync')
    async def test_init_consumer(self, mock_queue):
        """测试consumer模式初始化"""
        # 修改为consumer模式
        self.worker.worker_type = "consumer"

        # 执行初始化
        self.worker.init()

        # 验证
        self.assertEqual(mock_queue.consume.call_count, 2)

    @patch('quantguard.worker.sync.sync_v1.DBSync.sync_balance')
    @patch('quantguard.worker.sync.sync_v1.asyncio.to_thread')
    async def test_sync_balance(self, mock_to_thread, mock_sync):
        """测试余额同步"""
        # 准备mock数据
        mock_result = MagicMock()
        mock_result.parse.return_value = [{"asset": "BTC", "free": "1.0"}]
        mock_to_thread.return_value = [mock_result]

        # 执行测试
        await self.worker._sync_balance(123456789)

        # 验证
        mock_to_thread.assert_called_once_with(
            self.worker.exchange.fetch_balance, 123456789
        )
        mock_sync.assert_called_once()

    @patch('quantguard.worker.sync.sync_v1.HealthDao')
    @patch('quantguard.worker.sync.sync_v1.QueueSync')
    async def test_fail_back_check(self, mock_queue, mock_health):
        """测试失败回补检查"""
        # 准备mock数据
        mock_job = MagicMock()
        mock_job.next_run_time = datetime.now()
        self.worker.scheduler.get_job.return_value = mock_job

        # 模拟有失败记录
        mock_health.get_health_list_by_name_time.return_value = [
            MagicMock(status=HealthStatus.FAIL.value)
        ]

        # 执行测试
        self.worker.fail_back_check()

        # 验证
        mock_queue.produce.assert_called_once()

        mock_health.get_health_list_by_name_time.return_value = [
            MagicMock(status=HealthStatus.SUCCESS.value, ts=i) for i in range(18)
        ]
        # 执行测试
        self.worker.fail_back_check()
        # 验证
        mock_queue.produce.assert_called_once()  # 这里调用一次，相当于没有调用

        # 重置 Mock，避免累积调用次数
        mock_queue.reset_mock()

        mock_health.get_health_list_by_name_time.return_value = [
            MagicMock(status=HealthStatus.SUCCESS.value, ts=i) for i in range(17)
        ]
        # 执行测试
        self.worker.fail_back_check()
        # 验证
        mock_queue.produce.assert_called_once()

    @patch('quantguard.worker.sync.sync_v1.DBSync.sync_position')
    @patch('quantguard.worker.sync.sync_v1.asyncio.to_thread')
    async def test_sync_position(self, mock_to_thread, mock_sync):
        """测试仓位同步"""
        mock_result = MagicMock()
        mock_result.parse.return_value = [{"symbol": "BTC"}]
        mock_to_thread.return_value = [mock_result]

        await self.worker._sync_position(123456789)

        mock_sync.assert_called_once()


class TestSinker(unittest.TestCase):
    def setUp(self):
        self.mock_exchange = MagicMock(spec=Exchange)
        self.sinker = Sinker("test_account", self.mock_exchange)

    def test_on_order(self):
        """测试订单接收"""
        mock_order = MagicMock()
        self.sinker.on_order([mock_order])
        self.assertEqual(self.sinker.order_cache_queue.qsize(), 1)

    def test_on_ledger(self):
        """测试交易记录接收"""
        mock_ledger = MagicMock()
        self.sinker.on_ledger([mock_ledger])
        self.assertEqual(self.sinker.ledger_cache_queue.qsize(), 1)

    def test_on_event(self):
        """测试事件处理"""
        # 测试错误事件
        self.sinker.on_event(EventType.TIMEOUT_ERROR_EVENT, "test error")
        self.assertEqual(self.sinker.ws_error_queue.qsize(), 1)

        # 测试连接成功事件
        self.sinker.on_event(EventType.CONNECT_EVENT, None)
        self.assertEqual(self.sinker.ws_error_queue.qsize(), 1)  # 不应增加

        # 测试错误事件
        self.sinker.on_event(EventType.UNHANDLED_ERROR_EVENT, "test error")
        self.assertEqual(self.sinker.ws_error_queue.qsize(), 2)

    @patch('quantguard.worker.sync.sync_v1.HealthDao')
    @patch('quantguard.worker.sync.sync_v1.QueueSync')
    def test_flush(self, mock_queue, mock_health):
        """测试数据刷新"""
        # 准备测试数据
        mock_order = MagicMock()
        mock_order.to_dict.return_value = {"order": "data"}
        self.sinker.order_cache_queue.put(mock_order)

        mock_ledger = MagicMock()
        mock_ledger.to_dict.return_value = {"trade": "data"}
        self.sinker.ledger_cache_queue.put(mock_ledger)

        # 执行测试
        self.sinker._flush()

        # 验证生产者被调用过
        mock_queue.produce.assert_called()
        # 验证健康表被插入一次
        mock_health.upsert_health.assert_called_once()
