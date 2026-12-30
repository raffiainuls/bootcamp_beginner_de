SELECT
    request_date,
    count() AS total_requests,
    sum(total_lines) AS total_lines,
    uniqExact(requester_id) AS unique_requesters,
    countIf(shipped_at IS NOT NULL) AS shipped_requests
FROM {{ ref('stg_requests') }}
GROUP BY request_date
ORDER BY request_date
