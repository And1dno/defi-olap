-- Недельные агрегаты TVL
CREATE TABLE IF NOT EXISTS fct_tvl_weekly_rollup (
    week_start Date,
    protocol_key UInt32,
    chain_key UInt16,
    tvl_avg AggregateFunction(avg, Float64),
    tvl_max AggregateFunction(max, Float64),
    tvl_min AggregateFunction(min, Float64)
) ENGINE = AggregatingMergeTree()
ORDER BY (week_start, protocol_key, chain_key);

CREATE MATERIALIZED VIEW IF NOT EXISTS mv_tvl_weekly
TO fct_tvl_weekly_rollup AS
SELECT
    toStartOfWeek(date_key) AS week_start,
    protocol_key,
    chain_key,
    avgState(value) AS tvl_avg,
    maxState(value) AS tvl_max,
    minState(value) AS tvl_min
FROM fct_defi_metrics
WHERE metric_key = 1 -- 1 = TVL
GROUP BY week_start, protocol_key, chain_key;

-- Месячные агрегаты TVL
CREATE TABLE IF NOT EXISTS fct_tvl_monthly_rollup (
    month_start Date,
    protocol_key UInt32,
    chain_key UInt16,
    tvl_avg AggregateFunction(avg, Float64),
    tvl_max AggregateFunction(max, Float64),
    tvl_min AggregateFunction(min, Float64)
) ENGINE = AggregatingMergeTree()
ORDER BY (month_start, protocol_key, chain_key);

CREATE MATERIALIZED VIEW IF NOT EXISTS mv_tvl_monthly
TO fct_tvl_monthly_rollup AS
SELECT
    toStartOfMonth(date_key) AS month_start,
    protocol_key,
    chain_key,
    avgState(value) AS tvl_avg,
    maxState(value) AS tvl_max,
    minState(value) AS tvl_min
FROM fct_defi_metrics
WHERE metric_key = 1
GROUP BY month_start, protocol_key, chain_key;