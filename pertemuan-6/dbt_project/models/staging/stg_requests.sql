SELECT
    request_id,
    request_number,
    requester_id,
    supplier_id,
    program_id,
    status_id,
    total_lines,
    toDate(created_at) AS request_date,
    created_at,
    shipped_at,
    received_at
FROM {{ source('raw', 'requests') }}
WHERE deleted_at IS NULL
