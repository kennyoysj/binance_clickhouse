# 各个表对接websocket系统数据文档
## balance表

| Field         | Type            | Description                                                                                                                                                                   |
|---------------|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `asset_id`    | String          | Asset symbol (unique identifier)                                                                                                                                              |
| `account_id`  | UInt64          | Associated account ID                                                                                                                                                         |
| `asset`       | FixedString(10) | Asset code (e.g. BTC/USDT)                                                                                                                                                    |
| `market_type` | Enum8           | Wallet type:<br>`1`: SPOT (Spot)<br>`2`: U_SWAP (USDⓈ-M Futures)<br>`3`: C_SWAP (COIN-M Futures)<br>`4`: MARGIN_CROSS (Cross Margin)<br>`5`: MARGIN_ISOLATE (Isolated Margin) |
| `free`        | Decimal(36,18)  | Available balance                                                                                                                                                             |
| `locked`      | Decimal(36,18)  | Locked balance                                                                                                                                                                |
| `borrowed`    | Decimal(36,18)  | Borrowed amount                                                                                                                                                               |
| `update_time` | DateTime64(3)   | Last update timestamp (default: now())                                                                                                                                        |

## 各个账户类型websocket获取balance情况如下
- 现货(经典专业|经典)
<details>
<summary>点击查看现货账户示例</summary>
<pre>
[
    {
        'asset':'BTC',
        'free':'0.00000990',
        'locked':'0.00000000'
    },
    {
        'asset':'USDT',
        'free':'0.00474308',
        'locked':'9.49968000'
    }
]

</pre>
</details>

- U本位合约(经典专业|经典)
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
[
    {
      "asset": "USDT",
      "walletBalance": "3.98033044",
      "unrealizedProfit": "0.02792910",
      "marginBalance": "4.00825954",
      "maintMargin": "0.18876899",
      "initialMargin": "3.14615009",
      "positionInitialMargin": "3.14615009",
      "openOrderInitialMargin": "0.00000000",
      "crossWalletBalance": "3.98033044",
      "crossUnPnl": "0.02792910",
      "availableBalance": "0.85518035",
      "maxWithdrawAmount": "0.85518035",
      "updateTime": 1750674352885
    }
]
</pre>
</details>

- 杠杆账户(经典专业|经典)
<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
[
    {
        'asset':'USDT',
        'free':'3',
        'locked':'0',
        'borrowed':'1',
        'interest':'0.00000667',
        'netAsset':'1.99999333'
    }
]
</pre>
</details>

- 统一账户 杠杆
<details>
<summary>点击查看统一杠杆示例</summary>
<pre>
[
{
            'asset': 'USDT',
            'totalWalletBalance': '194.01844476',
            'crossMarginAsset': '76.74471273',
            'crossMarginBorrowed': '0.0',
            'crossMarginFree': '76.74471273',
            'crossMarginInterest': '0.0',
            'crossMarginLocked': '0.0',
            'umWalletBalance': '117.27373203',
            'umUnrealizedPNL': '0.0',
            'cmWalletBalance': '0.0',
            'cmUnrealizedPNL': '0.0',
            'updateTime': '1749213875896',
            'negativeBalance': '0.0'

        }
]
</pre>
</details>

- 统一账户 合约
<details>
<summary>点击查看统一合约示例</summary>
<pre>
[
    {
        'asset':'USDT',
        'crossWalletBalance':'117.91296994',
        'crossUnPnl':'-0.35600000',
        'maintMargin':'0.41475280',
        'initialMargin':'20.73764000',
        'positionInitialMargin':'20.73764000',
        'openOrderInitialMargin':'0.00000000',
        'updateTime':'1749199056340'
    }
]
</pre>
</details>


## Balance 表字段与 HTTP API 数据完整映射表

| 数据库字段         | 现货字段映射   | U本位合约字段映射          | 杠杆字段映射     | 统一杠杆字段映射              | 统一合约字段映射                                          | 数据处理说明                                                       |
|---------------|----------|--------------------|------------|-----------------------|---------------------------------------------------|--------------------------------------------------------------|
| `account_id`  | 外部系统传入   | 外部系统传入             | 外部系统传入     | 外部系统传入                | 外部系统传入                                            | 需提前从账户系统获取                                                   |
| `asset`       | `asset`  | `asset`            | `asset`    | `asset`               | `asset`                                           | 直接取对应字段                                                      |
| `market_type` | -        | -                  | -          | -                     | -                                                 | 根据账户类型自动填充                                                   |
| `free`        | `free`   | `availableBalance` | `free`     | `crossMarginFree`     | `crossWalletBalance - initialMargin + crossUnPnl` | 合约账户需实时计算可用余额                                                |
| `locked`      | `locked` | `initialMargin`    | `locked`   | `crossMarginLocked`   | `initialMargin`                                   | 合约账户的挂单和持仓保证金均视为锁定金额                                         |
| `borrowed`    | `NULL`   | `NULL`             | `borrowed` | `crossMarginBorrowed` | `NULL`                                            | 仅杠杆类账户有效                                                     |


