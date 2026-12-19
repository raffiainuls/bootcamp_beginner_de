SELECT
    inventory_id,
    facility_id,
    program_id,
    product_id,
    lot_id,
    qty_available
FROM {{ source('raw', 'inventory') }}
