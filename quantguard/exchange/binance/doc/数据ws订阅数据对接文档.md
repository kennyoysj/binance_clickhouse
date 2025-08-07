# 各个表对接websocket系统数据文档
## ~~balance表 (HTTP可以一次性获取)~~
| 字段名                                            | 数据类型/聚合函数                                             | 允许空值 | 默认值  | 注释                               |
|------------------------------------------------|-------------------------------------------------------|------|------|----------------------------------|
| name                                           | `String`                                              | ❌    | -    | 用户账户名                            |
| exchange                                       | `String`                                              | ❌    | -    | 交易所                              |
| asset                                          | `String`                                              | ❌    | -    | 资产名称                             |
| total                                          | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 总余额                              |
| available                                      | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 可用余额                             |
| frozen                                         | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 冻结余额                             |
| borrowed                                       | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 借贷金额                             |
| unrealized_pnl                                 | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 未实现盈亏                            |
| price                                          | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 资产价格                             |
| ts                                             | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 开仓时间（Unix毫秒时间戳）                  |
| info                                           | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 原始信息                             |
| created_at                                     | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 创建时间                             |
| <span style="color:green">`market_type`</span> | `String`                                              | ❌    | -    | 钱包类型:UFUTURES,SPOT,MARGIN,OPTION |

## 各个账户类型websocket获取balance情况如下
- 现货 | 专业版现货
<details>
<summary>点击查看现货账户示例</summary>
<pre>
{
  "e": "outboundAccountPosition", // 事件类型
  "E": 1564034571105,             // 事件时间
  "u": 1564034571073,             // 账户末次更新时间戳
  "B": [                          // 余额
    {
      "a": "ETH",                 // 资产名称
      "f": "10000.000000",        // 可用余额
      "l": "0.000000"             // 冻结余额
    }
  ]
}
</pre>
</details>

- U本位合约 | 专业版U本位合约
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
{
  "e": "ACCOUNT_UPDATE",				// 事件类型
  "E": 1564745798939,            		// 事件时间
  "T": 1564745798938,           		// 撮合时间
  "a":                          		// 账户更新事件
    {
      "m":"ORDER",						// 事件推出原因
      "B":[                     		// 余额信息
        {
          "a":"USDT",           		// 资产名称
          "wb":"122624.12345678",    	// 钱包余额
          "cw":"100.12345678",			// 除去逐仓仓位保证金的钱包余额
          "bc":"50.12345678"			// 除去盈亏与交易手续费以外的钱包余额改变量
        }
      ],
      "P":[
       {
          "s":"BTCUSDT",    // 交易对
          "pa":"0",         // 仓位
          "ep":"0.00000",   // 入仓价格
          "bep":"0",        // 盈亏平衡价
          "cr":"200",       // (费前)累计实现损益
          "up":"0",         // 持仓未实现盈亏
          "mt":"isolated",				// 保证金模式
          "iw":"0.00000000",			// 若为逐仓，仓位保证金
          "ps":"BOTH"					// 持仓方向
       }
      ]
    }
}
</pre>
</details>

- 杠杆账户 | 专业版杠杆
<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
{
  "e": "outboundAccountPosition", // 事件类型
  "E": 1564034571105,             // 事件时间
  "u": 1564034571073,             // 账户末次更新时间戳
  "B": [                          // 余额
    {
      "a": "ETH",                 // 资产名称
      "f": "10000.000000",        // 可用余额
      "l": "0.000000"             // 冻结余额
    }
  ]
}
</pre>
</details>

- 统一账户 杠杆
<details>
<summary>点击查看统一杠杆示例</summary>
<pre>
```
{
  "e": "outboundAccountPosition", // 事件类型
  "E": 1564034571105,             // 事件时间
  "u": 1564034571073,             // 账户末次更新时间戳
  "U": 1027053479517,             // 时间更新ID
  "B": [                          // 余额
    {
      "a": "ETH",                 // 资产名称
      "f": "10000.000000",        // 可用余额
      "l": "0.000000"             // 冻结余额
    }
  ]
}
```
</pre>
</details>

- 统一账户 合约
<details>
<summary>点击查看统一合约示例</summary>
<pre>
{
  "e": "ACCOUNT_UPDATE",                // Event Type
  "fs": "UM",                           // Event business unit. 'UM' for USDS-M futures and 'CM' for COIN-M futures
  "E": 1564745798939,                   // Event Time
  "T": 1564745798938 ,                  // Transaction
  "i":"",                           // Account Alias, ignore for UM
  "a":                                  // Update Data
    {
      "m":"ORDER",                      // Event reason type
      "B":[                             // Balances
        {
          "a":"USDT",                   // Asset
          "wb":"122624.12345678",       // Wallet Balance
          "cw":"100.12345678",          // Cross Wallet Balance
          "bc":"50.12345678"            // Balance Change except PnL and Commission
        }
      ],
      "P":[
        {
          "s":"BTCUSDT",            // Symbol
          "pa":"0",                 // Position Amount
          "ep":"0.00000",            // Entry Price
          "cr":"200",               // (Pre-fee) Accumulated Realized
          "up":"0",                     // Unrealized PnL
          "ps":"BOTH",                   // Position Side
          "bep":"0.00000"            // breakeven price}，
        }
      ]
    }
}
</pre>
</details>

## 完整字段映射表

