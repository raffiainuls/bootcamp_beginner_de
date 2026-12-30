-- Grain: one row per station (a stop without a station counts as its own station).
WITH trips AS (
    SELECT trip_id, route_id, service_id
    FROM {{ ref('stg_trips') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

stops AS (
    SELECT stop_id, station_id, station_name, station_lat, station_lon
    FROM {{ ref('stg_stops') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

routes AS (
    SELECT route_id, route_short_name, service_type
    FROM {{ ref('stg_routes') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

-- How many times each trip leaves on a working day.
trip_weekday_departures AS (
    SELECT d.trip_id AS trip_id, count() AS departures
    FROM {{ ref('stg_trip_departures') }} AS d
    INNER JOIN trips AS t ON t.trip_id = d.trip_id
    WHERE d.feed_version IN {{ latest_feed_version() }}
      AND t.service_id IN (
          SELECT service_id
          FROM {{ ref('stg_service_days') }}
          WHERE feed_version IN {{ latest_feed_version() }}
            AND day_type = 'Hari kerja'
      )
    GROUP BY trip_id
)

SELECT
    s.station_id AS station_id,
    any(s.station_name) AS station_name,
    any(s.station_lat) AS lat,
    any(s.station_lon) AS lon,
    uniqExact(s.stop_id) AS platform_count,
    uniqExact(t.route_id) AS route_count,
    arrayStringConcat(arraySort(groupUniqArray(r.service_type)), ', ') AS service_types,
    arrayStringConcat(arraySort(groupUniqArray(r.route_short_name)), ', ') AS route_list,
    sum(twd.departures) AS buses_per_weekday
FROM {{ ref('stg_stop_times') }} AS st
INNER JOIN trips AS t ON t.trip_id = st.trip_id
INNER JOIN stops AS s ON s.stop_id = st.stop_id
INNER JOIN routes AS r ON r.route_id = t.route_id
LEFT JOIN trip_weekday_departures AS twd ON twd.trip_id = st.trip_id
WHERE st.feed_version IN {{ latest_feed_version() }}
GROUP BY station_id
