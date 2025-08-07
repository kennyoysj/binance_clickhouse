TRUNCATE TABLE balance;
TRUNCATE TABLE balance_snapshot;
TRUNCATE TABLE position;
TRUNCATE TABLE position_snapshot;
TRUNCATE TABLE order;
TRUNCATE TABLE ledger;

CREATE TABLE quantguard.balance
(
    `name`           String COMMENT '用户账户名',
    `exchange`       String COMMENT '交易所',
    `asset`          String COMMENT '资产名称',
    `market_type`    String COMMENT '钱包类型：SPOT=现货, UFUTURES=U本位合约, CFUTURES=币本位合约, MARGIN=全仓杠杆',
    `total`          SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '总余额',
    `available`      SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '可用余额',
    `frozen`         SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '冻结余额',
    `borrowed`       SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '借贷金额',
    `unrealized_pnl` SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '未实现盈亏',
    `price`          SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `ts`             SimpleAggregateFunction(anyLast, Nullable (UInt64)) DEFAULT NULL COMMENT '时间戳',
    `info`           SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '原始信息',
    `created_at`     SimpleAggregateFunction(anyLast, Nullable (UInt64)) DEFAULT NULL COMMENT '创建时间',
    `u_time`         SimpleAggregateFunction(max, Nullable(UInt64)) COMMENT '交易所的更新时间',
    `c_time`         SimpleAggregateFunction(min, Nullable(UInt64)) COMMENT '交易所的创建时间'
) ENGINE = AggregatingMergeTree
ORDER BY (name, exchange, asset,market_type)
SETTINGS index_granularity = 8192
COMMENT '资产表';

CREATE TABLE quantguard.balance_snapshot
(
    `name`           String COMMENT '用户账户名',
    `exchange`       String COMMENT '交易所',
    `asset`          String COMMENT '资产名称',
    `market_type`    String COMMENT '钱包类型：SPOT=现货, UFUTURES=U本位合约, CFUTURES=币本位合约, MARGIN=全仓杠杆',
    `total`          SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '总余额',
    `available`      SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '可用余额',
    `frozen`         SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '冻结余额',
    `borrowed`       SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '借贷金额',
    `unrealized_pnl` SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '未实现盈亏',
    `price`          SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `ts`             SimpleAggregateFunction(anyLast, Nullable (UInt64)) DEFAULT NULL COMMENT '时间戳',
    `info`           SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '原始信息',
    `created_at`     UInt64 COMMENT '创建时间',
    `u_time`         SimpleAggregateFunction(max, Nullable(UInt64)) COMMENT '交易所的更新时间',
    `c_time`         SimpleAggregateFunction(min, Nullable(UInt64)) COMMENT '交易所的创建时间'
) ENGINE = AggregatingMergeTree
ORDER BY (name, exchange, asset, market_type, created_at)
PARTITION BY name
SETTINGS index_granularity = 8192
COMMENT '资产快照表';

CREATE TABLE quantguard.position
(
    `name`              String COMMENT '用户账户名',
    `exchange`          String COMMENT '交易所',
    `market_type`       String COMMENT '市场类型:UFUTURES,SPOT,MARGIN,OPTION',
    `base_asset`        String COMMENT '基础资产',
    `quote_asset`       String COMMENT '计价资产',
    `position_side`     SimpleAggregateFunction(anyLast, Nullable(String)) COMMENT '持仓方向：LONG (多仓), SHORT (空仓), NET(净持仓)',
    `ts`                SimpleAggregateFunction(anyLast, Nullable (UInt64)) DEFAULT NULL COMMENT '开仓时间',
    `dimension`         SimpleAggregateFunction(anyLast, Nullable(String)) COMMENT '交易量维度: Lot (张)，Quantity (币)',
    `quantity`          SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '仓位数量',
    `average_price`     SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '开仓均价',
    `unrealized_pnl`    SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '未实现盈亏',
    `liquidation_price` SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '爆仓价格',
    `contract_size`     SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '合约大小',
    `info`              SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '原始信息',
    `created_at`        SimpleAggregateFunction(anyLast, Nullable (UInt64)) DEFAULT NULL COMMENT '创建时间',
    `c_time`            SimpleAggregateFunction(min, Nullable(UInt64)) COMMENT '交易所的创建时间',
    `u_time`            SimpleAggregateFunction(max, Nullable(UInt64)) COMMENT '交易所的更新时间'

) ENGINE = AggregatingMergeTree
ORDER BY (name, exchange, market_type, base_asset, quote_asset)
SETTINGS index_granularity = 8192
COMMENT '仓位表';

