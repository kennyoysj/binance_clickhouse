import time
import logging
import asyncio
import uuid
from asyncio import AbstractEventLoop
from queue import Queue
from typing import Any

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from quantguard.common.enums import MessageTopic, EventType, HealthStatus
from quantguard.config import settings
from quantguard.config.account import Account
from quantguard.dao.health import HealthDao
from quantguard.dao.order import OrderDao
from quantguard.exchange.exchange import Exchange, get_now_timestamp, Callback
from quantguard.utils.middleware.registered_type import RegisteredTypes
from quantguard.worker.sync.queue import QueueSync
from quantguard.worker.sync.storage import DBSync
from quantguard.worker.worker import Worker
from quantguard.exchange.message import Ledger, Order, FailBack

logger = logging.getLogger(__name__)

# 缓存历史数据
cache_interval = int(settings.CACHE_INTERVAL)
# ws 心跳失效时间
ws_heartbeat_interval = int(settings.HEARTBEAT_INTERVAL)
# 抢占间隔时长
check_interval = int(settings.PREEMPT_INTERVAL)

# 同步时长
sync_interval = int(settings.SYNC_INTERVAL)


# sinker 数据工人，负责数据的稳定性工作
# 详细参考：https://www.processon.com/view/link/68510dcac7884e2e72ac21f5?cid=6850e5d1b5360462d146490c 访问密码：LQ1A
class Sinker(Callback):
    """
        此类只用于对接ws，ws将数据写入该类的缓存中，该类将缓存定期拉取并发送到消息队列中
    """

    def __init__(self, account_name: str, exchange: Exchange):
        self.account_name = account_name
        self.exchange = exchange
        self.working_flag = False  # 抢占工作开始标识
        self.is_subscribe_init = False  # 已订阅标识
        # 只处理2个结构体：order、ledger
        mac_hex = '-'.join(
            ['{:02x}'.format((uuid.getnode() >> elements) & 0xff) for elements in range(0, 8 * 6, 8)][::-1])
        # 标识考虑使用mac地址|ip，用于抢占任务
        self.identifier = mac_hex
        self.order_cache_queue = Queue()
        self.ledger_cache_queue = Queue()
        self.ws_error_queue = Queue()  # 记录ws断开情况

    def on_order(self, orders: list[Order]):
        logger.info(f"sinker 接收到数据{orders}")
        for each in orders:
            self.order_cache_queue.put(each)

    def on_ledger(self, ledgers: list[Ledger]):
        logger.info(f"sinker 接收到数据{ledgers}")
        for each in ledgers:
            self.ledger_cache_queue.put(each)

    def on_event(self, event: EventType, data: Any):
        if event == EventType.TIMEOUT_ERROR_EVENT:
            # 如何在异常情况下不连续发送错误信息
            self.ws_error_queue.put(True)
        elif event == EventType.CONNECT_EVENT:  # 客户端连接成功则初始化连接时间
            pass
        elif event == EventType.UNHANDLED_ERROR_EVENT:
            logger.exception(data)
            self.ws_error_queue.put(True)

    def start(self):
        if not self.working_flag:
            self.working_flag = True

    def ws_is_alive(self):
        result = [self.ws_error_queue.get() for x in range(self.ws_error_queue.qsize())]
        if len(result) == 0:
            return True
        return False

    def _flush(self):
        # 这里采用获取当前时间来进行健康检查，如果当前时间的时差过大则认为错过了当前时间节点，当前时间节点检查失败需要fail back
        ts = int(get_now_timestamp() / check_interval / 1000) * check_interval * 1000
        all_orders: list[Order] = [self.order_cache_queue.get() for x in
                                   range(self.order_cache_queue.qsize())]  # 获取当前所有数据并写入
        all_trades: list[Ledger] = [self.ledger_cache_queue.get() for x in
                                    range(self.ledger_cache_queue.qsize())]
        logger.debug(f"order 于{ts} 写入数据库，总数量为{len(all_orders)}")
        if len(all_orders) == 0:
            if self.ws_is_alive():
                # 写入数据库认定写入任务完成
                HealthDao.upsert_health(self.account_name, HealthStatus.SUCCESS.value, ts)
                return
        QueueSync.produce([x.to_dict() for x in all_trades], MessageTopic.WS_BINANCE_TRADES_TOPIC.value)
        QueueSync.produce([x.to_dict() for x in all_orders], MessageTopic.WS_BINANCE_ORDERS_TOPIC.value)
        if self.ws_is_alive():
            # 写入数据库认定写入任务完成
            HealthDao.upsert_health(self.account_name, HealthStatus.SUCCESS.value, ts)
        else:
            # 写入数据库认定写入任务失败
            HealthDao.upsert_health(self.account_name, HealthStatus.FAIL.value, ts)


