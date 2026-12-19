CREATE TABLE IF NOT EXISTS raw.facilities (
    facility_id      Int32,
    facility_code    String,
    facility_name    String,
    facility_type_id Int16,
    province_id      Nullable(Int32),
    regency_id       Nullable(Int32),
    is_supplier      Int16,
    created_at       DateTime,
    updated_at       DateTime,
    _loaded_at       DateTime DEFAULT now()
) ENGINE = MergeTree ORDER BY facility_id
