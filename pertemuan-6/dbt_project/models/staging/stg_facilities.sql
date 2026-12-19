SELECT
    facility_id,
    facility_code,
    facility_name,
    facility_type_id,
    province_id,
    regency_id,
    is_supplier = 1 AS is_supplier
FROM {{ source('raw', 'facilities') }}
