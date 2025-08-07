
## 同步数据 from mysql
## 使用步骤
1. clickhouse-client 连接 ck-server
2. 执行 @strategy_hub.sql

## 注意
1. 数据源- strategy-hub: https://github.com/cybernonce/strategy-hub/blob/main/app/schema.sql
2. 数据实效性： 
    LIFETIME(MIN 30 MAX 60) -> 每隔 30-60 秒，ClickHouse 会自动从 MySQL 重新加载一次数据


