# HttpAPI数据库对接文档V2,此文档完成与okex的原字段方案对齐
## balance表

| 字段名                                            | 数据类型/聚合函数                                             | 允许空值 | 默认值  | 注释                                                                                                           |
|------------------------------------------------|-------------------------------------------------------|------|------|--------------------------------------------------------------------------------------------------------------|
| name                                           | `String`                                              | ❌    | -    | 用户账户名                                                                                                        |
| exchange                                       | `String`                                              | ❌    | -    | 交易所                                                                                                          |
| asset                                          | `String`                                              | ❌    | -    | 资产名称                                                                                                         |
| total                                          | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 总余额                                                                                                          |
| available                                      | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 可用余额                                                                                                         |
| frozen                                         | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 冻结余额                                                                                                         |
| borrowed                                       | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 借贷金额                                                                                                         |
| unrealized_pnl                                 | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 未实现盈亏                                                                                                        |
| price                                          | `SimpleAggregateFunction(anyLast, Nullable(Float64))` | ✅    | NULL | 资产价格                                                                                                         |
| ts                                             | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 时间戳                                                                                                          |
| info                                           | `SimpleAggregateFunction(anyLast, Nullable(String))`  | ✅    | NULL | 原始信息                                                                                                         |
| created_at                                     | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 创建时间                                                                                                         |
| <span style="color:green">`market_type`</span> | `String`                                              | ❌    | -    | <span style="color:green">钱包类型：<br>`SPOT`=现货<br>`UFUTURES`=U本位合约<br>`CFUTURES`=币本位合约<br>`MARGIN`=全仓杠杆</span> |
| c_time                                         | `SimpleAggregateFunction(any, Nullable(UInt64))`      | ✅    | NULL | 交易所的创建时间                                                                                                     |
| u_time                                         | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 交易所的更新时间                                                                                                     |

