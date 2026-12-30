CREATE TABLE IF NOT EXISTS raw.inventory (
    inventory_id  Int32,
    facility_id   Int32,
    program_id    Int16,
    product_id    Int32,
    lot_id        Nullable(Int32),
    qty_available Int64,
    created_at    DateTime,
    updated_at    DateTime,
    _loaded_at    DateTime DEFAULT now()
) ENGINE = MergeTree ORDER BY inventory_id
