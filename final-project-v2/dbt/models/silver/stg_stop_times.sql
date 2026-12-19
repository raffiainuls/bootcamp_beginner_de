SELECT
    feed_version,
    trim(trip_id) AS trip_id,
    toUInt16(trim(stop_sequence)) AS stop_sequence,
    trim(stop_id) AS stop_id,
    {{ gtfs_seconds('arrival_time') }} AS arrival_sec,
    {{ gtfs_seconds('departure_time') }} AS departure_sec
FROM {{ source('bronze', 'raw_stop_times') }}
WHERE trim(trip_id) != ''
