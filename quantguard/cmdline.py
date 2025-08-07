import asyncio
import threading
import time

import click
from logging.config import dictConfig

from quantguard.config import settings
from quantguard.config.account import init_account
from quantguard.worker.share import ShareWorker
from quantguard.worker.sync.sync_v1 import SyncWorker
from quantguard.worker.turnover import TurnoverWorker
from quantguard.worker.funding_fee import FundingFeeWorker
from quantguard.worker.staking import StakingWorker
from quantguard.worker.nav import MinuteNavWorker

import logging

logger = logging.getLogger(__name__)


def init_log():
    log_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "sample": {
                "format": "[%(asctime)s - %(name)s:%(lineno)d - %(levelname)s] %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "verbose": {
                "format": "[%(asctime)s - %(name)s:%(lineno)d - %(levelname)s] %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "console": {
                "formatter": "verbose",
                "level": "DEBUG",
                "class": "logging.StreamHandler",
            },
            "file": {
                "formatter": "verbose",
                "level": "DEBUG",
                "class": "logging.FileHandler",
                "filename": settings.LOG_FILE,  # 指定日志文件的路径
                "mode": "a",  # 'a' 表示追加模式, 'w' 表示覆盖模式
                "encoding": "utf-8",
            },
        },
        "loggers": {
            "": {"level": settings.LOG_LEVEL, "handlers": settings.LOG_HANDLER},
        },
    }

    dictConfig(log_config)


@click.group(invoke_without_command=True)
@click.pass_context
@click.option("-V", "--version", is_flag=True, help="Show version and exit.")
def main(ctx, version):
    if version:
        click.echo(settings.VERSION)
    elif ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
@click.option("--account", default="*", help="")
@click.option("--seconds", default=86400, help="", type=int)
@click.option("--tables", default="*", help="", type=str)
@click.option("--gap", default=360, help="", type=int)
def sync(account, seconds, tables, gap):
    _before_run()
    print(f"sync: {account} days: {seconds}")
    one_day = 86400
    order_seconds = one_day if seconds is None else seconds
    ledger_seconds = one_day if seconds is None else seconds
    tables = ["balance", "position", "order", "ledger", "funding_fee"] if tables == "*" else tables.split(",")
    run_sync_worker(account, order_seconds, ledger_seconds, tables, gap)


@main.command()
@click.option("--portfolio", default="*", help="")
def share(portfolio):
    _before_run()
    print(f"share portfolio: {portfolio}")
    run_share_worker(portfolio)


@main.command()
@click.option("--portfolio", default="*", help="")
def turnover(portfolio):
    _before_run()
    print(f"daily_sql portfolio: {portfolio}")
    run_turnover_worker(portfolio)


@main.command()
@click.option("--portfolio", default="*", help="")
def nav(portfolio):
    _before_run()
    print(f"nav portfolio: {portfolio}")
    run_nav_worker(portfolio)


@main.command()
def funding_fee():
    _before_run()
    worker = FundingFeeWorker(None)
    asyncio.run(worker.run())


@main.command()
def staking():
    _before_run()
    accounts = init_account()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    tasks = []
    for name, act in accounts.items():
        worker = StakingWorker(act)
        tasks.append(worker.run())
    loop.run_until_complete(asyncio.gather(*tasks))
    loop.close()


def _before_run():
    init_log()
    # set datadog ddtrace,
    # 将错误日志收集至 datadog, 步骤：
    # 1. 代码入口设置 ddtrace_config， 参考：https://gitlab.flyw.io/strategy/quantrade/-/blob/main/main.py?ref_type=heads#L41
    # 2. asyncio.create_task 收敛入口做ddtrace wrapper，如果不wrapper，不会被捕获。参考代码：https://gitlab.flyw.io/strategy/quantrade/-/blob/main/quantrade/misprice_funding_fee/common.py?ref_type=heads#L466
    # 3. 使用 ddtrace run 代替 python run, 参考：https://gitlab.flyw.io/strategy/quantrade/-/blob/main/Makefile?ref_type=heads#L23
    pass


def run_sync_worker(account, order_seconds: int, ledger_seconds: int, tables: set[str], gap: int):
    accounts = init_account()
    msg = f"sync worker load {len(accounts.keys())} account from config, then sync for account:{account}"
    logger.info(msg)

    def round():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        tasks = []
        for name, act in accounts.items():
            if act.name == account or account == "*":
                task = loop.create_task(SyncWorker(act, order_seconds, ledger_seconds, tables).run())
                tasks.append(task)
        loop.run_until_complete(asyncio.gather(*tasks))
        loop.close()

    while True:
        round()
        time.sleep(gap)


def run_share_worker(portfolio):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    tasks = []

    task = loop.create_task(ShareWorker(portfolio).run())
    tasks.append(task)
    loop.run_until_complete(asyncio.gather(*tasks))
    loop.close()


def run_nav_worker(portfolio):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    tasks = []

    task = loop.create_task(MinuteNavWorker(portfolio).run())
    logger.info(task)

    tasks.append(task)
    loop.run_until_complete(asyncio.gather(*tasks))
    loop.close()


def run_turnover_worker(portfolio):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    tasks = []
    task = loop.create_task(TurnoverWorker(portfolio).run())
    tasks.append(task)
    loop.run_until_complete(asyncio.gather(*tasks))
    loop.close()


@main.command()
@click.option("--account", default="*", help="")
@click.option("--seconds", default=86400, help="", type=int)
@click.option("--tables", default="*", help="", type=str)
@click.option("--role", default="producer", help="", type=str)  # producer or consumer
def sync_v1(account, seconds, tables, role):
    _before_run()
    print(f"sync: {account} days: {seconds}")
    one_day = 86400
    order_seconds = one_day if seconds is None else seconds
    ledger_seconds = one_day if seconds is None else seconds
    tables = ["balance", "position", "order", "ledger", "funding_fee"] if tables == "*" else tables.split(",")
    run_sync_worker_v1(account, order_seconds, ledger_seconds, tables, role)


def run_sync_worker_v1(account, order_seconds: int, ledger_seconds: int, tables: set[str], role: str = "producer"):
    accounts = init_account()
    msg = f"sync worker load {len(accounts.keys())} account from config, then sync for account:{account}"
    logger.info(msg)
    _loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_loop)
    tasks = []
    for name, act in accounts.items():
        if act.name == account or account == "*":
            task = _loop.create_task(SyncWorker(act, order_seconds, ledger_seconds, tables, _loop, role).run())
            tasks.append(task)
    _loop.run_until_complete(asyncio.gather(*tasks))
    _loop.run_forever()




if __name__ == "__main__":
    import sys

    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    thread0 = threading.Thread(target=sync_v1)
    thread0.start()
    thread1 = threading.Thread(target=run_sync_worker_v1, args=("*", 86400, 86400, "*", "consumer"))
    thread1.start()
    thread0.join()
    thread1.join()

