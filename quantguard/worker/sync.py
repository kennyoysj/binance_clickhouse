import ccxt
import traceback
from quantguard.dao.balance import Balance
import logging
from quantguard.dao.balance import BalanceDao
from quantguard.dao.position import PositionDao
from quantguard.dao.order import OrderDao
from quantguard.dao.ledger import LedgerDao
from quantguard.dao.funding_fee import FundingFee
import asyncio
from quantguard.config.account import Account
from quantguard.worker.worker import Worker
from quantguard.config import settings
import time
import copy

logger = logging.getLogger(__name__)


def batches(arr, batch_size):
    return [arr[i:i + batch_size] for i in range(0, len(arr), batch_size)]


# 交易所账单同步 worker
class SyncWorker(Worker):

    def __init__(self, account: Account, order_seconds: int, ledger_seconds: int, tables: set[str]):
        super().__init__(account)
        self.order_seconds = order_seconds
        self.ledger_seconds = ledger_seconds
        self.tables = tables

    async def run(self):
        logger.info(f"start {self.name} worker")
        await super().run(self.start)

    async def start(self):
        created_at = int(time.time() * 1000)
        tasks = []
        if "balance" in self.tables:
            tasks.append(self.sync_balance(created_at))
        if "position" in self.tables:
            tasks.append(self.sync_position(created_at))
        if "order" in self.tables:
            tasks.append(self.sync_order())
        if "ledger" in self.tables:
            tasks.append(self.sync_ledger())
        if "funding_fee" in self.tables:
            tasks.append(self.sync_funding_fee())
        await asyncio.gather(*tasks)

    async def sync_balance(self, created_at: int):
        try:
            balances: list[Balance] = self.exchange.fetch_balance(created_at)
        except ccxt.NetworkError as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch balance network error: {e}")
            return
        except Exception as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch balance exchange error: {e}")
            raise e

        exist_balances = BalanceDao().get_by_name(self.name)
        exist_balance_map = {}
        for bal in exist_balances:
            exist_balance_map[bal.asset] = bal
            bal.created_at = created_at
            bal.ts = created_at
            bal.info = ""
            bal.price = 0
            bal.total = 0
            bal.available = 0
            bal.frozen = 0
            bal.borrowed = 0
            bal.unrealized_pnl = 0

        save_balance_map = {key: value for key, value in exist_balance_map.items()}
        for balance in balances:
            save_balance_map[balance.asset] = balance

        msg = f"Sync balance for {self.exchange}(exchange):{self.name}(account) " \
              f"{len(save_balance_map.keys())}(updated):{len(exist_balance_map.keys())}(exists) balance records"
        logger.info(msg)

        for asset, balance in save_balance_map.items():
            result = BalanceDao().insert(balance)
            logger.info(f"exchange {self.name} balance insert result: {result}")
            result = BalanceDao().insert_snapshot(balance)
            logger.info(f"exchange {self.name} balance snapshot insert result: {result}")

    async def sync_position(self, created_at: int):
        try:
            positions = self.exchange.fetch_positions(created_at)
        except ccxt.NetworkError as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch position network error: {e}")
            return
        except Exception as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch position exchange error: {e}")
            raise e

        new_position_base_asset = []
        for position in positions:
            result = PositionDao().insert(position)
            logger.info(f"exchange {self.name} position insert result: {result}")
            result = PositionDao().insert_snapshot(position)
            logger.info(
                f"exchange {self.name} position snapshot insert result: {result}"
            )
            new_position_base_asset.append(position.base_asset)
        # db获取持仓信息
        # db存在，positions不存在则删除，snapshot数据新增一条0数据.
        db_positions = PositionDao().get_by_name(self.account.name)
        for db_position in db_positions:
            if (
                    db_position.quantity != 0
                    and db_position.base_asset not in new_position_base_asset
            ):
                item = copy.deepcopy(db_position)
                item.quantity = 0
                item.created_at = (
                    positions[0].created_at
                    if len(positions) > 0
                    else int(time.time() * 1000)
                )
                item.liquidation_price = (
                    item.liquidation_price if item.liquidation_price else ""
                )
                result = PositionDao().insert(item)
                logger.debug(
                    f"exchange {self.name} position inset zero result: {result}"
                )
                result = PositionDao().insert_snapshot(item)
                logger.info(
                    f"exchange {self.name} position snapshot inset zero result: {result}"
                )

    async def sync_order(self):
        try:
            orders = self.exchange.fetch_orders(self.order_seconds)
        except ccxt.NetworkError as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch order network error: {e}")
            return
        except Exception as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch order exchange error: {e}")
            return

        for bcs in batches(orders, 500):
            result = OrderDao().insert(bcs)
            logger.debug(f"exchange {self.name} order batch insert result: {result}")
        logger.info(f"exchange {self.name} order insert {len(orders)} rows")

    async def sync_ledger(self):
        try:
            ledgers = self.exchange.fetch_ledgers(self.ledger_seconds)
        except ccxt.NetworkError as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch ledger network error: {e}")
            return
        except Exception as e:
            logger.exception(e)
            logger.warning(f"exchange {self.name} fetch ledger exchange error: {e}")
            return

        for bcs in batches(ledgers, 500):
            result = LedgerDao().insert(bcs)
            logger.debug(f"exchange {self.name} ledger batch insert result: {result}")
        logger.info(f"exchange {self.name} ledger insert {len(ledgers)} rows")

    async def sync_funding_fee(self):
        """同步资金费率数据"""
        try:
            funding_fees = self.exchange.fetch_funding_fee()
            if funding_fees:
                FundingFee.batch_insert(funding_fees)
                logger.info(f"Successfully synced {len(funding_fees)} funding fees for {self.exchange.exchange_id}")
        except Exception as e:
            logger.error(f"Error syncing funding fees for {self.exchange.exchange_id}: {e}")
            logger.error(traceback.format_exc())
