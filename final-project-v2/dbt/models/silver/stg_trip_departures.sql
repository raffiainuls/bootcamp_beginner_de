-- One row per bus departure in a day.
-- Trips listed in frequencies are expanded with their headway.
-- Trips not listed in frequencies run once, at the departure time of their first stop.
WITH frequency_departures AS (
    SELECT
        feed_version,
        trip_id,
        start_sec + n * headway_secs AS departure_sec
    FROM {{ ref('stg_frequencies') }}
    ARRAY JOIN range(departures) AS n
    WHERE headway_secs > 0
),

single_departures AS (
    SELECT
        st.feed_version AS feed_version,
        st.trip_id AS trip_id,
        min(st.departure_sec) AS departure_sec
    FROM {{ ref('stg_stop_times') }} AS st
    LEFT ANTI JOIN {{ ref('stg_frequencies') }} AS f
        ON f.feed_version = st.feed_version
       AND f.trip_id = st.trip_id
    GROUP BY st.feed_version, st.trip_id
)

SELECT
    feed_version,
    trip_id,
    departure_sec,
    toUInt8(intDiv(departure_sec, 3600) % 24) AS departure_hour
FROM (
    SELECT * FROM frequency_departures
    UNION ALL
    SELECT * FROM single_departures
)
