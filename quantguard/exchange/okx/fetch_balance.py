import csv
import json
import argparse
from typing import Dict, Any
import ccxt
from quantguard.common.enums import MarketType


def create_okx_client(access_key: str, secret_key: str, passphrase: str) -> ccxt.okx:
    config = {
        "apiKey": access_key,
        "secret": secret_key,
        "password": passphrase,
        "enableRateLimit": True,
        "options": {
            "defaultType": MarketType.UFUTURES.value,
        }
    }
    return ccxt.okx(config)

"""
total = available + frozen + unrealized_pnl
total: 总余额, 包含未实现盈亏, 不包含借贷金额
available: 可用余额, U全仓联合保证金下 USDT 可以为负，表示借贷金额
frozen:  冻结余额, U全仓联合保证金下 frozen 只在下单时进行动态占用, 一般为0
borrowed: 借款金额
unrealized_pnl: 未实现盈亏
price: 价格

示例: 
  "iobc01": {
    "USDT": {
      "asset": "USDT",
      "total": -492898.0258348535,
      "available": -640237.0114412981,
      "frozen": 0.0400056,
      "borrowed": 492898.0258348535,
      "unrealized_pnl": 147338.9856064445,
      "price": 0.99982
    },
    "TOTAL": {
      "asset": "TOTAL",
      "total": 1000299.1947863258,
      "available": 852986.7301972904,
      "frozen": 0.039998398992,
      "borrowed": 492809.30419020326,
      "unrealized_pnl": 147338.9856064445,
      "price": 0
    }, 
    ...
  }

账户总资产:   1000299 (TOTAL.total)   
            = sum(COIN.total), sum 所有现货资产得到账户当前总资产 capital = $1M

可用余额:     -640237 (USDT.available)
借贷:         492898 (USDT.borrowed)
仓位盈亏:      147338 (USDT.unrealized_pnl)


下单的最大余额的计算公式为 max_value = TOTAL.total * leverage, max_value 是 USDT.available 的上限
例如 leverage = 3, 开 3 倍杠杆，TOTAL.total * leverage = $3M
联合保证金下 USDT.available ~ [$1M, -$2M] 2端分别表示未开仓($1M)和杠杆拉满的状态(-$2M, 借贷2M资金)
U本位联合保证金开启自动借贷，自动借贷的是USDT, 计入 USDT.borrowed, USDT.available = 0 - USDT.borrowed
"""
def fetch_balance(exchange: ccxt.okx, asset_str: str) -> Dict[str, Any]:
    ccxt_balance = exchange.fetch_balance()
    data = ccxt_balance["info"]["data"][0]
    balances = {}
    assets = asset_str.split(",") if asset_str else []

    total = {
        "asset": "TOTAL",
        "total": 0,
        "available": 0,
        "frozen": 0,
        "borrowed": 0,
        "unrealized_pnl": 0,
        "price": 0,
    }
    for asset in data["details"]:
        asset_symbol = asset["ccy"].upper()
        balances[asset_symbol] = {
            "asset": asset_symbol,
            "total": float(asset["eq"] if asset["eq"] else 0),
            "available": float(asset["cashBal"] if asset["cashBal"] else 0),
            "frozen": float(asset["frozenBal"] if asset["frozenBal"] else 0),
            "borrowed": float(asset["liab"] if asset["liab"] else 0),
            "unrealized_pnl": float(asset["upl"] if asset["upl"] else 0),
            "price": float(asset["eqUsd"]) / float(asset["eq"]),
        }
        total["total"] += balances[asset_symbol]["total"] * balances[asset_symbol]["price"]
        total["available"] += balances[asset_symbol]["available"] * balances[asset_symbol]["price"]
        total["frozen"] += balances[asset_symbol]["frozen"] * balances[asset_symbol]["price"]
        total["borrowed"] += balances[asset_symbol]["borrowed"] * balances[asset_symbol]["price"]
        total["unrealized_pnl"] += balances[asset_symbol]["unrealized_pnl"]
    
    balances["TOTAL"] = total
    if assets:
        balances = {key: value for key, value in balances.items() if key in assets}
    return balances


def main():
    parser = argparse.ArgumentParser(description='Fetch OKX account balances')
    parser.add_argument('--csv', type=str, required=True, help='Path to account CSV file')
    parser.add_argument('--asset', type=str, required=False, help='', default="")
    parser.add_argument('--name', type=str, required=False, help='', default="")
    args = parser.parse_args()

    result = {}
    names = args.name.split(",")
    
    with open(args.csv, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['exchange'].lower() != 'okx':
                continue

            if row['name'] not in names and names:
                continue 
                
            exchange = create_okx_client(
                access_key=row['access_key'],
                secret_key=row['secret_key'],
                passphrase=row['passphrase']
            )
            
            balances = fetch_balance(exchange, args.asset)
            result[row['name']] = balances
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
