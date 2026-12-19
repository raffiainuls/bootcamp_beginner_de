CREATE TABLE IF NOT EXISTS raw.products (
    product_id      Int32,
    product_code    String,
    product_name    String,
    product_type_id Int16,
    is_cold_chain   Int16,
    min_temp_c      Nullable(Float64),
    max_temp_c      Nullable(Float64),
    created_at      DateTime,
    updated_at      DateTime,
    _loaded_at      DateTime DEFAULT now()
) ENGINE = MergeTree ORDER BY product_id
