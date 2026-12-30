SELECT
    f.facility_id AS facility_id,
    f.facility_name AS facility_name,
    p.product_id AS product_id,
    p.product_name AS product_name,
    p.is_cold_chain AS is_cold_chain,
    sum(i.qty_available) AS total_qty_available,
    count() AS inventory_rows
FROM {{ ref('stg_inventory') }} AS i
INNER JOIN {{ ref('stg_facilities') }} AS f ON f.facility_id = i.facility_id
INNER JOIN {{ ref('stg_products') }} AS p ON p.product_id = i.product_id
GROUP BY facility_id, facility_name, product_id, product_name, is_cold_chain
ORDER BY facility_id, product_id