# SyncProducer 是以 account 为 Key 进行同步的，
# OKX:
#    每个 account 走 http 单独拉取, 那么多个 account 则顺序一个一个处理, 没问题，
#    这个机制更像一个 crontab worker
# BINANCE:
#    每个 account 同时保持 websocket + HTTP Failback (作为 failback 消息的consumer) 功能，
#    这个机制是一个 consumer worker
class SyncWorker(Worker, DBSync):
    # account: 用户信息
    # order_seconds: 同步订单的历史时间间隔
    # ledger_seconds: 同步 ledger 的历史时间间隔
    # tables: 需要同步的表结构：balance|position|order|ledger|funding_fee
    # worker_type: producer|consumer
    def __init__(self, account: Account, order_seconds: int, ledger_seconds: int,
                 tables: set[str], loop: AbstractEventLoop, worker_type: str):
        super().__init__(account, worker_type)
        self.order_seconds = order_seconds
        self.ledger_seconds = ledger_seconds
        self.tables = tables
        self.account = account
        self._loop = loop
        self.worker_type = worker_type
        self.scheduler = None
        self.sinker = None

    def init(self):
        if self.worker_type == "producer":
            self.scheduler = BackgroundScheduler()
            sinker = Sinker(self.account.name, self.exchange)
            self.exchange.event_subscribe(self._loop, sinker)
            # producer
            trigger_flush = CronTrigger(second='0,10,20,30,40,50')
            self.scheduler.add_job(
                sinker._flush,
                trigger=trigger_flush,
                id=self.name + "_flush",
                max_instances=1
            )
            trigger_fail_back = CronTrigger(second='0')
            self.scheduler.add_job(
                self.fail_back_check,
                trigger=trigger_fail_back,
                id=self.name + "fail_back_check",
                max_instances=1
            )
            trigger_open_order_check = CronTrigger(minute='0,10,20,30,40,50')
            self.scheduler.add_job(
                self.open_order_check,
                trigger=trigger_open_order_check,
                id=self.name + "open_order_check",
                max_instances=1
            )
            self.scheduler.start()
            self.sinker = sinker

            # producer 需要负责 failback 的生产和消费
            QueueSync.consume(
                self.handle_fail_back_message,
                MessageTopic.BINANCE_FAIL_BACK_TOPIC.value
            )

        if self.worker_type == "consumer":
            logger.debug("consumer start")
            # consumer
            QueueSync.consume(
                self.handle_order,
                MessageTopic.WS_BINANCE_ORDERS_TOPIC.value
            )
            QueueSync.consume(
                self.handle_ledger,
                MessageTopic.WS_BINANCE_TRADES_TOPIC.value
            )

    async def run(self):
        self.init()

        async def sync_forever():
            while True:
                batch_no = int(time.time() * 1000)
                try:
                    if "balance" in self.tables:
                        await self._sync_balance(batch_no)
                    if "position" in self.tables:
                        await self._sync_position(batch_no)
                    if "funding_fee" in self.tables:
                        await self._sync_funding_fee(self.ledger_seconds, batch_no)
                except Exception as e:
                    logger.exception(e)
                await asyncio.sleep(sync_interval)

        if self.worker_type == "producer":
            await sync_forever()

    async def _sync_balance(self, batch_no: int):
        results = await asyncio.to_thread(self.exchange.fetch_balance, batch_no)
        all_balance = []
        for each in results:
            datas = each.parse()
            all_balance.extend(datas)
        DBSync.sync_balance(batch_no=batch_no, account_name=self.account.name, balances=all_balance)

    async def _sync_position(self, batch_no: int):
        results = await asyncio.to_thread(self.exchange.fetch_position, batch_no)
        all_positions = []
        for each in results:
            datas = each.parse()
            all_positions.extend(datas)
        DBSync.sync_position(batch_no, self.account.name, all_positions)

    async def _sync_funding_fee(self, interval: int, batch_no: int):
        results = await asyncio.to_thread(self.exchange.fetch_funding_fee, interval * 1000, batch_no)
        all_funding_fees = []
        for each in results:
            datas = each.parse()
            all_funding_fees.extend(datas)
        DBSync.sync_funding_fee(batch_no, all_funding_fees)

    def handle_fail_back_message(self, msgs: list[dict]) -> bool:
        logger.debug(f"account: {self.account.name} handle fail back message: {msgs}")
        # 当接收到fail_back message后需要根据接收到的数据进行数据补回
        fail_msg = msgs[0]
        info = fail_msg.get("info")
        acc = info["acc"]
        end_ts = info["end_ts"]
        duration = info["duration"]
        trades = self.exchange.fetch_ledger(duration, created_at=end_ts - duration)
        batch_no = get_now_timestamp()
        all_trades = []
        for each in trades:
            each_trades = each.parse()
            all_trades.extend(each_trades)
        logger.info(f"fail back trades: {all_trades}")
        DBSync.sync_ledger(batch_no, all_trades)
        orders = self.exchange.fetch_order(duration, created_at=end_ts - duration)
        all_orders = []
        for each in orders:
            each_orders = each.parse()
            all_orders.extend(each_orders)
        logger.info(f"fail back orders: {orders}")
        DBSync.sync_order(batch_no, self.account.name, all_orders, True)
        return True

    def fail_back_check(self):
        # fail back检查机制
        job = self.scheduler.get_job(self.name + "fail_back_check")
        # 获取检查时间段的开始结束时间，这里在计划时间上减1秒保证数据的一致性 即 14:02:59 ~ 14:05:59
        end_ts = int(job.next_run_time.timestamp() * 1000) - 1000 - cache_interval * 1000

        start_ts = end_ts - cache_interval * 3 * 1000
        results = HealthDao.get_health_list_by_name_time(self.name, start_ts, end_ts)
        # cache 10s check 2s 0 | 2 4 6 8 10 | 12
        should_have_num = cache_interval * 3 / check_interval
        check_map = {}
        check_res = True
        for health in results:
            check_map[health.ts] = health.status
            # 检查时间段内有状态为Fail的情况下需要fail back
            if health.status == HealthStatus.FAIL.value:
                logger.info(f"检查时间段内有心跳失败的情况")
                check_res = False
        # todo 需要考虑某个时间点可能没有写入，我们认为该时间点数据有误
        if len(check_map.values()) < should_have_num:
            logger.info(f"检查时间段内有心跳丢失的情况: {len(check_map)}, should have num: {should_have_num}")
            check_res = False
        if not check_res:
            failMsg = FailBack(MessageTopic.BINANCE_FAIL_BACK_TOPIC.value, {"exchange": self.exchange.exchange_id}, {
                "acc": self.account.name,
                "end_ts": end_ts + 1000 - check_interval * 1000,
                "duration": cache_interval * 3 * 1000,
            })
            logger.info(f"心跳检查失败需要数据回补:{failMsg}")
            QueueSync.produce([failMsg.to_dict()], MessageTopic.BINANCE_FAIL_BACK_TOPIC.value)

    def open_order_check(self):
        # 每十分钟check一次open order并检查其状态是否正常并更新
        open_orders = OrderDao.get_open_orders(self.account.name)
        orders = self.exchange.fetch_order_by_list(open_orders)
        all_orders = []
        batch_no = get_now_timestamp()
        for each in orders:
            order = each.parse()
            all_orders.extend(order)
        DBSync.sync_order(batch_no, self.account.name, all_orders, True)

    def handle_order(self, orders: list[dict]) -> bool:
        all_orders = []
        batch_no = get_now_timestamp()
        for each in orders:
            exchange = each.get("meta").get("exchange")
            Parse = RegisteredTypes.get_class(f"{exchange}:Order")
            orders = Parse(**each).parse()
            all_orders.extend(orders)
        DBSync.sync_order(batch_no, self.account.name, all_orders, True)
        return True

    def handle_ledger(self, ledgers: list[dict]) -> bool:
        all_trades = []
        for each in ledgers:
            exchange = each.get("meta").get("exchange")
            Parse = RegisteredTypes.get_class(f"{exchange}:Ledger")
            trades = Parse(**each).parse()
            all_trades.extend(trades)
        DBSync.sync_ledger(get_now_timestamp(), all_trades, True)
        return True