| 表字段              | 现货/杠杆(专业) | U本位合约(专业)  | 统一账户杠杆   | 统一账户合约     | 说明    |
|------------------|-----------|------------|----------|------------|-------|
| `name`           | -         | -          | -        | -          | 需外部获取 |
| `exchange`       | -         | -          | -        | -          | 需外部获取 |
| `asset`          | `a`       | `a`        | `a`      | `a`        | 资产代码  |
| `total`          | `f + l`   | `wb`       | `f + l`  | `wb`       | 总余额   |
| `available`      | `f`       | `cw`       | `f`      | `cw`       | 可用余额  |
| `frozen`         | `l`       | `wb - cw`  | `l`      | `wb - cw`  | 冻结余额  |
| `borrowed`       | -         | -          | -        | -          | 需外部获取 |
| `unrealized_pnl` | -         | `up`       | -        | `up`       | 未实现盈亏 |
| `price`          | -         | -          | -        | -          | 需行情接口 |
| `ts`             | `E`       | `E`        | `E`      | `E`        | 时间戳   |
| `info`           | 原始消息      | 原始消息       | 原始消息     | 原始消息       | 原始信息  |
| `created_at`     | -         | -          | -        | -          | 系统生成  |
| `market_type`    | `SPOT`    | `UFUTURES` | `MARGIN` | `UFUTURES` | 钱包类型  |

## ~~position表(HTTP一次性获取)~~

| 字段名                                          | 数据类型/聚合函数                                             | 允许空值 | 默认值  | 注释                                                    |
|----------------------------------------------|-------------------------------------------------------|------|------|-------------------------------------------------------|
| name                                         | `String`                                              | ❌    | -    | 用户账户名                                                 |
| exchange                                     | `String`                                              | ❌    | -    | 交易所                                                   |
| <span style="color:green">market_type</span> | `String`                                              | ❌    | -    | 市场类型:UFUTURES,SPOT,MARGIN,OPTION                      |
| base_asset                                   | `String`                                              | ❌    | -    | 基础资产                                                  |
| quote_asset                                  | `String`                                              | ❌    | -    | 计价资产                                                  |
| ts                                           | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 开仓时间（Unix毫秒时间戳）                                       |
| `position_side`                              | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 持仓方向：<br>`'LONG'` (多仓)<br>`'SHORT'` (空仓) `'NET'`(净持仓) |
| <span style="color:green">dimension</span>   | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 交易量维度: `Lot` (张)，`Quantity` (币)                       |
| quantity                                     | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 仓位数量（带方向的正负值）                                         |
| average_price                                | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 开仓均价（按成交价加权计算）                                        |
| unrealized_pnl                               | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 未实现盈亏（根据标记价格计算）                                       |
| liquidation_price                            | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 爆仓价格（根据保证金率和杠杆计算）                                     |
| contract_size                                | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 合约面值（1合约=XX标的资产）                                      |
| info                                         | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 交易所原始响应数据（JSON格式）                                     |
| created_at                                   | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 仓位创建时间（Unix毫秒时间戳）                                     |


- 现货 

无

