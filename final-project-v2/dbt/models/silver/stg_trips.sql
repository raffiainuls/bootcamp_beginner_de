SELECT
    feed_version,
    trim(trip_id) AS trip_id,
    trim(route_id) AS route_id,
    trim(service_id) AS service_id,
    trim(trip_headsign) AS trip_headsign,
    trim(trip_short_name) AS trip_short_name,
    toUInt8OrZero(trim(direction_id)) AS direction_id,
    nullIf(trim(shape_id), '') AS shape_id
FROM {{ source('bronze', 'raw_trips') }}
WHERE trim(trip_id) != ''
