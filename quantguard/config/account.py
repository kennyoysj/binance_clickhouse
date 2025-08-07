import csv
import logging
from quantguard.common.enums import ExchangeName, MarketType
from quantguard.config import settings
from dataclasses import dataclass

logger = logging.getLogger(__name__)


# Define an Account class to store account information
@dataclass
class Account:
    name: str  # 用户账户名(需要全局唯一)
    exchange: str  # 交易所名称，不区分大小写
    market: str  # 交易类型见 MarketType
    access_key: str  # api_key
    secret_key: str  # api_secret
    passphrase: str  # 密码
    def __init__(
            self,
            name: str,
            exchange: ExchangeName,
            market: MarketType,
            access_key: str,
            secret_key: str,
            passphrase: str = None,
    ):
        self.name = name
        self.exchange = exchange
        self.market = market
        self.access_key = access_key
        self.secret_key = secret_key
        self.passphrase = passphrase

    def __str__(self):
        return (
            f"Account(name={self.name}, exchange={self.exchange}, market={self.market})"
        )

SUPPORT_EXCHANGES = ["OKX", "BINANCE"]

def init_account() -> dict[str, Account]:
    with open(settings.SYNC_OMEGA.config_file, "r") as file:
        reader = csv.DictReader(file)
        config = {"accounts": []}
        for row in reader:
            # 暂时只支持 OKX
            if row["exchange"].upper() not in SUPPORT_EXCHANGES:
                logger.warning(f"Unsupported exchange {row['exchange']} account {row['name']}")
                continue

            config["accounts"].append({
                "name": row["name"],
                "exchange": row["exchange"].upper(),
                "markets": ["spot", "ufutures"],
                "access_key": row["access_key"],
                "secret_key": row["secret_key"],
                "passphrase": row.get("passphrase", "")
            })

    accounts = {}
    for account_data in config.get("accounts", []):
        for market in account_data["markets"]:
            account = Account(
                name=account_data["name"],
                exchange=ExchangeName(account_data["exchange"].lower()),
                market=market,
                access_key=account_data["access_key"],
                secret_key=account_data["secret_key"],
                passphrase=account_data.get("passphrase"),  # passphrase is optional
            )
            key = account_data["name"]
            accounts[key] = account

    return accounts
