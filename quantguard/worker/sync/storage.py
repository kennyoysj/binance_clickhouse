import copy
import logging
import time

from quantguard.common.enums import LedgerType
from quantguard.dao.balance import Balance, BalanceDao
from quantguard.dao.funding_fee import FundingFee
from quantguard.dao.ledger import Ledger, LedgerDao
from quantguard.dao.order import Order, OrderDao
from quantguard.dao.position import PositionDao, Position

logger = logging.getLogger(__name__)


def batches(arr, batch_size):
    return [arr[i:i + batch_size] for i in range(0, len(arr), batch_size)]


class DBSync:
    @staticmethod
    def sync_balance(batch_no: int, account_name: str, balances: list[Balance]) -> bool:
        # batch_no 是当前写入的时间戳，覆盖数据的 updated_at
        # 一次性写入全部的
        # 需要考虑删除的，全部置0, 每个 account_name + market_type 为 key， balances 没有的数据全部标记为空
        save_balance_map = {}
        for balance in balances:
            key = balance.asset + ("" if balance.market_type is None else balance.market_type)
            balance.created_at = batch_no
            save_balance_map[key] = balance
        exist_balances = BalanceDao().get_by_name(account_name)
        delete_balances = []
        for bal in exist_balances:
            key = bal.asset + ("" if bal.market_type is None else bal.market_type)
            if key in save_balance_map:
                continue
            bal.created_at = batch_no
            bal.ts = batch_no
            bal.info = ""
            bal.price = 0
            bal.total = 0
            bal.available = 0
            bal.frozen = 0
            bal.borrowed = 0
            bal.unrealized_pnl = 0
            bal.u_time = batch_no
            bal.c_time = batch_no
            delete_balances.append(bal)
        msg = f"Sync balance for : {account_name}(account) " \
              f"{len(save_balance_map.keys())}(updated) balance records"
        logger.info(msg)

        BalanceDao.insert_batch(balances)
        balances.extend(delete_balances)
        BalanceDao.insert_snapshot_batch(balances)
        BalanceDao.delete_not_exist(delete_balances)
        return True

    @staticmethod
    def sync_position(batch_no: int, account_name: str, positions: list[Position]) -> bool:
        # batch_no 是当前写入的时间戳，覆盖数据的 updated_at
        # 一次性写入全部
        # 需要考虑删除的，全部置0
        logger.debug(f"Sync positions for: {account_name}")
        # db获取持仓信息
        # db存在，positions不存在则删除，snapshot数据新增一条0数据.
        db_positions = PositionDao().get_by_name(account_name)
        # 获取db中存在，返回值中不存在的数据
        exist_positions = {}
        for each in positions:
            exist_positions[each.market_type + each.base_asset + each.quote_asset] = each
            each.created_at = batch_no
        delete_positions = []
        for each in db_positions:
            key = each.market_type+each.base_asset+each.quote_asset
            if key in exist_positions:
                continue
            data = {
                "name": account_name,  # 账户名
                "exchange": each.exchange,  # 交易所
                "market_type": each.market_type,  # 交易市场类型
                "base_asset": each.base_asset,  # 基础资产
                "quote_asset": each.quote_asset,  # 计价资产
                "ts": batch_no,  # 开仓时间
                "position_side": "",  # 仓位方向
                "dimension": "Quantity",  # 交易量维度
                "quantity": 0.0,  # 仓位数量
                "average_price": 0.0,  # 开仓均价
                "unrealized_pnl": 0.0,  # 未实现盈亏
                "liquidation_price": 0.0,  # 爆仓价格
                "contract_size": 0.0,  # 合约大小
                "info": "",
                "created_at": batch_no,  # 创建时间
                "u_time": batch_no,
                "c_time": batch_no
            }
            delete_position = Position(**data)
            delete_positions.append(delete_position)
        PositionDao.insert_batch(positions)
        positions.extend(delete_positions)
        PositionDao.insert_snapshot_batch(positions)
        PositionDao.delete_not_exist(delete_positions)
        return True

    @staticmethod
    def sync_order(batch_no: int, account_name, orders: list[Order], fill_commission=False) -> bool:
        if fill_commission:
            order_ids = [str(x.market_order_id) for x in orders]
            commissions = LedgerDao.get_by_order_ids(order_ids, LedgerType.COMMISSION_FEE.value, account_name)
            order_commission_map = {}
            for each in commissions:
                commission_fee = order_commission_map.get(each.order_id, 0)
                commission_fee += each.amount
                order_commission_map[each.order_id] = commission_fee
            for order in orders:
                order.commission = max(order_commission_map.get(order.market_order_id, 0.0), float(order.commission))
        for order in orders:
            order.created_at = batch_no
        for bcs in batches(orders, 500):
            result = OrderDao.insert(bcs)
            logger.debug(f"exchange {account_name} order batch insert result: {result}")
        logger.info(f"exchange {account_name} order insert {len(orders)} rows")
        return True

    @staticmethod
    def sync_ledger(batch_no: int, ledgers: list[Ledger], update_order_commission=False) -> bool:
        for each in ledgers:
            each.created_at = batch_no
        for bcs in batches(ledgers, 500):
            result = LedgerDao.insert(bcs)
            logger.debug(f"exchange ledger batch insert result: {result}")
        logger.info(f"exchange ledger insert {len(ledgers)} rows")
        if update_order_commission:
            DBSync.update_order_commission(ledgers)
        return True

    @staticmethod
    def update_order_commission(ledgers: list[Ledger]) -> bool:
        logger.info(f"exchange ledger insert {len(ledgers)} rows")
        result = LedgerDao.get_sum_commission(ledgers)
        OrderDao.update_commission(result)
        return True

    @staticmethod
    def sync_funding_fee(batch_no: int, fees: list[FundingFee]) -> bool:
        """同步资金费率数据"""
        for each in fees:
            each.created_at = batch_no
        for bcs in batches(fees, 500):
            result = FundingFee.batch_insert(bcs)
            logger.debug(f"exchange ledger batch insert result: {result}")
        logger.info(f"Successfully synced {len(fees)} funding fees")
        return True


