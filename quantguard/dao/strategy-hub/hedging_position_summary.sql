DROP VIEW IF EXISTS quantguard.hedging_position_summary;


CREATE VIEW quantguard.hedging_position_summary AS 
SELECT
    coalesce(NULLIF(t1.name, ''), NULLIF(t2.name, ''), NULLIF(t3.name, '')) AS name,
    concat(coalesce(NULLIF(t1.asset, ''), NULLIF(t2.base_asset, ''), NULLIF(t3.asset, '')),'_USDT') AS symbol,
    ifNull(t2.quantity * t2.average_price,0) AS swap_usdt,
    ifNull(t1.total * t1.price,0) AS spot_usdt,
    ifNull(t1.unrealized_pnl,0)+ifNull(t2.unrealized_pnl,0) AS unrealized_pnl,
    (ifNull(t2.quantity,0)+ifNull(t1.total,0))*((ifNull(t1.price,0)+ifNull(t2.average_price,0))/2) AS exposured,
    t4.value AS funding_fee,
    t4.ddl AS funding_fee_ddl,
    t4.created_at AS created_at,
    /*
    * current = 现货购入价值 / 本金
    * leverage 为后台配置的杠杆率
    */
    if(t6.capital>0, abs(ifNull(t1.total * t1.price, 0)) / t6.capital, 0) AS current,
    t6.leverage as leverage,
    t3.position_ratio AS min_target,
    t3.max_position_ratio AS max_target
FROM (
    SELECT 
        name, replaceOne(asset, 'BETH', 'ETH') as asset, sum(total) as total, 
        sum(available) as available, sum(frozen) as frozen, sum(borrowed) as borrowed, 
        avg(price) as price, sum(unrealized_pnl) as unrealized_pnl
    FROM quantguard.balance FINAL WHERE position(name, '-readonly') > 0 and asset NOT IN ('USDT')
    group by name,asset
) t1
FULL JOIN (
    SELECT base_asset, name, quantity, average_price, unrealized_pnl
    FROM quantguard.position FINAL WHERE position(name, '-readonly') > 0
) t2 ON t1.name = t2.name AND t1.asset = t2.base_asset
FULL JOIN (
    SELECT 
        a.account as name, asset, position_ratio,max_position_ratio
    FROM
        (
            SELECT concat(account,'-readonly') AS account, portfolio FROM strategy_hub.arbitrage_config
        ) a LEFT JOIN 
        (
            SELECT group,
            arrayFirst(x->x!='',multiIf(
                position(symbol,'_')>0,splitByChar('_',symbol),
                position(symbol,'-')>0,splitByChar('-',symbol),[symbol]
            )) AS asset,position_ratio,max_position_ratio
            FROM strategy_hub.arbitrage_portfolio
        ) b on a.portfolio=b.group
) t3 ON t1.name=t3.name AND t1.asset=t3.asset
LEFT JOIN (
    SELECT base_asset, value, created_at, ddl FROM (
        SELECT base_asset, value, created_at, ddl FROM quantguard.funding_fee
        WHERE quote_asset='USDT'
        ORDER BY created_at DESC LIMIT 1 BY base_asset
    )
) t4 ON coalesce(NULLIF(t1.asset, ''), NULLIF(t2.base_asset, ''), NULLIF(t3.asset, '')) = t4.base_asset
LEFT JOIN (
    SELECT 
        a.account as name, capital, max_position_ratio as leverage
    FROM
    (   
        SELECT name as account, sum(total * price) as capital
        FROM quantguard.balance FINAL where position(name, '-readonly') > 0 
        group by account
    ) a LEFT JOIN
    (
        select concat(account, '-readonly') as account, max_position_ratio from strategy_hub.arbitrage_config
    ) b on a.account = b.account
) t6 ON coalesce(NULLIF(t1.name, ''), NULLIF(t2.name, ''), NULLIF(t3.name, ''))=t6.name;