- U本位合约
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
{
  "e": "ACCOUNT_UPDATE",				// 事件类型
  "E": 1564745798939,            		// 事件时间
  "T": 1564745798938,           		// 撮合时间
  "a":                          		// 账户更新事件
    {
      "m":"ORDER",						// 事件推出原因
      "B":[                     		// 余额信息
        {
          "a":"USDT",           		// 资产名称
          "wb":"122624.12345678",    	// 钱包余额
          "cw":"100.12345678",			// 除去逐仓仓位保证金的钱包余额
          "bc":"50.12345678"			// 除去盈亏与交易手续费以外的钱包余额改变量
        }
      ],
      "P":[
       {
          "s":"BTCUSDT",    // 交易对
          "pa":"0",         // 仓位
          "ep":"0.00000",   // 入仓价格
          "bep":"0",        // 盈亏平衡价
          "cr":"200",       // (费前)累计实现损益
          "up":"0",         // 持仓未实现盈亏
          "mt":"isolated",				// 保证金模式
          "iw":"0.00000000",			// 若为逐仓，仓位保证金
          "ps":"BOTH"					// 持仓方向
       }
      ]
    }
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
{
  "e": "ACCOUNT_UPDATE",                // Event Type
  "fs": "UM",                           // Event business unit. 'UM' for USDS-M futures and 'CM' for COIN-M futures
  "E": 1564745798939,                   // Event Time
  "T": 1564745798938 ,                  // Transaction
  "i":"",                           // Account Alias, ignore for UM
  "a":                                  // Update Data
    {
      "m":"ORDER",                      // Event reason type
      "B":[                             // Balances
        {
          "a":"USDT",                   // Asset
          "wb":"122624.12345678",       // Wallet Balance
          "cw":"100.12345678",          // Cross Wallet Balance
          "bc":"50.12345678"            // Balance Change except PnL and Commission
        }
      ],
      "P":[
        {
          "s":"BTCUSDT",            // Symbol
          "pa":"0",                 // Position Amount
          "ep":"0.00000",            // Entry Price
          "cr":"200",               // (Pre-fee) Accumulated Realized
          "up":"0",                     // Unrealized PnL
          "ps":"BOTH",                   // Position Side
          "bep":"0.00000"            // breakeven price}，
        }
      ]
    }
}
</pre>
</details>


## ~~Position 表字段与 WebSocket 数据完整对应表~~

| 新表字段              | U本位合约字段    | 统一账户合约字段 | 处理逻辑说明                   |
|-------------------|------------|----------|--------------------------|
| **基础信息字段**        |            |          |                          |
| name              | -          | -        | 需从外部系统获取                 |
| exchange          | -          | -        | 固定交易所名称                  |
| market_type       | `UFUTURES` | fs       | UM→UFUTURES, CM→CFUTURES |
| base_asset        | s分割        | s分割      | 从交易对提取基础币种               |
| quote_asset       | s分割        | s分割      | 从交易对提取计价币种               |
| ts                | E          | E        | 使用事件时间戳                  |
| position_side     | ps         | ps       | BOTH时根据pa正负转换            |
| dimension         | -          | -        | 默认Quantity               |
| quantity          | pa         | pa       | 带方向的数量值                  |
| average_price     | ep         | ep       | 开仓均价                     |
| unrealized_pnl    | up         | up       | 未实现盈亏                    |
| liquidation_price | -          | -        | 需实时计算                    |
| contract_size     | -          | -        | 需查合约规范(不处理)              |
| info              | 原始消息       | 原始消息     | 存储完整JSON                 |
| created_at        | -          | -        | 首次建仓时间                   |

### ~~关键数据获取方式~~
1. **标记价格**：通过 WebSocket 流实时推送
2. **维持保证金率**：调用 杠杆分层标准 接口获取(定时更新)
3. **杠杆倍数**：通过 持仓风险查询接口 查询 or websocket推送

<details>
<summary>杠杆分层标准查询接口</summary>
<pre>
[
    {
        "symbol": "ETHUSDT",
	    "notionalCoef": 1.50,   //用户bracket相对默认bracket的倍数，仅在和交易对默认不一样时显示
        "brackets": [
            {
                "bracket": 1,   // 层级
                "initialLeverage": 75,  // 该层允许的最高初始杠杆倍数
                "notionalCap": 10000,  // 该层对应的名义价值上限
                "notionalFloor": 0,  // 该层对应的名义价值下限 
                "maintMarginRatio": 0.0065, // 该层对应的维持保证金率
                "cum":0 // 速算数
            },
        ]
    }
]
</pre>
</details>


<details>
<summary>持仓风险查询接口(与ACCOUNT_UPDATE配合使用)</summary>
<pre>
{
  "id": "605a6d20-6588-4cb9-afa0-b0ab087507ba",
  "status": 200,
  "result": [
    {
        "symbol": "ADAUSDT",
        "positionSide": "LONG",               
        "positionAmt": "30",
        "entryPrice": "0.385",
        "breakEvenPrice": "0.385077",
        "markPrice": "0.41047590",
        "unRealizedProfit": "0.76427700",    
        "liquidationPrice": "0",
        "isolatedMargin": "0",
        "notional": "12.31427700",
        "marginAsset": "USDT",
        "isolatedWallet": "0",
        "initialMargin": "0.61571385",        
        "maintMargin": "0.08004280",          
        "positionInitialMargin": "0.61571385",
        "openOrderInitialMargin": "0",       
        "adl": 2,
        "bidNotional": "0",                  
        "askNotional": "0",                
        "updateTime": 1720736417660
    }
  ],
  "rateLimits": [
    {
      "rateLimitType": "REQUEST_WEIGHT",
      "interval": "MINUTE",
      "intervalNum": 1,
      "limit": 2400,
      "count": 20
    }
  ]
}
</pre>
</details>

<details>
<summary>杠杆倍数等账户配置 更新推送</summary>
<pre>
{
    "e":"ACCOUNT_CONFIG_UPDATE",       // 事件类型
    "E":1611646737479,		           // 事件时间
    "T":1611646737476,		           // 撮合时间
    "ac":{
        "s":"BTCUSDT",					   // 交易对
        "l":25						       // 杠杆倍数
    }
}
</pre>
</details>


## Orders 表结构

| 字段名                   | 数据类型/聚合函数                                             | 允许空值 | 默认值  | 注释                                                        |
|-----------------------|-------------------------------------------------------|------|------|-----------------------------------------------------------|
| exchange              | String                                                | ❌    | -    | 交易所名称                                                     |
| name                  | String                                                | ❌    | -    | 用户账户名                                                     |
| market_type           | String                                                | ❌    | -    | 市场类型:UFUTURES,SPOT,MARGIN,OPTION                          |
| market_order_id       | String                                                | ❌    | -    | 交易所订单ID                                                   |
| base_asset            | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 基础资产                                                      |
| quote_asset           | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 计价资产                                                      |
| custom_order_id       | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 自定义订单ID                                                   |
| origin_price          | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 下单价格                                                      |
| origin_quantity       | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 下单数量                                                      |
| total_average_price   | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 总成交均价                                                     |
| total_filled_quantity | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 总成交数量                                                     |
| order_side            | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 买卖方向：`buy`   `sell`                                       |
| operation             | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 操作类型：`open`=开仓 `close`=平仓                                 |
| order_time_in_force   | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 订单有效期                                                     |
| reduce_only           | `SimpleAggregateFunction(anyLast, Nullable(UInt8))`   | ✅    | NULL | 是否只减仓  1 是 0 不是                                           |
| order_type            | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 订单类型：`market`, `limit`                                    |
| order_state           | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 订单状态: `open`, `closed`, `canceled`, `expired`, `rejected` |
| dimension             | `SimpleAggregateFunction(anyLast, Nullable (String))` | ✅    | NULL | 仓位方向：`Lot` (张)，`Quantity` (币)                             |
| commission            | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 手续费                                                       |
| contract_size         | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 合约大小                                                      |
| info                  | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 原始信息                                                      |
| ts                    | `SimpleAggregateFunction(anyLast, UInt64)`            | ✅    | -    | 时间戳                                                       |
| created_at            | `SimpleAggregateFunction(anyLast, UInt64)`            | ✅    | -    | 创建时间                                                      |
| c_time                | `SimpleAggregateFunction(any, Nullable(UInt64))`      | ✅    | NULL | 交易所的创建时间                                                  |
| u_time                | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 交易所的更新时间                                                  |

- [现货](https://developers.binance.com/docs/zh-CN/binance-spot-api-docs/user-data-stream#%E8%AE%A2%E5%8D%95%E6%9B%B4%E6%96%B0)

<details>
<summary>点击查看现货示例</summary>
<pre>
{
  "e": "executionReport",        // 事件类型
  "E": 1499405658658,            // 事件时间
  "s": "ETHBTC",                 // 交易对
  "c": "mUvoqJxFIILMdfAW5iGSOW", // clientOrderId
  "S": "BUY",                    // 订单方向
  "o": "LIMIT",                  // 订单类型
  "f": "GTC",                    // 有效方式
  "q": "1.00000000",             // 订单原始数量
  "p": "0.10264410",             // 订单原始价格
  "P": "0.00000000",             // 止盈止损单触发价格
  "F": "0.00000000",             // 冰山订单数量
  "g": -1,                       // OCO订单 OrderListId
  "C": "",                       // 原始订单自定义ID（原始订单，指撤单操作的对象。撤单本身被视为另一个订单）
  "x": "NEW",                    // 本次事件的具体执行类型
  "X": "NEW",                    // 订单的当前状态
  "r": "NONE",                   // 订单被拒绝的原因；请参阅订单被拒绝的原因（下文）了解更多信息
  "i": 4293153,                  // orderId
  "l": "0.00000000",             // 订单末次成交量
  "z": "0.00000000",             // 订单累计已成交量
  "L": "0.00000000",             // 订单末次成交价格
  "n": "0",                      // 手续费数量
  "N": null,                     // 手续费资产类别
  "T": 1499405658657,            // 成交时间
  "I": 8641984,                  // Execution ID
  "w": true,                     // 订单是否在订单簿上？
  "m": false,                    // 该成交是作为挂单成交吗？
  "M": false,                    // 请忽略
  "O": 1499405658657,            // 订单创建时间
  "Z": "0.00000000",             // 订单累计已成交金额
  "Y": "0.00000000",             // 订单末次成交金额
  "Q": "0.00000000",             // Quote Order Quantity
  "t": 123456,                   // 成交Id 专业版特有返回值
  "D": 1668680518494,            // 追踪时间; 这仅在追踪止损订单已被激活时可见
  "W": 1499405658657,            // Working Time; 订单被添加到 order book 的时间
  "V": "NONE"                    // SelfTradePreventionMode
}
</pre>
</details>

- [U本位合约 | 专业版U本位合约](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/user-data-streams/Event-Order-Update)
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
{
  "e":"ORDER_TRADE_UPDATE",			// 事件类型
  "E":1568879465651,				    // 事件时间
  "T":1568879465650,				    // 撮合时间
  "o":{
    "s":"BTCUSDT",					    // 交易对
    "c":"TEST",						      // 客户端自定订单ID
      // 特殊的自定义订单ID:
      // "autoclose-"开头的字符串: 系统强平订单
      // "adl_autoclose": ADL自动减仓订单
      // "settlement_autoclose-": 下架或交割的结算订单
    "S":"SELL",						      // 订单方向
    "o":"TRAILING_STOP_MARKET",	// 订单类型
    "f":"GTC",						      // 有效方式
    "q":"0.001",					      // 订单原始数量
    "p":"0",						        // 订单原始价格
    "ap":"0",						        // 订单平均价格
    "sp":"7103.04",			        // 条件订单触发价格，对追踪止损单无效
    "x":"NEW",						      // 本次事件的具体执行类型
    "X":"NEW",						      // 订单的当前状态
    "i":8886774,					      // 订单ID
    "l":"0",						        // 订单末次成交量
    "z":"0",						        // 订单累计已成交量
    "L":"0",						        // 订单末次成交价格
    "N": "USDT",                // 手续费资产类型
    "n": "0",                   // 手续费数量
    "T":1568879465650,				  // 成交时间
    "t":0,							        // 成交ID
    "b":"0",						        // 买单净值
    "a":"9.91",						      // 卖单净值
    "m": false,					        // 该成交是作为挂单成交吗？
    "R":false	,				          // 是否是只减仓单
    "wt": "CONTRACT_PRICE",	    // 触发价类型
    "ot": "TRAILING_STOP_MARKET",	// 原始订单类型
    "ps":"LONG"						      // 持仓方向
    "cp":false,						      // 是否为触发平仓单; 仅在条件订单情况下会推送此字段
    "AP":"7476.89",					    // 追踪止损激活价格, 仅在追踪止损单时会推送此字段
    "cr":"5.0",						      // 追踪止损回调比例, 仅在追踪止损单时会推送此字段
    "pP": false,                // 是否开启条件单触发保护
    "si": 0,                    // 忽略
    "ss": 0,                    // 忽略
    "rp":"0",					          // 该交易实现盈亏
    "V":"EXPIRE_TAKER",         // 自成交防止模式
    "pm":"OPPONENT",            // 价格匹配模式
    "gtd":0                     // TIF为GTD的订单自动取消时间
  }
}
</pre>
</details>

- [杠杆账户 | 专业版杠杆](https://developers.binance.com/docs/zh-CN/margin_trading/trade-data-stream/Event-Order-Update)

<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
{
  "e": "executionReport",        // 事件类型
  "E": 1499405658658,            // 事件时间
  "s": "ETHBTC",                 // 交易对
  "c": "mUvoqJxFIILMdfAW5iGSOW", // clientOrderId
  "S": "BUY",                    // 订单方向
  "o": "LIMIT",                  // 订单类型
  "f": "GTC",                    // 有效方式
  "q": "1.00000000",             // 订单原始数量
  "p": "0.10264410",             // 订单原始价格
  "P": "0.00000000",             // 止盈止损单触发价格
  "F": "0.00000000",             // 冰山订单数量
  "g": -1,                       // OCO订单 OrderListId
  "C": "",                       // 原始订单自定义ID(原始订单，指撤单操作的对象。撤单本身被视为另一个订单)
  "x": "NEW",                    // 本次事件的具体执行类型
  "X": "NEW",                    // 订单的当前状态
  "r": "NONE",                   // 订单被拒绝的原因
  "i": 4293153,                  // orderId
  "l": "0.00000000",             // 订单末次成交量
  "z": "0.00000000",             // 订单累计已成交量
  "L": "0.00000000",             // 订单末次成交价格
  "n": "0",                      // 手续费数量
  "N": null,                     // 手续费资产类别
  "T": 1499405658657,            // 成交时间
  "t": -1,                       // 成交ID
  "v": 3,                        // 被阻止撮合交易的ID; 这仅在订单因 STP 触发而过期时可见
  "I": 8641984,                  // 请忽略
  "w": true,                     // 订单是否在订单簿上？
  "m": false,                    // 该成交是作为挂单成交吗？
  "M": false,                    // 请忽略
  "O": 1499405658657,            // 订单创建时间
  "Z": "0.00000000",             // 订单累计已成交金额
  "Y": "0.00000000",             // 订单末次成交金额
  "Q": "0.00000000",             // Quote Order Quantity
  "W": 1499405658657,            // Working Time; 订单被添加到 order book 的时间
  "V": "NONE"                    // SelfTradePreventionMode
}
</pre>
</details>

- [统一账户 杠杆](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/user-data-streams/Event-Margin-Order-Update)

<details>
<summary>点击查看统一杠杆示例</summary>
<pre>
{
  "e": "executionReport",        // 事件类型
  "E": 1499405658658,            // 事件时间
  "s": "ETHBTC",                 // 交易对
  "c": "mUvoqJxFIILMdfAW5iGSOW", // clientOrderId
  "S": "BUY",                    // 订单方向
  "o": "LIMIT",                  // 订单类型
  "f": "GTC",                    // 有效方式
  "q": "1.00000000",             // 订单原始数量
  "p": "0.10264410",             // 订单原始价格
  "P": "0.00000000",             // 止盈止损单触发价格
  "F": "0.00000000",             // 冰山订单数量
  "g": -1,                       // OCO订单 OrderListId
  "C": "",                       // 原始订单自定义ID(原始订单，指撤单操作的对象。撤单本身被视为另一个订单)
  "x": "NEW",                    // 本次事件的具体执行类型
  "X": "NEW",                    // 订单的当前状态
  "r": "NONE",                   // 订单被拒绝的原因
  "i": 4293153,                  // orderId
  "l": "0.00000000",             // 订单末次成交量
  "z": "0.00000000",             // 订单累计已成交量
  "L": "0.00000000",             // 订单末次成交价格
  "n": "0",                      // 手续费数量
  "N": null,                     // 手续费资产类别
  "T": 1499405658657,            // 成交时间
  "t": -1,                       // 成交ID
  "v": 3,                        // 被阻止撮合交易的ID; 这仅在订单因 STP 触发而过期时可见
  "I": 8641984,                  // updateId
  "w": true,                     // 订单是否在订单簿上？
  "m": false,                    // 该成交是作为挂单成交吗？
  "M": false,                    // 请忽略
  "O": 1499405658657,            // 订单创建时间
  "Z": "0.00000000",             // 订单累计已成交金额
  "Y": "0.00000000",             // 订单末次成交金额
  "Q": "0.00000000",             // Quote Order Quantity
  "W": 1499405658657,            // Working Time; 订单被添加到 order book 的时间
  "V": "NONE"                    // SelfTradePreventionMode
}
</pre>
</details>

- [统一账户 U合约](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/user-data-streams/Event-Futures-Order-update)
<details>
<summary>点击查看统一合约示例</summary>
<pre>
{
  "e":"ORDER_TRADE_UPDATE",			// 事件类型
  "E":1568879465651,				// 事件时间
  "T":1568879465650,				// 撮合时间
  "fs": "UM",                   // 事件业务线：'UM'代表U本位合约，'CM'代表币本位合约
  "o":{								
    "s":"BTCUSDT",					// 交易对
    "c":"TEST",						// 客户端自定订单ID
      // 特殊的自定义订单ID:
      // "autoclose-"开头的字符串: 系统强平订单
      // "adl_autoclose": ADL自动减仓订单
      // "settlement_autoclose-": 下架或交割的结算订单
    "S":"SELL",						// 订单方向
    "o":"TRAILING_STOP_MARKET",	// 订单类型
    "f":"GTC",						// 有效方式
    "q":"0.001",					// 订单原始数量
    "p":"0",						// 订单原始价格
    "ap":"0",						// 订单平均价格
    "sp":"7103.04",				// 忽略
    "x":"NEW",						// 本次事件的具体执行类型
    "X":"NEW",						// 订单的当前状态
    "i":8886774,					// 订单ID
    "l":"0",						// 订单末次成交量
    "z":"0",						// 订单累计已成交量
    "L":"0",						// 订单末次成交价格
    "N": "USDT",           // 手续费资产类型
    "n": "0",              // 手续费数量
    "T":1568879465650,		 // 成交时间
    "t":0,							   // 成交ID
    "b":"0",						   // 买单净值
    "a":"9.91",						 // 卖单净值
    "m": false,					   // 该成交是作为挂单成交吗？
    "R":false	,				     // 是否是只减仓单
    "ps":"LONG"						 // 持仓方向
    "rp":"0",					     // 该交易实现盈亏   
    "st":"C_TAKE_PROFIT",  // 策略单类型，仅在条件订单触发后会推送此字段
    "si":12893,					   // 该交易实现盈亏，仅在条件订单触发后会推送此字段 
    "V":"EXPIRE_TAKER",         // STP mode
    "gtd":0    
  }
}
</pre>
</details>


## Orders 表字段与 WebSocket 数据对应表

| 新表字段                    | 现货(专业) | U本位合约(专业)  | 杠杆(专业)   | 统一杠杆     | 统一合约      | 处理逻辑说明                                                        |
|-------------------------|--------|------------|----------|----------|-----------|---------------------------------------------------------------|
| `exchange`              | -      | -          | -        | -        | -         | 需外部设置                                                         |
| `name`                  | -      | -          | -        | -        | -         | 需外部设置                                                         |
| `market_type`           | `SPOT` | `UFUTURES` | `MARGIN` | `MARGIN` | `fs`      | `UM`→UFUTURES<br>`CM`→CFUTURES, 统一账户通过事件类型区分杠杆还是合约，需要在数据接收端处理 |
| `market_order_id`       | `i`    | `i`        | `i`      | `i`      | `i`       | 交易所订单ID                                                       |
| `base_asset`            | `s`分割  | `s`分割      | `s`分割    | `s`分割    | `s`分割     | 从交易对提取                                                        |
| `quote_asset`           | `s`分割  | `s`分割      | `s`分割    | `s`分割    | `s`分割     | 从交易对提取                                                        |
| `custom_order_id`       | `c`    | `c`        | `c`      | `c`      | `c`       | 客户端订单ID                                                       |
| `origin_price`          | `p`    | `p`        | `p`      | `p`      | `p`       | 委托价格                                                          |
| `origin_quantity`       | `q`    | `q`        | `q`      | `q`      | `q`       | 委托数量                                                          |
| `total_average_price`   | `Z/z`  | `ap`       | `Z/z`    | `Z/z`    | `ap`      | 现货：累计成交额/数量<br>合约：直接取平均价                                      |
| `total_filled_quantity` | `z`    | `z`        | `z`      | `z`      | `z`       | 已成交量                                                          |
| `order_side`            | `S`    | `S`        | `S`      | `S`      | `S`       | BUY/SELL                                                      |
| `operation`             | -      | `ps`+`S`   | -        | -        | `ps`+`S`  | 根据持仓方向和买卖方向计算                                                 |
| `order_time_in_force`   | `f`    | `f`        | `f`      | `f`      | `f`       | 订单有效期类型                                                       |
| `reduce_only`           | -      | `R`        | -        | -        | `R`       | 仅合约有效                                                         |
| `order_type`            | `o`    | `o`        | `o`      | `o`      | `o`       | LIMIT/MARKET等                                                 |
| `order_state`           | `X`    | `X`        | `X`      | `X`      | `X`       | 状态转换映射                                                        |
| `dimension`             | -      | -          | -        | -        | -         | 默认`Quantity`                                                  |
| `commission`            | `n`    | `n`        | `n`      | `n`      | `n`       | 手续费金额                                                         |
| `contract_size`         | -      | -          | -        | -        | -         | 需查合约规范                                                        |
| `info`                  | 原始消息   | 原始消息       | 原始消息     | 原始消息     | 原始消息      | 完整JSON                                                        |
| `ts`                    | `E`    | `E`        | `E`      | `E`      | `E`       | 事件时间戳                                                         |
| `c_time`                | `O`    | 第一次出现的`T`  | `O`      | `O`      | 第一次出现的`T` | 订单创建时间                                                        |
| `u_time`                | `T`    | `T`        | `T`      | `T`      | `T`       | 成交发生时间(订单更新时间)                                                |

### 关键转换逻辑
1. **operation字段计算**：
   ```python
   # 合约账户示例
   if ps == 'LONG' and S == 'SELL':
       operation = 'close'
   elif ps == 'SHORT' and S == 'BUY':
       operation = 'close'
   else:
       operation = 'open'
### 关键说明

1. **特殊字段处理**：
   ```python
   # position_side 转换示例
   if data.get('ps'):  # 仅处理合约订单
       position_side = 'LONG' if data['ps'] == 'LONG' else 'SHORT'
   ```
   
   
## ledger 表结构

| 字段名         | 数据类型/聚合函数                                             | 允许空值 | 默认值  | 注释       |
|-------------|-------------------------------------------------------|------|------|----------|
| name        | String                                                | ❌    | -    | 用户账户名    |
| exchange    | String                                                | ❌    | -    | 交易所      |
| market_type | String                                                | ❌    | -    | 交易市场类型   |
| ledger_type | String                                                | ❌    | -    | 账目类型     |
| market_id   | String                                                | ❌    | -    | 交易所ID    |
| asset       | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 资产名称     |
| symbol      | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 交易对      |
| trade_id    | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 交易ID     |
| order_id    | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 订单ID     |
| amount      | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 金额       |
| info        | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 原始信息     |
| ts          | `SimpleAggregateFunction(anyLast, UInt64)`            | ❌    | -    | 时间戳      |
| created_at  | `SimpleAggregateFunction(anyLast, UInt64)`            | ❌    | -    | 创建时间     |
| c_time      | `SimpleAggregateFunction(any, Nullable(UInt64))`      | ✅    | NULL | 交易所的创建时间 |
| u_time      | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 交易所的更新时间 |


- [现货](https://developers.binance.com/docs/zh-CN/binance-spot-api-docs/user-data-stream#%E8%AE%A2%E5%8D%95%E6%9B%B4%E6%96%B0)

<details>
<summary>点击查看现货示例</summary>
<pre>
{
  "e": "executionReport",        // 事件类型
  "E": 1499405658658,            // 事件时间
  "s": "ETHBTC",                 // 交易对
  "c": "mUvoqJxFIILMdfAW5iGSOW", // clientOrderId
  "S": "BUY",                    // 订单方向
  "o": "LIMIT",                  // 订单类型
  "f": "GTC",                    // 有效方式
  "q": "1.00000000",             // 订单原始数量
  "p": "0.10264410",             // 订单原始价格
  "P": "0.00000000",             // 止盈止损单触发价格
  "F": "0.00000000",             // 冰山订单数量
  "g": -1,                       // OCO订单 OrderListId
  "C": "",                       // 原始订单自定义ID（原始订单，指撤单操作的对象。撤单本身被视为另一个订单）
  "x": "NEW",                    // 本次事件的具体执行类型
  "X": "NEW",                    // 订单的当前状态
  "r": "NONE",                   // 订单被拒绝的原因；请参阅订单被拒绝的原因（下文）了解更多信息
  "i": 4293153,                  // orderId
  "l": "0.00000000",             // 订单末次成交量
  "z": "0.00000000",             // 订单累计已成交量
  "L": "0.00000000",             // 订单末次成交价格
  "n": "0",                      // 手续费数量
  "N": null,                     // 手续费资产类别
  "T": 1499405658657,            // 成交时间
  "I": 8641984,                  // Execution ID
  "w": true,                     // 订单是否在订单簿上？
  "m": false,                    // 该成交是作为挂单成交吗？
  "M": false,                    // 请忽略
  "O": 1499405658657,            // 订单创建时间
  "Z": "0.00000000",             // 订单累计已成交金额
  "Y": "0.00000000",             // 订单末次成交金额
  "Q": "0.00000000",             // Quote Order Quantity
  "t": 123456,                   // 成交Id 专业版特有返回值
  "D": 1668680518494,            // 追踪时间; 这仅在追踪止损订单已被激活时可见
  "W": 1499405658657,            // Working Time; 订单被添加到 order book 的时间
  "V": "NONE"                    // SelfTradePreventionMode
}
</pre>
</details>

- [U本位合约 | 专业版U本位合约](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/user-data-streams/Event-Order-Update)
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
{
  "e":"ORDER_TRADE_UPDATE",			// 事件类型
  "E":1568879465651,				    // 事件时间
  "T":1568879465650,				    // 撮合时间
  "o":{
    "s":"BTCUSDT",					    // 交易对
    "c":"TEST",						      // 客户端自定订单ID
      // 特殊的自定义订单ID:
      // "autoclose-"开头的字符串: 系统强平订单
      // "adl_autoclose": ADL自动减仓订单
      // "settlement_autoclose-": 下架或交割的结算订单
    "S":"SELL",						      // 订单方向
    "o":"TRAILING_STOP_MARKET",	// 订单类型
    "f":"GTC",						      // 有效方式
    "q":"0.001",					      // 订单原始数量
    "p":"0",						        // 订单原始价格
    "ap":"0",						        // 订单平均价格
    "sp":"7103.04",			        // 条件订单触发价格，对追踪止损单无效
    "x":"NEW",						      // 本次事件的具体执行类型
    "X":"NEW",						      // 订单的当前状态
    "i":8886774,					      // 订单ID
    "l":"0",						        // 订单末次成交量
    "z":"0",						        // 订单累计已成交量
    "L":"0",						        // 订单末次成交价格
    "N": "USDT",                // 手续费资产类型
    "n": "0",                   // 手续费数量
    "T":1568879465650,				  // 成交时间
    "t":0,							        // 成交ID
    "b":"0",						        // 买单净值
    "a":"9.91",						      // 卖单净值
    "m": false,					        // 该成交是作为挂单成交吗？
    "R":false	,				          // 是否是只减仓单
    "wt": "CONTRACT_PRICE",	    // 触发价类型
    "ot": "TRAILING_STOP_MARKET",	// 原始订单类型
    "ps":"LONG"						      // 持仓方向
    "cp":false,						      // 是否为触发平仓单; 仅在条件订单情况下会推送此字段
    "AP":"7476.89",					    // 追踪止损激活价格, 仅在追踪止损单时会推送此字段
    "cr":"5.0",						      // 追踪止损回调比例, 仅在追踪止损单时会推送此字段
    "pP": false,                // 是否开启条件单触发保护
    "si": 0,                    // 忽略
    "ss": 0,                    // 忽略
    "rp":"0",					          // 该交易实现盈亏
    "V":"EXPIRE_TAKER",         // 自成交防止模式
    "pm":"OPPONENT",            // 价格匹配模式
    "gtd":0                     // TIF为GTD的订单自动取消时间
  }
}
</pre>
</details>

- [杠杆账户 | 专业版杠杆](https://developers.binance.com/docs/zh-CN/margin_trading/trade-data-stream/Event-Order-Update)

<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
{
  "e": "executionReport",        // 事件类型
  "E": 1499405658658,            // 事件时间
  "s": "ETHBTC",                 // 交易对
  "c": "mUvoqJxFIILMdfAW5iGSOW", // clientOrderId
  "S": "BUY",                    // 订单方向
  "o": "LIMIT",                  // 订单类型
  "f": "GTC",                    // 有效方式
  "q": "1.00000000",             // 订单原始数量
  "p": "0.10264410",             // 订单原始价格
  "P": "0.00000000",             // 止盈止损单触发价格
  "F": "0.00000000",             // 冰山订单数量
  "g": -1,                       // OCO订单 OrderListId
  "C": "",                       // 原始订单自定义ID(原始订单，指撤单操作的对象。撤单本身被视为另一个订单)
  "x": "NEW",                    // 本次事件的具体执行类型
  "X": "NEW",                    // 订单的当前状态
  "r": "NONE",                   // 订单被拒绝的原因
  "i": 4293153,                  // orderId
  "l": "0.00000000",             // 订单末次成交量
  "z": "0.00000000",             // 订单累计已成交量
  "L": "0.00000000",             // 订单末次成交价格
  "n": "0",                      // 手续费数量
  "N": null,                     // 手续费资产类别
  "T": 1499405658657,            // 成交时间
  "t": -1,                       // 成交ID
  "v": 3,                        // 被阻止撮合交易的ID; 这仅在订单因 STP 触发而过期时可见
  "I": 8641984,                  // 请忽略
  "w": true,                     // 订单是否在订单簿上？
  "m": false,                    // 该成交是作为挂单成交吗？
  "M": false,                    // 请忽略
  "O": 1499405658657,            // 订单创建时间
  "Z": "0.00000000",             // 订单累计已成交金额
  "Y": "0.00000000",             // 订单末次成交金额
  "Q": "0.00000000",             // Quote Order Quantity
  "W": 1499405658657,            // Working Time; 订单被添加到 order book 的时间
  "V": "NONE"                    // SelfTradePreventionMode
}
</pre>
</details>

- [统一账户 杠杆](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/user-data-streams/Event-Margin-Order-Update)

<details>
<summary>点击查看统一杠杆示例</summary>
<pre>
{
  "e": "executionReport",        // 事件类型
  "E": 1499405658658,            // 事件时间
  "s": "ETHBTC",                 // 交易对
  "c": "mUvoqJxFIILMdfAW5iGSOW", // clientOrderId
  "S": "BUY",                    // 订单方向
  "o": "LIMIT",                  // 订单类型
  "f": "GTC",                    // 有效方式
  "q": "1.00000000",             // 订单原始数量
  "p": "0.10264410",             // 订单原始价格
  "P": "0.00000000",             // 止盈止损单触发价格
  "F": "0.00000000",             // 冰山订单数量
  "g": -1,                       // OCO订单 OrderListId
  "C": "",                       // 原始订单自定义ID(原始订单，指撤单操作的对象。撤单本身被视为另一个订单)
  "x": "NEW",                    // 本次事件的具体执行类型
  "X": "NEW",                    // 订单的当前状态
  "r": "NONE",                   // 订单被拒绝的原因
  "i": 4293153,                  // orderId
  "l": "0.00000000",             // 订单末次成交量
  "z": "0.00000000",             // 订单累计已成交量
  "L": "0.00000000",             // 订单末次成交价格
  "n": "0",                      // 手续费数量
  "N": null,                     // 手续费资产类别
  "T": 1499405658657,            // 成交时间
  "t": -1,                       // 成交ID
  "v": 3,                        // 被阻止撮合交易的ID; 这仅在订单因 STP 触发而过期时可见
  "I": 8641984,                  // updateId
  "w": true,                     // 订单是否在订单簿上？
  "m": false,                    // 该成交是作为挂单成交吗？
  "M": false,                    // 请忽略
  "O": 1499405658657,            // 订单创建时间
  "Z": "0.00000000",             // 订单累计已成交金额
  "Y": "0.00000000",             // 订单末次成交金额
  "Q": "0.00000000",             // Quote Order Quantity
  "W": 1499405658657,            // Working Time; 订单被添加到 order book 的时间
  "V": "NONE"                    // SelfTradePreventionMode
}
</pre>
</details>

- [统一账户 U合约](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/user-data-streams/Event-Futures-Order-update)
<details>
<summary>点击查看统一合约示例</summary>
<pre>
{
  "e":"ORDER_TRADE_UPDATE",			// 事件类型
  "E":1568879465651,				// 事件时间
  "T":1568879465650,				// 撮合时间
  "fs": "UM",                   // 事件业务线：'UM'代表U本位合约，'CM'代表币本位合约
  "o":{								
    "s":"BTCUSDT",					// 交易对
    "c":"TEST",						// 客户端自定订单ID
      // 特殊的自定义订单ID:
      // "autoclose-"开头的字符串: 系统强平订单
      // "adl_autoclose": ADL自动减仓订单
      // "settlement_autoclose-": 下架或交割的结算订单
    "S":"SELL",						// 订单方向
    "o":"TRAILING_STOP_MARKET",	// 订单类型
    "f":"GTC",						// 有效方式
    "q":"0.001",					// 订单原始数量
    "p":"0",						// 订单原始价格
    "ap":"0",						// 订单平均价格
    "sp":"7103.04",				// 忽略
    "x":"NEW",						// 本次事件的具体执行类型
    "X":"NEW",						// 订单的当前状态
    "i":8886774,					// 订单ID
    "l":"0",						// 订单末次成交量
    "z":"0",						// 订单累计已成交量
    "L":"0",						// 订单末次成交价格
    "N": "USDT",           // 手续费资产类型
    "n": "0",              // 手续费数量
    "T":1568879465650,		 // 成交时间
    "t":0,							   // 成交ID
    "b":"0",						   // 买单净值
    "a":"9.91",						 // 卖单净值
    "m": false,					   // 该成交是作为挂单成交吗？
    "R":false	,				     // 是否是只减仓单
    "ps":"LONG"						 // 持仓方向
    "rp":"0",					     // 该交易实现盈亏   
    "st":"C_TAKE_PROFIT",  // 策略单类型，仅在条件订单触发后会推送此字段
    "si":12893,					   // 该交易实现盈亏，仅在条件订单触发后会推送此字段 
    "V":"EXPIRE_TAKER",         // STP mode
    "gtd":0    
  }
}
</pre>
</details>


## ledger表字段与WebSocket数据映射表

| 新表字段          | 现货                | U本位合约(专业)         | 杠杆(专业)            | 统一杠杆              | 统一合约              | 处理逻辑说明                           |
|---------------|-------------------|-------------------|-------------------|-------------------|-------------------|----------------------------------|
| `name`        | -                 | -                 | -                 | -                 | -                 | 需外部设置                            |
| `exchange`    | -                 | -                 | -                 | -                 | -                 | 需外部设置                            |
| `market_type` | -                 | -                 | -                 | -                 | `fs`              | `UM`→UFUTURES<br>`CM`→COIN-M     |
| `ledger_type` | `x`               | `x`               | `x`               | `x`               | `x`               | 根据事件类型转换                         |
| `market_id`   | exchange+trade_id | exchange+trade_id | exchange+trade_id | exchange+trade_id | exchange+trade_id | 需外部设置                            |
| `asset`       | `s`               | `N`               | `s`               | `s`               | `N`               | 手续费资产：现货or杠杆 通过symbol和订单买卖方向获取获取 |
| `symbol`      | `s`               | `s`               | `s`               | `s`               | `s`               | 交易对符号                            |
| `trade_id`    | `t`               | `t`               | `t`               | `t`               | `t`               | 成交ID                             |
| `order_id`    | `i`               | `i`               | `i`               | `i`               | `i`               | 订单ID                             |
| `amount`      | `n`               | `n`               | `n`               | `n`               | `n`               | 金额(手续费/盈亏等)                      |
| `info`        | info              | info              | info              | info              | info              | 完整JSON                           |
| `ts`          | `E`               | `E`               | `E`               | `E`               | `E`               | 事件时间戳                            |
| `c_time`      | `T`               | `T`               | `T`               | `T`               | `T`               | 成交时间                             |
| `u_time`      | `T`               | `T`               | `T`               | `T`               | `T`               | 成交时间                             |

