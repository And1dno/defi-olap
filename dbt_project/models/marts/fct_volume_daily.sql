{{ config(
    materialized='incremental',
    unique_key=['date_key', 'protocol_key', 'chain_key', 'metric_key'],
    incremental_strategy='delete+insert'
) }}

SELECT
    today() AS date_key,
    1 AS protocol_key,
    1 AS chain_key,
    3 AS metric_key,
    0.0 AS value,
    1 AS source_id,
    1 AS quality_flag,
    now() AS ingested_at
WHERE 1=0