-- Warning: routes without a fare rule. The pipeline continues; the fare shows as empty.
{{ config(severity = 'warn') }}
SELECT route_id, route_long_name, service_type
FROM {{ ref('mart_route_summary') }}
WHERE fare_idr IS NULL
