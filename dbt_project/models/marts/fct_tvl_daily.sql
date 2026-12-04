{{ config(
    materialized='incremental',
    alias='fct_defi_metrics',
    unique_key=['date_key', 'protocol_key', 'chain_key', 'metric_key'],
    incremental_strategy='delete+insert'
) }}

SELECT
    s.date_key,
    p.protocol_key,
    1 AS chain_key,
    1 AS metric_key,
    s.value,
    1 AS source_id,
    1 AS quality_flag,
    now() AS ingested_at
FROM {{ ref('stg_tvl_history') }} s
JOIN {{ source('raw', 'dim_protocol') }} p ON s.slug = p.slug

{% if is_incremental() %}
  WHERE s.date_key > (SELECT max(date_key) FROM {{ this }})
{% endif %}