CREATE TABLE quantguard.position_snapshot
(
    `name`              String COMMENT '用户账户名',
    `exchange`          String COMMENT '交易所',
    `market_type`       String COMMENT '市场类型:UFUTURES,SPOT,MARGIN,OPTION',
    `base_asset`        String COMMENT '基础资产',
    `quote_asset`       String COMMENT '计价资产',
    `position_side`     SimpleAggregateFunction(anyLast, Nullable(String)) COMMENT '持仓方向：LONG (多仓), SHORT (空仓), NET(净持仓)',
    `ts`                SimpleAggregateFunction(anyLast, Nullable (UInt64)) DEFAULT NULL COMMENT '开仓时间',
    `dimension`         SimpleAggregateFunction(anyLast, Nullable(String)) COMMENT '交易量维度: Lot (张)，Quantity (币)',
    `quantity`          SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '仓位数量',
    `average_price`     SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '开仓均价',
    `unrealized_pnl`    SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '未实现盈亏',
    `liquidation_price` SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '爆仓价格',
    `contract_size`     SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '合约大小',
    `info`              SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '原始信息',
    `created_at`        UInt64 COMMENT '创建时间',
    `c_time`            SimpleAggregateFunction(any, Nullable(UInt64)) COMMENT '交易所的创建时间',
    `u_time`            SimpleAggregateFunction(anyLast, Nullable(UInt64)) COMMENT '交易所的更新时间'
) ENGINE = AggregatingMergeTree
ORDER BY (name, exchange, market_type, base_asset, quote_asset, created_at)
SETTINGS index_granularity = 8192
COMMENT '仓位快照表';

CREATE TABLE quantguard.order
(
    `exchange`              String COMMENT '交易所',
    `name`                  String COMMENT '用户名',
    `market_type`           String COMMENT '交易市场类型',
    `market_order_id`       String COMMENT '交易所订单ID',
    `base_asset`            Nullable(String) DEFAULT NULL COMMENT '基础资产',
    `quote_asset`           Nullable(String) DEFAULT NULL COMMENT '计价资产',
    `custom_order_id`       Nullable(String) DEFAULT NULL COMMENT '自定义订单ID',
    `origin_price`          Nullable(Float64) DEFAULT NULL COMMENT '下单价格',
    `origin_quantity`       Nullable(Float64) DEFAULT NULL COMMENT '下单数量',
    `total_average_price`   Nullable(Float64) DEFAULT NULL COMMENT '总成交均价',
    `total_filled_quantity` Nullable(Float64) DEFAULT NULL COMMENT '总成交数量',
    `order_side`            Nullable(String) DEFAULT NULL COMMENT '订单方向',
    `operation`             Nullable(String) DEFAULT NULL COMMENT '操作类型 open/close',
    `order_time_in_force`   Nullable(String) DEFAULT NULL COMMENT '订单有效期',
    `reduce_only`           Nullable(UInt8) DEFAULT NULL COMMENT '是否只减仓',
    `order_type`            Nullable(String) DEFAULT NULL COMMENT '订单类型',
    `order_state`           Nullable(String) DEFAULT NULL COMMENT '订单状态',
    `dimension`             Nullable(String) DEFAULT NULL COMMENT '仓位方向',
    `commission`            SimpleAggregateFunction(max, Nullable (Float64)) DEFAULT NULL COMMENT '手续费',
    `contract_size`         Nullable(Float64) DEFAULT NULL COMMENT '合约大小',
    `info`                  Nullable(String) DEFAULT NULL COMMENT '原始信息',
    `ts`                    UInt64 COMMENT '时间戳',
    `created_at`            UInt64 COMMENT '创建时间',
    `c_time`                SimpleAggregateFunction(min, Nullable(UInt64)) COMMENT '交易所的创建时间',
    `u_time`                UInt64 COMMENT '交易所的更新时间'
)
ENGINE = ReplacingMergeTree(u_time)
ORDER BY (exchange, name, market_type, market_order_id)
SETTINGS index_granularity = 8192
COMMENT '订单表';

