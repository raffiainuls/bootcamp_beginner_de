SELECT
    feed_version,
    trim(route_id) AS route_id,
    trim(route_short_name) AS route_short_name,
    trim(route_long_name) AS route_long_name,
    if(trim(route_desc) = '', 'Tidak diketahui', trim(route_desc)) AS service_type,
    if(trim(route_color) = '', '#64748B', concat('#', upper(trim(route_color)))) AS route_color
FROM {{ source('bronze', 'raw_routes') }}
WHERE trim(route_id) != ''