## position表

| 字段                   | 类型               | 说明                                                                                                                                             |
|----------------------|------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| `account_id`         | `UInt64`         | 关联账户ID（数字类型节省空间）                                                                                                                               |
| `symbol`             | `String`         | 交易对（如BTC_USDT）                                                                                                                                 |
| `market_type`        | `Enum8`          | 钱包类型：<br>`'SPOT' = 1` (现货)<br>`'U_SWAP' = 2` (U本位合约)<br>`'C_SWAP' = 3` (币本位合约)<br>`'MARGIN_CROSS' = 4` (全仓杠杆)<br>`'MARGIN_ISOLATE' = 5` (逐仓杠杆) |
| `position_side`      | `Enum8`          | 持仓方向：<br>`'LONG' = 1` (多仓)<br>`'SHORT' = 2` (空仓)                                                                                               |
| `position_amount`    | `Decimal(36, 8)` | 持仓数量（正数表示方向）                                                                                                                                   |
| `entry_price`        | `Decimal(30, 8)` | 开仓均价（支持大额价格）                                                                                                                                   |
| `leverage`           | `UInt16`         | 实际杠杆倍数（1-100倍）                                                                                                                                 |
| `margin_type`        | `Enum8`          | 保证金模式：<br>`'CROSS' = 1` (全仓)<br>`'ISOLATE' = 2` (逐仓)                                                                                           |
| `initial_margin`     | `Decimal(30, 4)` | 占用初始保证金（4位小数精度）                                                                                                                                |
| `maintenance_margin` | `Decimal(30, 4)` | 维持保证金                                                                                                                                          |
| `created_time`       | `DateTime64(3)`  | 创建时间（毫秒精度）                                                                                                                                     |
| `update_time`        | `DateTime64(3)`  | 最后更新时间（默认now()）                                                                                                                                |

- 现货 

无

- U本位合约 | 专业版U本位合约
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
{
    'symbol': 'ETHUSDT',
    'positionSide': 'LONG',
    'positionAmt': '0.009',
    'entryPrice': '2500.0',
    'breakEvenPrice': '2500.5',
    'markPrice': '2490.62455814',
    'unRealizedProfit': '-0.08437897',
    'liquidationPrice': '1701.05932396',
    'isolatedMargin': '0',
    'notional': '22.41562102',
    'marginAsset': 'USDT',
    'isolatedWallet': '0',
    'initialMargin': '1.49437480',
    'maintMargin': '0.08966248',
    'positionInitialMargin': '1.49437480',
    'openOrderInitialMargin': '0',
    'adl': '2',
    'bidNotional': '0',
    'askNotional': '0',
    'updateTime': '1749436034661'
}
</pre>
</details>

- 杠杆账户

无

- 统一账户 杠杆

无

- 统一账户 合约
<details>
<summary>点击查看统一合约示例</summary>
<pre>
[
  {
    'symbol': 'ETHUSDT',
    Expecting property name
    'initialMargin': '1.49502670',
    'maintMargin': '0.08970159',
    'unrealizedProfit': '0.03897952',
    'positionInitialMargin': '1.49502670',
    'openOrderInitialMargin': '0',
    'leverage': '15',
    'entryPrice': '2487.38',
    'maxNotional': '65000000',
    'bidNotional': '0',
    'askNotional': '0',
    'positionSide': 'LONG',
    'positionAmt': '0.009',
    'updateTime': '1749439931602',
    'notional': '22.42539952',
    'breakEvenPrice': '2487.877476'
  }
]
</pre>
</details>


## Position 表字段与 HTTPAPI 数据对应表

