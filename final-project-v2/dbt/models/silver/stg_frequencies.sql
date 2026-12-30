-- A frequency row means: this trip leaves every headway_secs from start_sec until (not including) end_sec.
SELECT
    feed_version,
    trip_id,
    start_sec,
    end_sec,
    headway_secs,
    -- Invalid rows (no headway, end before start) get 0 departures; a dbt test reports them.
    ifNull(
        if(headway_secs > 0 AND end_sec > start_sec,
           toUInt32(ceil((toInt64(end_sec) - toInt64(start_sec)) / headway_secs)),
           0),
        0) AS departures
FROM (
    SELECT
        feed_version,
        trim(trip_id) AS trip_id,
        {{ gtfs_seconds('start_time') }} AS start_sec,
        {{ gtfs_seconds('end_time') }} AS end_sec,
        toUInt32OrZero(trim(headway_secs)) AS headway_secs
    FROM {{ source('bronze', 'raw_frequencies') }}
    WHERE trim(trip_id) != ''
)
