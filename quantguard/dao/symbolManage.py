from dataclasses import dataclass, asdict

from quantguard.dao.clickhouse import ClickHouseConnector

db = ClickHouseConnector()


@dataclass
class SymbolManage:
    name: str  # 用户名全局唯一
    base_asset: str  # 基础资产
    quote_asset: str  # 计价资产

    def to_dict(self):
        return asdict(self)

    @classmethod
    def __tablename__(self):
        return "symbol_manage"


class SymbolManageDao:

    @staticmethod
    def get_symbols_by_name(name) -> list[SymbolManage]:
        query = f"select name, base_asset, quote_asset from {SymbolManage.__tablename__()} where name= %s"
        result = db.origin_execute(query, name)
        return [SymbolManage(*x) for x in result]