| 表字段                  | U本位合约字段                  | 统一合约字段                    | 现货/杠杆字段 | 处理说明                                      |
|----------------------|--------------------------|---------------------------|---------|-------------------------------------------|
| `account_id`         | -                        | -                         | -       | 需从外部系统传入                                  |
| `symbol`             | `symbol`                 | `symbol`                  | -       | 直接映射                                      |
| `market_type`        | `2` (U_SWAP)             | `2` (U_SWAP)或`3` (C_SWAP) | -       | 根据账户类型自动填充                                |
| `position_side`      | `positionSide`           | `positionSide`            | -       | 需转换为枚举值：LONG→1, SHORT→2                   |
| `position_amount`    | `positionAmt`            | `positionAmt`             | -       | 需转为Decimal(36,8)，正数表示方向                   |
| `entry_price`        | `entryPrice`             | `entryPrice`              | -       | 转为Decimal(30,8)                           |
| `leverage`           | `notional/initialMargin` | `leverage`                | -       | 统一合约直接获取，U本位需自行计算(notional/initialMargin) |
| `margin_type`        | `isolatedMargin`         | `isolatedMargin`          | -       | isolatedMargin>0 ? 2(ISOLATE) : 1(CROSS)  |
| `initial_margin`     | `initialMargin`          | `initialMargin`           | -       | 转为Decimal(30,4)                           |
| `maintenance_margin` | `maintMargin`            | `maintMargin`             | -       | 转为Decimal(30,4)                           |
| `created_time`       | -                        | -                         | -       | 首次出现持仓时记录系统时间                             |
| `update_time`        | `updateTime`             | `updateTime`              | -       | 转为DateTime64(3)，注意时间戳除1000                |

## Orders 表结构

| 字段                | 类型                          | 说明                                                                                                                                                                                                                     |
|-------------------|-----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `order_id`        | `String`                    | 订单唯一标识（建议包含交易所前缀避免第三方ID重复）                                                                                                                                                                                             |
| `market_type`     | `Enum8`                     | 钱包类型：<br>`'SPOT' = 1` (现货)<br>`'U_SWAP' = 2` (U本位合约)<br>`'C_SWAP' = 3` (币本位合约)<br>`'MARGIN_CROSS' = 4` (全仓杠杆)<br>`'MARGIN_ISOLATE' = 5` (逐仓杠杆)                                                                         |
| `client_order_id` | `String`                    | 客户端生成的订单标识（用户自定义）                                                                                                                                                                                                      |
| `account_id`      | `UInt64`                    | 关联的账户ID（数字形式存储）                                                                                                                                                                                                        |
| `symbol`          | `String`                    | 交易对符号（如BTC_USDT）                                                                                                                                                                                                       |
| `order_type`      | `Enum8`                     | 订单类型：<br>`'LIMIT' = 1` (限价单)<br>`'MARKET' = 2` (市价单)                                                                                                                                                                   |
| `side`            | `Enum8`                     | 交易方向：<br>`'BUY' = 1` (买入)<br>`'SELL' = 2` (卖出)                                                                                                                                                                         |
| `position_side`   | `Nullable(Enum8)`           | 持仓方向：<br>`'LONG' = 1` (多仓)<br>`'SHORT' = 2` (空仓)（仅杠杆/合约订单需要）                                                                                                                                                           |
| `price`           | `Nullable(Decimal(18, 8))`  | 委托价格（限价单必填，市价单为空）                                                                                                                                                                                                      |
| `quantity`        | `Decimal(36, 8)`            | 委托数量（精确到小数点后8位）                                                                                                                                                                                                        |
| `executed_qty`    | `Decimal(36, 8)`            | 已成交数量（默认0）                                                                                                                                                                                                             |
| `avg_price`       | `Nullable(Decimal(24, 12))` | 平均成交价（更高精度计算用）                                                                                                                                                                                                         |
| `order_status`    | `Enum16`                    | 订单状态：<br>`'PENDING' = 1` (预提交)<br>`'NEW' = 2` (新建)<br>`'PARTIALLY_FILLED' = 3` (部分成交)<br>`'FILLED' = 4` (完全成交)<br>`'CANCELED' = 5` (已取消)<br>`'REJECTED' = 6` (已拒绝)<br>`'EXPIRED' = 7` (已过期)<br>`'TRIGGERED' = 8` (已触发) |
| `reduce_only`     | `UInt8`                     | 减仓标志：<br>`0` (非减仓单)<br>`1` (只减仓单)                                                                                                                                                                                      |
| `ts`              | `DateTime`                  | 原始数据时间戳（从交易所API获取）                                                                                                                                                                                                     |
| `update_time`     | `DateTime`                  | 最后更新时间（自动维护）                                                                                                                                                                                                           |
| `create_time`     | `DateTime`                  | 订单创建时间（自动维护）                                                                                                                                                                                                           |

