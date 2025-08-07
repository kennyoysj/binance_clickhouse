from quantguard.exchange.binance.parser import *
from quantguard.exchange.message import FailBack


class RegisteredTypes:

    @staticmethod
    def get_class(key):
        data = {
            "binance:Order": Order,
            "binance:Ledger": Ledger,
            "binance:FailBack": FailBack
        }
        return data.get(key)
