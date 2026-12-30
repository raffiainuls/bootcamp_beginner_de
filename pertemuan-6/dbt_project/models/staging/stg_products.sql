SELECT
    product_id,
    product_code,
    product_name,
    product_type_id,
    is_cold_chain = 1 AS is_cold_chain,
    min_temp_c,
    max_temp_c
FROM {{ source('raw', 'products') }}