- 现货 | 专业版现货

<details>
<summary>点击查看现货示例</summary>
<pre>
[{
    'symbol': 'DEXEUSDT',
    'orderId': '639808616',
    'orderListId': '-1',
    'clientOrderId': 'web_66417e079ea34ff98d07a84bb39b6b92',
    'price': '9.40800000',
    'origQty': '0.55000000',
    'executedQty': '0.55000000',
    'cummulativeQuoteQty': '5.17165000',
    'status': 'FILLED',
    'timeInForce': 'GTC',
    'type': 'LIMIT',
    'side': 'BUY',
    'stopPrice': '0.00000000',
    'icebergQty': '0.00000000',
    'time': '1749527427808',
    'updateTime': '1749527427808',
    'isWorking': True,
    'workingTime': '1749527427808',
    'origQuoteOrderQty': '0.00000000',
    'selfTradePreventionMode': 'EXPIRE_MAKER'
}]
</pre>
</details>

- U本位合约 | 专业版U本位合约
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
[{
    'orderId': '8389765903266962716',
    'symbol': 'ETHUSDT',
    'status': 'FILLED',
    'clientOrderId': 'web_dGDONVGdW9glZr59Yv6R',
    'price': '2794.77',
    'avgPrice': '2794.77000',
    'origQty': '0.008',
    'executedQty': '0.008',
    'cumQuote': '22.35816',
    'timeInForce': 'GTC',
    'type': 'LIMIT',
    'reduceOnly': False,
    'closePosition': False,
    'side': 'BUY',
    'positionSide': 'LONG',
    'stopPrice': '0',
    'workingType': 'CONTRACT_PRICE',
    'priceMatch': 'QUEUE',
    'selfTradePreventionMode': 'EXPIRE_MAKER',
    'goodTillDate': '0',
    'priceProtect': False,
    'origType': 'LIMIT',
    'time': '1749621356236',
    'updateTime': '1749621359736'
}]
</pre>
</details>

- 杠杆账户 | 专业版杠杆

<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
[{
    'symbol': 'ETHUSDT',
    'orderId': '31078719169',
    'clientOrderId': 'web_40f8bd594de54c88be86b3c4a1f5c1d0',
    'price': '2486.17',
    'origQty': '0.0052',
    'executedQty': '0.0052',
    'cummulativeQuoteQty': '12.928084',
    'status': 'FILLED',
    'timeInForce': 'GTC',
    'type': 'LIMIT',
    'side': 'BUY',
    'stopPrice': '0',
    'icebergQty': '0',
    'time': '1749438900327',
    'updateTime': '1749438940212',
    'isWorking': True,
    'isIsolated': False,
    'selfTradePreventionMode': 'EXPIRE_MAKER'
}]
</pre>
</details>

- 统一账户 杠杆

<details>
<summary>点击查看统一杠杆示例</summary>
<pre>
[{
    'symbol': 'ETHUSDT',
    'orderId': '31078719169',
    'clientOrderId': 'web_40f8bd594de54c88be86b3c4a1f5c1d0',
    'price': '2486.17000000',
    'origQty': '0.00520000',
    'executedQty': '0.00520000',
    'cummulativeQuoteQty': '12.92808400',
    'status': 'FILLED',
    'timeInForce': 'GTC',
    'type': 'LIMIT',
    'side': 'BUY',
    'stopPrice': '0.00000000',
    'icebergQty': '0.00000000',
    'time': '1749438900327',
    'updateTime': '1749438940212',
    'isWorking': True,
    'accountId': '349710903',
    'selfTradePreventionMode': 'EXPIRE_MAKER',
    'preventedMatchId': None,
    'preventedQuantity': None
}]
</pre>
</details>

- 统一账户 合约
<details>
<summary>点击查看统一合约示例</summary>
<pre>
[{
    'orderId': '8389765901684865975',
    'symbol': 'ETHUSDT',
    'status': 'EXPIRED',
    'clientOrderId': 'android_b5oCYjmXGJugcem6Io9G',
    'price': '2477.00',
    'avgPrice': '0.00000',
    'origQty': '0.008',
    'executedQty': '0.000',
    'cumQuote': '0.00000',
    'timeInForce': 'GTE_GTC',
    'type': 'TAKE_PROFIT',
    'reduceOnly': True,
    'side': 'BUY',
    'origType': 'TAKE_PROFIT',
    'time': '1749304780100',
    'updateTime': '1749308896056',
    'positionSide': 'SHORT',
    'priceMatch': 'NONE',
    'selfTradePreventionMode': 'NONE',
    'goodTillDate': '0'
}]
</pre>
</details>

