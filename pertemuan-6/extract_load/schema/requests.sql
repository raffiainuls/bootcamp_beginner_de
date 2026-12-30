CREATE TABLE IF NOT EXISTS raw.requests (
    request_id     Int32,
    request_number String,
    requester_id   Int32,
    supplier_id    Int32,
    program_id     Int16,
    status_id      Int16,
    total_lines    Int32,
    created_at     DateTime,
    approved_at    Nullable(DateTime),
    shipped_at     Nullable(DateTime),
    received_at    Nullable(DateTime),
    updated_at     DateTime,
    deleted_at     Nullable(DateTime),
    _loaded_at     DateTime DEFAULT now()
) ENGINE = MergeTree ORDER BY request_id