## 各个账户类型HTTPAPI获取balance情况如下
- [现货](https://developers.binance.com/docs/zh-CN/binance-spot-api-docs/rest-api/account-endpoints#%E8%B4%A6%E6%88%B7%E4%BF%A1%E6%81%AF-user_data)
- 调用方法: `private_get_account`
<details>
<summary>点击查看现货账户示例</summary>
<pre>
{
  "makerCommission": 15,
  "takerCommission": 15,
  "buyerCommission": 0,
  "sellerCommission": 0,
  "commissionRates": {
    "maker": "0.00150000",
    "taker": "0.00150000",
    "buyer": "0.00000000",
    "seller": "0.00000000"
  },
  "canTrade": true,
  "canWithdraw": true,
  "canDeposit": true,
  "brokered": false,
  "requireSelfTradePrevention": false,
  "preventSor": false,
  "updateTime": 123456789,
  "accountType": "SPOT",
  "balances": [
    {
      "asset": "BTC",
      "free": "4723846.89208129",
      "locked": "0.00000000"
    },
    {
      "asset": "LTC",
      "free": "4763368.68006011",
      "locked": "0.00000000"
    }
  ],
  "permissions": [
    "SPOT"
  ],
  "uid": 354937868
}

</pre>
</details>

- [U本位合约(经典专业|经典)](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/account/rest-api/Account-Information-V3  )
- 调用方法：`fapiprivate_get_account`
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

- [杠杆账户(经典专业|经典)](https://developers.binance.com/docs/zh-CN/margin_trading/account/Query-Cross-Margin-Account-Details)
- 调用方法：`sapi_get_margin_account`
<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
{
      "created" : true, // true 表示已开户, false 表示未开户
      "borrowEnabled": true,
      "marginLevel": "11.64405625",
      "collateralMarginLevel" : "3.2",
      "totalAssetOfBtc": "6.82728457",
      "totalLiabilityOfBtc": "0.58633215",
      "totalNetAssetOfBtc": "6.24095242",
      "TotalCollateralValueInUSDT": "5.82728457",
      "totalOpenOrderLossInUSDT": "582.728457",
      "tradeEnabled": true,
      "transferInEnabled": true,
      "transferOutEnabled": true,
      "accountType": "MARGIN_1", // MARGIN_1 全仓Classic模式账户, MARGIN_2 全仓Pro模式账户
      "userAssets": [
          {
              "asset": "BTC",
              "borrowed": "0.00000000",
              "free": "0.00499500",
              "interest": "0.00000000",
              "locked": "0.00000000",
              "netAsset": "0.00499500"
          },
          {
              "asset": "BNB",
              "borrowed": "201.66666672",
              "free": "2346.50000000",
              "interest": "0.00000000",
              "locked": "0.00000000",
              "netAsset": "2144.83333328"
          },
          {
              "asset": "ETH",
              "borrowed": "0.00000000",
              "free": "0.00000000",
              "interest": "0.00000000",
              "locked": "0.00000000",
              "netAsset": "0.00000000"
          },
          {
              "asset": "USDT",
              "borrowed": "0.00000000",
              "free": "0.00000000",
              "interest": "0.00000000",
              "locked": "0.00000000",
              "netAsset": "0.00000000"
          }
      ]
}
</pre>
</details>

- [统一账户 杠杆](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/account)
- 调用方法：`papi_get_account`
<details>
<summary>点击查看统一杠杆示例</summary>
<pre>

[
    {
        "asset": "USDT",    // 资产
        "totalWalletBalance": "122607.35137903", // 钱包余额 =  全仓杠杆未锁定 + 全仓杠杆锁定 + u本位合约钱包余额 + 币本位合约钱包余额
        "crossMarginAsset": "92.27530794", // 全仓资产 = 全仓杠杆未锁定 + 全仓杠杆锁定
        "crossMarginBorrowed": "10.00000000", // 全仓杠杆借贷
        "crossMarginFree": "100.00000000", // 全仓杠杆未锁定
        "crossMarginInterest": "0.72469206", // 全仓杠杆利息
        "crossMarginLocked": "3.00000000", //全仓杠杆锁定 
        "umWalletBalance": "0.00000000",  // u本位合约钱包余额
        "umUnrealizedPNL": "23.72469206",     // u本位未实现盈亏
        "cmWalletBalance": "23.72469206",       // 币本位合约钱包余额
        "cmUnrealizedPNL": "",    // 币本位未实现盈亏
        "updateTime": 1617939110373,
        "negativeBalance": "0"
    }
]

**或 (发送asset)**
{
    "asset": "USDT",    
    "totalWalletBalance": "122607.35137903", 
    "crossMarginBorrowed": "10.00000000", 
    "crossMarginFree": "100.00000000", 
    "crossMarginInterest": "0.72469206", 
    "crossMarginLocked": "3.00000000",
    "umWalletBalance": "0.00000000",  
    "umUnrealizedPNL": "23.72469206",     
    "cmWalletBalance": "23.72469206",      
    "cmUnrealizedPNL": "",   
    "updateTime": 1617939110373,
    "negativeBalance": "0"
}
</pre>
</details>

- [统一账户 合约](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/account/Get-UM-Account-Detail)
- 调用方法：`papi_get_um_account`
<details>
<summary>点击查看统一合约示例</summary>
<pre>
{   
    "assets": [
        {
            "asset": "USDT",            // 资产
            "crossWalletBalance": "23.72469206",      // 全仓账户余额
            "crossUnPnl": "0.00000000",    // 全仓持仓未实现盈亏
            "maintMargin": "0.00000000",   // 维持保证金
            "initialMargin": "0.00000000", // 当前所需起始保证金
            "positionInitialMargin": "0.00000000",  //持仓所需起始保证金(基于最新标记价格)
            "openOrderInitialMargin": "0.00000000", //当前挂单所需起始保证金(基于最新标记价格)
            "updateTime": 1625474304765 // 更新时间
        }
    ],
    "positions": [  // 头寸，将返回所有市场symbol。
        //根据用户持仓模式展示持仓方向，即单向模式下只返回BOTH持仓情况，双向模式下只返回 LONG 和 SHORT 持仓情况
        {
            "symbol": "BTCUSDT",    // 交易对
            "initialMargin": "0",   // 当前所需起始保证金(基于最新标记价格)
            "maintMargin": "0",     // 维持保证金
            "unrealizedProfit": "0.00000000",  // 持仓未实现盈亏
            "positionInitialMargin": "0",      //持仓所需起始保证金(基于最新标记价格)
            "openOrderInitialMargin": "0",     // 当前挂单所需起始保证金(基于最新标记价格)
            "leverage": "100",      // 杠杆倍率
            "entryPrice": "0.00000",    // 持仓成本价
            "maxNotional": "250000",    // 当前杠杆下用户可用的最大名义价值
            "bidNotional": "0",  // 买单净值，忽略
            "askNotional": "0",  // 卖单净值，忽略
            "positionSide": "BOTH",     // 持仓方向
            "positionAmt": "0",         //  持仓数量
            "updateTime": 0           // 更新时间
        }
    ]
}
</pre>
</details>

## Balance 表字段与 API 数据完整映射表（v2）

| 数据库字段                                           | 现货字段映射          | U本位合约字段映射          | 杠杆字段映射                     | 统一杠杆字段映射                            | 统一合约字段映射                             | 数据处理说明                                    |
|-------------------------------------------------|-----------------|--------------------|----------------------------|-------------------------------------|--------------------------------------|-------------------------------------------|
| `asset_id`                                      | -               | -                  | -                          | -                                   | -                                    | 组合生成唯一标识                                  |
| `account_id`                                    | -               | -                  | -                          | -                                   | -                                    | 需提前从账户系统获取                                |
| `asset`                                         | `asset`         | `asset`            | `asset`                    | `asset`                             | `asset`                              | 直接取对应字段                                   |
| `market_type`                                   | -               | -                  | -                          | -                                   | -                                    | 根据账户类型自动填充                                |
| <span style="color:red">`total`</span>          | `free + locked` | `walletBalance`    | `free + locked + borrowed` | `totalWalletBalance`                | `crossWalletBalance`                 | 现货/杠杆需计算，合约直接取值                           |
| `available`                                     | `free`          | `availableBalance` | `free`                     | `crossMarginFree`                   | `crossWalletBalance - initialMargin` | 统一合约计算时注意：<br>`crossWalletBalance`已含未实现盈亏 |
| `frozen`                                        | `locked`        | `initialMargin`    | `locked`                   | `crossMarginLocked`                 | `initialMargin`                      | 合约账户直接使用`initialMargin`                   |
| `borrowed`                                      | `NULL`          | `NULL`             | `borrowed`                 | `crossMarginBorrowed`               | `NULL`                               | 仅杠杆类账户有效                                  |
| <span style="color:red">`unrealized_pnl`</span> | `NULL`          | `unrealizedProfit` | `NULL`                     | `umUnrealizedPNL`/`cmUnrealizedPNL` | `crossUnPnl`                         | 现货/经典杠杆无此字段                               |
| <span style="color:red">`price`</span>          | 需从行情接口获取        | 需从行情接口获取           | 需从行情接口获取                   | 需从行情接口获取                            | 需从行情接口获取                             | 需额外调用行情API获取最新价格                          |
| `ts`                                            | 系统接收时间          | `updateTime`       | 系统接收时间                     | `updateTime`                        | `updateTime`                         | 最新变更时间                                    |
| u_time                                          | updateTime      | updateTime         | updateTime                 | updateTime                          | updateTime                           |
| c_time                                          | -               | -                  | -                          | -                                   | -                                    |

## position表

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
| c_time                                       | `SimpleAggregateFunction(any, Nullable(UInt64))`      | ✅    | NULL | 交易所的创建时间                                              |
| u_time                                       | `SimpleAggregateFunction(anyLast, Nullable(UInt64))`  | ✅    | NULL | 交易所的更新时间                                              |

- 现货 

无

- [U本位合约 | 专业版U本位合约](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/trade/rest-api/Position-Information-V3)
- 调用方法：`fapiprivatev3_get_positionrisk`
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
[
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
  },
  {
        "symbol": "COMPUSDT",
        "positionSide": "SHORT",
        "positionAmt": "-1.000",
        "entryPrice": "70.92841",
        "breakEvenPrice": "70.900038636",
        "markPrice": "49.72023376",
        "unRealizedProfit": "21.20817624",
        "liquidationPrice": "2260.56757210",
        "isolatedMargin": "0",
        "notional": "-49.72023376",
        "marginAsset": "USDT",
        "isolatedWallet": "0",
        "initialMargin": "2.48601168",
        "maintMargin": "0.49720233",
        "positionInitialMargin": "2.48601168",
        "openOrderInitialMargin": "0",
        "adl": 2,
        "bidNotional": "0",
        "askNotional": "0",
        "updateTime": 1708943511656
  }
]
</pre>
</details>

- 杠杆账户

无

- 统一账户 杠杆

无

- [统一账户 合约](https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/Position-Information-V2)
- 调用方法：`papi_get_um_positionrisk`
<details>
<summary>点击查看统一合约示例</summary>
<pre>
[
    {
        "symbol": "BTCUSDT",
        "positionAmt": "0.001",
        "entryPrice": "22185.2",
        "breakEvenPrice": "0.0",  
        "markPrice": "21123.05052574",
        "unRealizedProfit": "-1.06214947",
        "liquidationPrice": "19731.45529116",
        "leverage": "4",
        "maxNotionalValue": "100000000",
        "marginType": "cross",
        "isolatedMargin": "0.00000000",
        "isAutoAddMargin": "false",
        "positionSide": "LONG",
        "notional": "21.12305052",
        "isolatedWallet": "0",
        "updateTime": 1655217461579
    },
    {
        "symbol": "BTCUSDT",
        "positionAmt": "0.000",
        "entryPrice": "0.0",
        "breakEvenPrice": "0.0",  
        "markPrice": "21123.05052574",
        "unRealizedProfit": "0.00000000",
        "liquidationPrice": "0",
        "leverage": "4",
        "maxNotionalValue": "100000000",
        "marginType": "cross",
        "isolatedMargin": "0.00000000",
        "isAutoAddMargin": "false",
        "positionSide": "SHORT",
        "notional": "0",
        "isolatedWallet": "0",
        "updateTime": 0
    }
]
</pre>
</details>


## Position 表字段与 HTTPAPI 数据对应表

| 表字段                 | U本位合约字段            | 统一合约字段             | 处理说明                |
|---------------------|--------------------|--------------------|---------------------|
| `name`              | -                  | -                  | 需外部传入               |
| `exchange`          | -                  | -                  | 需外部传入               |
| `symbol`            | `symbol`           | `symbol`           | 直接映射                |
| `market_type`       | -                  | -                  | 自动填充                |
| `dimension`         | `positionSide`     | `positionSide`     | LONG, SHORT         |
| `position_amount`   | `positionAmt`      | `positionAmt`      | 转为Decimal(36,8)     |
| `average_price`     | `entryPrice`       | `entryPrice`       | 转为Decimal(30,8)     |
| `unrealized_pnl`    | `unRealizedProfit` | `unrealizedProfit` |                     |
| `liquidation_price` | `liquidationPrice` | -                  | 仅U本位有效              |
| `ts`                | `updateTime`       | `updateTime`       | 时间戳/1000            |
| `created_at`        | 首次出现时间             | 首次出现时间             | 无明确字段则用`updateTime` |
| `info`              | 原始JSON             | 原始JSON             | 完整存储API响应           |
| u_time              | updateTime         | updateTime         | 交易所更新时间             |
| c_time              | -                  | -                  | -                   |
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


# order_state 状态码
1: 'PENDING', 2: 'NEW', 3: 'PARTIALLY_FILLED', 4: 'FILLED', 5: 'CANCELED', 6: 'REJECTED', 7: 'EXPIRED', 8: 'TRIGGERED'

- [现货 | 专业版现货](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/account-endpoints#all-orders-user_data)
- 调用方法：`private_get_allorders`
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

- [U本位合约 | 专业版U本位合约](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/trade/rest-api/All-Orders)
- 调用方法: `fapiprivate_get_allorders`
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

- [杠杆账户 | 专业版杠杆](https://developers.binance.com/docs/zh-CN/margin_trading/trade/Query-Margin-Account-All-Orders)
- 调用方法: `sapi_get_margin_allorders`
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

- [统一账户 杠杆](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/trade/Query-All-Margin-Account-Orders)
- 调用方法: `papi_get_margin_allorders`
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

- [统一账户 合约](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/trade/Query-All-UM-Orders)
- 调用方法: `papi_get_um_allorder`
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

## Orders 表字段与HTTPAPI数据对应表（新设计版）

| 新表字段                    | 现货(专业)字段                          | U本位合约(专业)字段     | 杠杆(专业)字段                          | 统一杠杆字段                            | 统一合约字段          | 数据处理说明                      |
|-------------------------|-----------------------------------|-----------------|-----------------------------------|-----------------------------------|-----------------|-----------------------------|
| `market_order_id`       | `orderId`                         | `orderId`       | `orderId`                         | `orderId`                         | `orderId`       | 直接使用交易所原始ID                 |
| `name`                  | -                                 | -               | -                                 | -                                 | -               | 需外部传入                       |
| `exchange`              | -                                 | -               | -                                 | -                                 | -               | 需外部传入（如"binance"）           |
| `market_type`           | -                                 | -               | -                                 | -                                 | -               | 根据账户类型自动填充                  |
| `base_asset`            | 从symbol拆分                         | 从symbol拆分       | 从symbol拆分                         | 从symbol拆分                         | 从symbol拆分       | 如BTCUSDT→BTC                |
| `quote_asset`           | 从symbol拆分                         | 从symbol拆分       | 从symbol拆分                         | 从symbol拆分                         | 从symbol拆分       | 如BTCUSDT→USDT               |
| `custom_order_id`       | `clientOrderId`                   | `clientOrderId` | `clientOrderId`                   | `clientOrderId`                   | `clientOrderId` | 直接映射                        |
| `ts`                    | `time`                            | `time`          | `time`                            | `time`                            | `time`          | 原始事件时间                      |
| `origin_price`          | `price`                           | `price`         | `price`                           | `price`                           | `price`         | 转为Decimal(18,8)             |
| `origin_quantity`       | `origQty`                         | `origQty`       | `origQty`                         | `origQty`                         | `origQty`       | 转为Decimal(36,8)             |
| `total_average_price`   | `cummulativeQuoteQty/executedQty` | `avgPrice`      | `cummulativeQuoteQty/executedQty` | `cummulativeQuoteQty/executedQty` | `avgPrice`      | 现货需计算：<br>`成交总额/成交数量`       |
| `total_filled_quantity` | `executedQty`                     | `executedQty`   | `executedQty`                     | `executedQty`                     | `executedQty`   | 转为Decimal(36,8)             |
| `operation`             | `side`                            | `side`          | `side`                            | `side`                            | `side`          | 操作: BUY SELL                |
| `order_side`            | -                                 | `positionSide`  | -                                 | -                                 | positionSide    | long short                  |
| `order_time_in_force`   | `timeInForce`                     | `timeInForce`   | `timeInForce`                     | `timeInForce`                     | `timeInForce`   | 直接映射                        |
| `reduce_only`           | `side`                            | `reduceOnly`    | `0`                               | `0`                               | `reduceOnly`    | 转为UInt8：<br>true=1, false=0 |
| `order_type`            | `type`                            | `type`          | `type`                            | `type`                            | `type`          | limit market ...            |
| `order_state`           | `status`                          | `status`        | `status`                          | `status`                          | `status`        | 订单状态                        |
| `dimension`             | Quantity                          | Quantity        | -Quantity                         | Quantity                          | Quantity        | Quantity    Lot             |
| `commission`            | `commission`                      | `commission`    | `commission`                      | `commission`                      | `commission`    | 转为Decimal(18,8)             |
| `contract_size`         | -                                 | -               | -                                 | -                                 | -               | 需从外部合约规范获取并计算               |
| `info`                  | 原始JSON                            | 原始JSON          | 原始JSON                            | 原始JSON                            | 原始JSON          | 完整存储API响应                   |
| `created_at`            | `time`                            | `time`          | `time`                            | `time`                            | `time`          | 订单创建时间                      |
| `u_time`                | updateTime                        | updateTime      | updateTime                        | updateTime                        | updateTime      | 交易所更新时间                     |
| `c_time`                | workingTime                       | time            | time                              | time                              | time            | 订单被添加到 order book 的时间       |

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

- [现货 | 专业版现货](https://developers.binance.com/docs/zh-CN/binance-spot-api-docs/rest-api/account-endpoints#%E8%B4%A6%E6%88%B7%E6%88%90%E4%BA%A4%E5%8E%86%E5%8F%B2-user_data)
- 调用方法: `private_get_mytrades`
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

- [U本位合约 | 专业版U本位合约](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/trade/rest-api/Account-Trade-List)
- 调用方法: `fapiprivate_get_usertrades`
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

- [杠杆账户 | 专业版杠杆账户](https://developers.binance.com/docs/zh-CN/margin_trading/trade/Query-Margin-Account-Trade-List#request-parameters)
- 调用方法: `sapi_get_margin_mytrades`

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

- [统一账户 杠杆](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/trade/Margin-Account-Trade-List)
- 调用方法: `papi_get_margin_mytrades`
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

- [统一账户 合约](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/trade/UM-Account-Trade-List)
- 调用方法: `papi_get_um_usertrades`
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

## ledger表字段映射表

| 表字段           | 现货(专业)            | U本位合约(专业)                  | 杠杆(专业)            | 统一杠杆              | 统一合约                       | 处理逻辑说明      |
|---------------|-------------------|----------------------------|-------------------|-------------------|----------------------------|-------------|
| `name`        | -                 | -                          | -                 | -                 | -                          | 需外部设置       |
| `exchange`    | -                 | -                          | -                 | -                 | -                          | 需外部设置       |
| `market_type` | `SPOT`            | `UFUTURES`                 | `MARGIN`          | `MARGIN`          | `UFUTURES`                 | 根据API调用自动设置 |
| `ledger_type` | `trade`           | `trade`                    | `trade`           | `trade`           | `trade`                    | 根据交易特征判断    |
| `market_id`   | `exchange`_`id`   | `exchange`_`id`            | `exchange`_`id`   | `exchange`_`id`   | `exchange`_`id`            | 需外部设置       |
| `asset`       | `commissionAsset` | `commissionAsset`          | `commissionAsset` | `commissionAsset` | `commissionAsset`          | 手续费资产       |
| `symbol`      | `symbol`          | `symbol`                   | `symbol`          | `symbol`          | `symbol`                   | 交易对符号       |
| `trade_id`    | `id`              | `id`                       | `id`              | `id`              | `id`                       | 交易ID        |
| `order_id`    | `orderId`         | `orderId`                  | `orderId`         | `orderId`         | `orderId`                  | 订单ID        |
| `amount`      | `commission`      | `commission`/`realizedPnl` | `commission`      | `commission`      | `commission`/`realizedPnl` | 金额(手续费/盈亏)  |
| `ts`          | `time`            | `time`                     | `time`            | `time`            | `time`                     | 交易时间戳       |
| `created_at`  | -                 | -                          | -                 | -                 | -                          | 系统生成        |
| `u_time`      | time              | time                       | time              | time              | time                       | 交易所创建时间     |
| `c_time`      | time              | time                       | time              | time              | time                       | 交易所创建时间     |

<details>
<summary>
    获取流水账单(统一杠杆 | 现货 无法获取)
</summary>
- [现货 | 专业版现货](https://developers.binance.com/docs/zh-CN/binance-spot-api-docs/rest-api/account-endpoints#%E8%B4%A6%E6%88%B7%E6%88%90%E4%BA%A4%E5%8E%86%E5%8F%B2-user_data)
- 调用方法: `private_get_mytrades`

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

- [U本位合约 | 专业版U本位合约](https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/account/rest-api/Get-Income-History)
- 调用方法: `fapiprivate_get_income`
<details>
<summary>点击查看U本位合约示例</summary>
<pre>
[
	{
    	"symbol": "", // 交易对，仅针对涉及交易对的资金流
    	"incomeType": "TRANSFER",	// 资金流类型
    	"income": "-0.37500000", // 资金流数量，正数代表流入，负数代表流出
    	"asset": "USDT", // 资产内容
    	"info":"TRANSFER", // 备注信息，取决于流水类型
    	"time": 1570608000000, // 时间
    	"tranId":9689322392,		// 划转ID
    	"tradeId":""					// 引起流水产生的原始交易ID
	},
	{
   		"symbol": "BTCUSDT",
    	"incomeType": "COMMISSION", 
    	"income": "-0.01000000",
    	"asset": "USDT",
    	"info":"COMMISSION",
    	"time": 1570636800000,
    	"tranId":9689322392,		
    	"tradeId":"2059192"					
	}
]
</pre>
</details>

- [杠杆账户 | 专业版杠杆账户](https://developers.binance.com/docs/zh-CN/margin_trading/account/Query-Cross-Isolated-Margin-Capital-Flow)
- 调用方法: `sapi_get_margin_capital_flow`
<details>
<summary>点击查看杠杆账户示例</summary>
<pre>
[
  { 
    "id": 123456,
    "tranId": 123123,
    "timestamp": 1691116657000,
    "asset": "USDT",
    "symbol": "BTCUSDT",
    "type": "BORROW",
    "amount": "101"
  },
  {
    "id": 123457,
    "tranId": 123124,
    "timestamp": 1691116658000,
    "asset": "BTC",
    "symbol": "BTCUSDT",
    "type": "REPAY",
    "amount": "10"
  }
]
</pre>
</details>

- [统一账户 杠杆]()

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

- [统一账户 合约](https://developers.binance.com/docs/zh-CN/derivatives/portfolio-margin/account/Get-UM-Income-History)
- 调用方法: `papi_get_um_income`
<details>
<summary>点击查看统一合约示例</summary>
<pre>
[
    {
        "symbol": "",               // 交易对，仅针对涉及交易对的资金流
        "incomeType": "TRANSFER",   // 资金流类型
        "income": "-0.37500000",    // 资金流数量，正数代表流入，负数代表流出
        "asset": "USDT",            // 资产内容
        "info":"TRANSFER",          // 备注信息，取决于流水类型
        "time": 1570608000000,      
        "tranId":"9689322392",      // 划转ID
        "tradeId":""                // 引起流水产生的原始交易ID 
    },
    {
        "symbol": "BTCUSDT",
        "incomeType": "COMMISSION", 
        "income": "-0.01000000",
        "asset": "USDT",
        "info":"COMMISSION",
        "time": 1570636800000,
        "tranId":"9689322392",
        "tradeId":"2059192"
    }
]
</pre>
</details>

</details>