class BaseImpl:
    @staticmethod
    async def _upsert_balances(balances: list[Balance], account_name: str, created_at: int):
        # exist_balances = BalanceDao().get_by_name(account_name)
        # exist_balance_map = {}
        # for bal in exist_balances:
        #     key = bal.asset + ("" if bal.market_type is None else bal.market_type)
        #     exist_balance_map[key] = bal
        #     bal.created_at = created_at
        #     bal.ts = created_at
        #     bal.info = ""
        #     bal.price = 0
        #     bal.total = 0
        #     bal.available = 0
        #     bal.frozen = 0
        #     bal.borrowed = 0
        #     bal.unrealized_pnl = 0
        #
        # save_balance_map = {key: value for key, value in exist_balance_map.items()}
        save_balance_map = {}
        for balance in balances:
            key = balance.asset + ("" if balance.market_type is None else balance.market_type)
            save_balance_map[key] = balance

        msg = f"Sync balance for : {account_name}(account) " \
              f"{len(save_balance_map.keys())}(updated) balance records"
        logger.info(msg)

        for asset, balance in save_balance_map.items():
            result = BalanceDao().insert(balance)
            # logger.info(f"exchange {account_name} balance insert result: {result}")
            result = BalanceDao().insert_snapshot(balance)
            # logger.info(f"exchange {account_name} balance snapshot insert result: {result}")

    @staticmethod
    async def _upsert_positions(positions: list[Position], account_name: str):
        new_position_base_asset = []
        logger.info(f"Sync positions for: {account_name}")
        for position in positions:
            result = PositionDao().insert(position)
            logger.info(f"exchange {account_name} position insert result: {result}")
            result = PositionDao().insert_snapshot(position)
            logger.info(
                f"exchange {account_name} position snapshot insert result: {result}"
            )
            new_position_base_asset.append(position.base_asset)
        # db获取持仓信息
        # db存在，positions不存在则删除，snapshot数据新增一条0数据.
        db_positions = PositionDao().get_by_name(account_name)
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
                    f"exchange {account_name} position inset zero result: {result}"
                )
                result = PositionDao().insert_snapshot(item)
                logger.info(
                    f"exchange {account_name} position snapshot inset zero result: {result}"
                )

    @staticmethod
    async def _upsert_orders(orders: list[Order], account_name: str, fill_commission=True):
        if fill_commission:
            order_ids = [str(x.market_order_id) for x in orders]
            commissions = LedgerDao.get_by_order_ids(order_ids, LedgerType.COMMISSION_FEE.value, account_name)
            order_commission_map = {}
            for each in commissions:
                commission_fee = order_commission_map.get(each.order_id,0)
                commission_fee += each.amount
                order_commission_map[each.order_id] = commission_fee
            for order in orders:
                order.commission = max(order_commission_map.get(order.market_order_id, 0.0), float(order.commission))
        for bcs in batches(orders, 500):
            result = OrderDao().insert(bcs)
            logger.debug(f"exchange {account_name} order batch insert result: {result}")
        logger.info(f"exchange {account_name} order insert {len(orders)} rows")

    @staticmethod
    async def _upsert_ledgers(ledgers: list[Ledger], account_name: str):
        for bcs in batches(ledgers, 500):
            result = LedgerDao().insert(bcs)
            logger.debug(f"exchange {account_name} ledger batch insert result: {result}")
        logger.info(f"exchange {account_name} ledger insert {len(ledgers)} rows")

    @staticmethod
    async def _upsert_funding_fees(funding_fees: list[FundingFee], account_name: str):
        """同步资金费率数据"""
        FundingFee.batch_insert(funding_fees)
        logger.info(f"Successfully synced {len(funding_fees)} funding fees for {account_name}")

if(__name__ == "__main__"):
    _order_ids = ['32612336121', '666800400', '666803969', '666806874', '666809192', '666817034', '666817739', '666818430',
     '666819854', '8389765919979799539', '8389765919979837220', '8389765919987794813', '8389765919994778871',
     '8389765919995698616', '8389765919996330832', '8389765919996759286', '8389765920005772598', '8389765920027271465',
     '8389765920027731256', '8389765920028305753', '8389765920029021369', '8389765920029420484', '8389765920030203605',
     '8389765920047810541', '8389765920051324101', '8389765920379740663', '8389765920414330926', '8389765920415402700',
     '8389765920431493486', '8389765920431825067', '8389765920433478464', '8389765920436392281', '8389765920490444710',
     '8389765920496068698', '8389765920498171615']
    _result = LedgerDao.get_by_order_ids(_order_ids, LedgerType.COMMISSION_FEE.value, 'kenny')
    print(_result)