CREATE TABLE quantguard.ledger
(
    `name`        String COMMENT '用户账户名',
    `exchange`    String COMMENT '交易所',
    `market_type` String COMMENT '交易市场类型',
    `ledger_type` String COMMENT '账目类型',
    `market_id`   String COMMENT '交易所ID',
    `ts`          UInt64 COMMENT '时间戳',
    `asset`       SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '资产名称',
    `symbol`      SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '交易对',
    `trade_id`    SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '交易ID',
    `order_id`    SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '订单ID',
    `amount`      SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '金额',
    `info`        SimpleAggregateFunction(anyLast, Nullable (String)) DEFAULT NULL COMMENT '原始信息',
    `created_at`  UInt64 COMMENT '创建时间',
    `c_time`      SimpleAggregateFunction(min, Nullable(UInt64)) COMMENT '交易所的创建时间',
    `u_time`      UInt64 COMMENT '交易所的更新时间'
) ENGINE = AggregatingMergeTree
ORDER BY (exchange, name, market_type, ledger_type, market_id)
SETTINGS index_granularity = 8192
COMMENT '账目表';


CREATE TABLE quantguard.portfolio_share
(
    `portfolio` String COMMENT '投资组合',
    `date`      String COMMENT '时间',
    `asset`     SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `transfer`  SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `net`       SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `shares`    SimpleAggregateFunction(anyLast, Nullable (Int64)) DEFAULT NULL COMMENT ''
) ENGINE = AggregatingMergeTree
ORDER BY (portfolio, date)
SETTINGS index_granularity = 8192
COMMENT 'shares';

CREATE TABLE quantguard.portfolio_turnover
(
    `portfolio`  String COMMENT '投资组合',
    `date`       String COMMENT '时间',
    `volume`     SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `pnl`        SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `commission` SimpleAggregateFunction(anyLast, Nullable (Float64)) DEFAULT NULL COMMENT '',
    `funding`    SimpleAggregateFunction(anyLast, Nullable (Int64)) DEFAULT NULL COMMENT ''
) ENGINE = AggregatingMergeTree
ORDER BY (portfolio, date)
SETTINGS index_granularity = 8192
COMMENT 'shares';


CREATE TABLE quantguard.funding_fee
(
    `name`        String comment '用户账户名',
    `exchange`    String COMMENT '交易所',
    `base_asset`  String COMMENT '基础资产',
    `quote_asset` String COMMENT '报价资产',
    `ddl`         UInt64 COMMENT '到期时间',
    `period`      SimpleAggregateFunction(anyLast, UInt64) COMMENT '结算周期(秒)',
    `value`       SimpleAggregateFunction(anyLast, Float64) COMMENT '资金费率值',
    `c_time`      UInt64 COMMENT '创建时间'
) ENGINE = AggregatingMergeTree()
ORDER BY (name,exchange, base_asset, quote_asset, ddl, c_time);


CREATE TABLE IF NOT EXISTS quantguard.staking_balance
(
    exchange String,
    account String,
    asset String,
    timestamp Int64,
    amount SimpleAggregateFunction(anyLast, Float64),
    latest_interest SimpleAggregateFunction(anyLast, Float64),
    total_interest SimpleAggregateFunction(anyLast, Float64),
    apy SimpleAggregateFunction(anyLast, Float64),
    created_at SimpleAggregateFunction(anyLast, Int64)
)
ENGINE = AggregatingMergeTree()
ORDER BY (exchange, account, asset, timestamp);
