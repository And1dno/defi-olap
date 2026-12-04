{{ config(materialized='view') }}

SELECT
    date AS date_key,
    slug,
    tvl AS value
FROM {{ source('raw', 'raw_tvl_history') }}
WHERE tvl >= 0