## Orders 表字段与WebSocket数据对应表

| 表字段               | 现货(专业)字段                          | U本位合约(专业)字段     | 杠杆(专业)字段                          | 统一杠杆字段                            | 统一合约字段          | 数据处理说明                                |
|-------------------|-----------------------------------|-----------------|-----------------------------------|-----------------------------------|-----------------|---------------------------------------|
| `order_id`        | `orderId`                         | `orderId`       | `orderId`                         | `orderId`                         | `orderId`       | 建议格式：`exchange_前缀+orderId`            |
| `market_type`     | -                                 | -               | -                                 | -                                 | -               | 根据账户类型自动填充                            |
| `client_order_id` | `clientOrderId`                   | `clientOrderId` | `clientOrderId`                   | `clientOrderId`                   | `clientOrderId` | 直接映射                                  |
| `account_id`      | -                                 | -               | -                                 | -                                 | -               | 统一杠杆有专用字段，其他需外部传入                     |
| `symbol`          | `symbol`                          | `symbol`        | `symbol`                          | `symbol`                          | `symbol`        | 直接映射                                  |
| `order_type`      | `type`                            | `type`          | `type`                            | `type`                            | `type`          | 需转换为枚举值：LIMIT→1, MARKET→2             |
| `side`            | `side`                            | `side`          | `side`                            | `side`                            | `side`          | 需转换为枚举值：BUY→1, SELL→2                 |
| `position_side`   | `NULL`                            | `positionSide`  | `NULL`                            | `NULL`                            | `positionSide`  | 仅合约有效(LONG→1, SHORT→2)                |
| `price`           | `price`                           | `price`         | `price`                           | `price`                           | `price`         | 限价单必填，市价单为NULL                        |
| `quantity`        | `origQty`                         | `origQty`       | `origQty`                         | `origQty`                         | `origQty`       | 转为Decimal(36,8)                       |
| `executed_qty`    | `executedQty`                     | `executedQty`   | `executedQty`                     | `executedQty`                     | `executedQty`   | 转为Decimal(36,8)，默认0                   |
| `avg_price`       | `cummulativeQuoteQty/executedQty` | `avgPrice`      | `cummulativeQuoteQty/executedQty` | `cummulativeQuoteQty/executedQty` | `avgPrice`      | 现货需计算，合约直接取现成值                        |
| `order_status`    | `status`                          | `status`        | `status`                          | `status`                          | `status`        | 状态转换：<br>NEW→2, FILLED→4, CANCELED→5等 |
| `reduce_only`     | `0`                               | `reduceOnly`    | `0`                               | `0`                               | `reduceOnly`    | 仅合约有效，需转为UInt8                        |
| `ts`              | `time`                            | `time`          | `time`                            | `time`                            | `time`          | 原始事件时间                                |
| `update_time`     | `updateTime`                      | `updateTime`    | `updateTime`                      | `updateTime`                      | `updateTime`    | 最后状态变更时间                              |
| `create_time`     | `time`                            | `time`          | `time`                            | `time`                            | `time`          | 订单创建时间                                |

### 关键处理逻辑

#### 1. 现货avg_price计算
```python
if executedQty > 0:
    avg_price = Decimal(cummulativeQuoteQty) / Decimal(executedQty)
else:
    avg_price = None
```

## Trade_Details 表结构

| 字段             | 类型               | 说明                               |
|----------------|------------------|----------------------------------|
| `trade_id`     | `String`         | 成交ID（主键）                         |
| `order_id`     | `String`         | 关联订单ID                           |
| `symbol`       | `String`         | 交易币对（如BTC_USDT）                  |
| `price`        | `Decimal(18, 8)` | 成交价格（精确到小数点后8位）                  |
| `quantity`     | `Decimal(36, 8)` | 成交数量（精确到小数点后8位）                  |
| `commission`   | `Decimal(18, 8)` | 手续费金额                            |
| `is_maker`     | `UInt8`          | 挂单方标记：<br>`0`=taker<br>`1`=maker |
| `is_buyer`     | `UInt8`          | 买方标记：<br>`0`=卖方<br>`1`=买方        |
| `trade_time`   | `DateTime64(3)`  | 成交时间（毫秒精度）                       |
| `created_time` | `DateTime`       | 记录创建时间（默认now()）                  |

