{{ config(materialized='view') }}

SELECT
    slug,
    name,
    category,
    1 AS is_active
FROM {{ source('raw', 'dim_protocol') }}