- 现货 | 专业版现货

<details>
<summary>点击查看现货示例</summary>
<pre>
{
    'symbol': 'DEXEUSDT',
    'id': '50613023',
    'orderId': '639808616',
    'orderListId': '-1',
    'price': '9.40300000',
    'qty': '0.55000000',
    'quoteQty': '5.17165000',
    'commission': '0.00055000',
    'commissionAsset': 'DEXE',
    'time': '1749527427808',
    'isBuyer': True,
    'isMaker': False,
    'isBestMatch': True
}
</pre>
</details>

- U本位合约 | 专业版U本位合约
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
{
    'symbol': 'ETHUSDT',
    'id': '5766677980',
    'orderId': '8389765900241196813',
    'side': 'BUY',
    'price': '2662.65',
    'qty': '0.011',
    'realizedPnl': '-0.16973000',
    'quoteQty': '29.28915',
    'commission': '0.01464457',
    'commissionAsset': 'USDT',
    'time': '1749051520827',
    'positionSide': 'SHORT',
    'maker': False,
    'buyer': True
}
</pre>
</details>

- 杠杆账户 | 专业版杠杆账户

<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
{
    'symbol': 'ETHUSDT',
    'id': '2508100065',
    'orderId': '31078719169',
    'price': '2486.17',
    'qty': '0.0052',
    'quoteQty': '12.928084',
    'commission': '0.0000052',
    'commissionAsset': 'ETH',
    'time': '1749438940212',
    'isBuyer': True,
    'isMaker': True,
    'isBestMatch': True,
    'isIsolated': False
}
</pre>
</details>

- 统一账户 杠杆

<details>
<summary>点击查看统一杠杆示例</summary>
<pre>
{
    'symbol': 'ETHUSDT',
    'id': '2508100065',
    'orderId': '31078719169',
    'price': '2486.17000000',
    'qty': '0.00520000',
    'quoteQty': '12.92808400',
    'commission': '0.00000520',
    'commissionAsset': 'ETH',
    'time': '1749438940212',
    'isBuyer': True,
    'isMaker': True,
    'isBestMatch': True
}
</pre>
</details>

- 统一账户 合约
<details>
<summary>点击查看统一合约示例</summary>
<pre>
[{
    'symbol': 'ETHUSDT',
    'id': '5775951469',
    'orderId': '8389765901046221809',
    'side': 'SELL',
    'price': '2450.70',
    'qty': '0.009',
    'realizedPnl': '0.08532000',
    'quoteQty': '22.05630',
    'commission': '0.01102815',
    'commissionAsset': 'USDT',
    'time': '1749182592813',
    'positionSide': 'LONG',
    'maker': False,
    'buyer': False
}]
</pre>
</details>

## Trade_Details 表字段与WebSocket数据对应表

| 表字段          | 现货(专业)字段     | U本位合约(专业)字段  | 杠杆(专业)字段     | 统一杠杆字段       | 统一合约字段       | 数据处理说明                   |
|--------------|--------------|--------------|--------------|--------------|--------------|--------------------------|
| `trade_id`   | `id`         | `id`         | `id`         | `id`         | `id`         | 建议格式：`exchange_前缀+id`    |
| `order_id`   | `orderId`    | `orderId`    | `orderId`    | `orderId`    | `orderId`    | 直接映射                     |
| `symbol`     | `symbol`     | `symbol`     | `symbol`     | `symbol`     | `symbol`     | 直接映射                     |
| `price`      | `price`      | `price`      | `price`      | `price`      | `price`      | 转为Decimal(18,8)          |
| `quantity`   | `qty`        | `qty`        | `qty`        | `qty`        | `qty`        | 转为Decimal(36,8)          |
| `commission` | `commission` | `commission` | `commission` | `commission` | `commission` | 转为Decimal(18,8)          |
| `is_maker`   | `isMaker`    | `maker`      | `isMaker`    | `isMaker`    | `maker`      | 需转为UInt8：true→1, false→0 |
| `is_buyer`   | `isBuyer`    | `buyer`      | `isBuyer`    | `isBuyer`    | `buyer`      | 需转为UInt8：true→1, false→0 |
| `trade_time` | `time`       | `time`       | `time`       | `time`       | `time`       | 需除1000转DateTime64(3)     |
