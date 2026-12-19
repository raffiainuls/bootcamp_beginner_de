-- Grain: one row per route in the newest feed version.
WITH routes AS (
    SELECT route_id, route_short_name, route_long_name, service_type, route_color
    FROM {{ ref('stg_routes') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

trips AS (
    SELECT trip_id, route_id, service_id, shape_id
    FROM {{ ref('stg_trips') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

stop_times AS (
    SELECT trip_id, stop_id, arrival_sec, departure_sec
    FROM {{ ref('stg_stop_times') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

stops AS (
    SELECT stop_id, station_id
    FROM {{ ref('stg_stops') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

-- min() keeps the Nullable type, so a route without a fare rule gets NULL, not 0 (free).
fares AS (
    SELECT route_id, min(fare_idr) AS fare_idr
    FROM {{ ref('stg_fares') }}
    WHERE feed_version IN {{ latest_feed_version() }}
    GROUP BY route_id
),

-- Length of each shape: sum of the distances between consecutive points.
shape_lengths AS (
    SELECT shape_id, sum(segment_m) / 1000 AS length_km
    FROM (
        SELECT
            shape_id,
            geoDistance(
                lon, lat,
                lagInFrame(lon, 1, lon) OVER w,
                lagInFrame(lat, 1, lat) OVER w
            ) AS segment_m
        FROM {{ ref('stg_shapes') }}
        WHERE feed_version IN {{ latest_feed_version() }}
        WINDOW w AS (PARTITION BY shape_id ORDER BY point_sequence ROWS BETWEEN 1 PRECEDING AND CURRENT ROW)
    )
    GROUP BY shape_id
),

-- Travel time of one trip: from leaving the first stop to arriving at the last stop.
trip_times AS (
    SELECT trip_id, (max(arrival_sec) - min(departure_sec)) / 60 AS travel_time_min
    FROM stop_times
    GROUP BY trip_id
),

trip_metrics AS (
    SELECT
        t.route_id AS route_id,
        sl.length_km AS length_km,
        tt.travel_time_min AS travel_time_min
    FROM trips AS t
    LEFT JOIN shape_lengths AS sl ON sl.shape_id = t.shape_id
    LEFT JOIN trip_times AS tt ON tt.trip_id = t.trip_id
),

route_metrics AS (
    SELECT
        route_id,
        count() AS trip_variants,
        max(length_km) AS route_length_km,
        avg(travel_time_min) AS avg_travel_time_min,
        sumIf(length_km, travel_time_min > 0) / (sumIf(travel_time_min, travel_time_min > 0) / 60) AS avg_speed_kmh
    FROM trip_metrics
    GROUP BY route_id
),

route_stations AS (
    SELECT t.route_id AS route_id, uniqExact(s.station_id) AS station_count
    FROM stop_times AS st
    INNER JOIN trips AS t ON t.trip_id = st.trip_id
    INNER JOIN stops AS s ON s.stop_id = st.stop_id
    GROUP BY route_id
),

departures_by_day AS (
    SELECT
        route_id,
        sumIf(departures, day_type = 'Hari kerja') AS departures_weekday,
        sumIf(departures, day_type = 'Sabtu') AS departures_saturday,
        sumIf(departures, day_type = 'Minggu') AS departures_sunday
    FROM {{ ref('mart_route_hourly_frequency') }}
    GROUP BY route_id
),

active_trips AS (
    SELECT trip_id, route_id
    FROM trips
    WHERE service_id IN (
        SELECT service_id
        FROM {{ ref('stg_service_days') }}
        WHERE feed_version IN {{ latest_feed_version() }}
    )
),

operating_hours AS (
    SELECT
        t.route_id AS route_id,
        toNullable(min(d.departure_sec)) AS first_departure_sec,
        toNullable(max(d.departure_sec)) AS last_departure_sec
    FROM {{ ref('stg_trip_departures') }} AS d
    INNER JOIN active_trips AS t ON t.trip_id = d.trip_id
    WHERE d.feed_version IN {{ latest_feed_version() }}
    GROUP BY route_id
),

-- Busiest working-day hour. On a tie the earliest hour wins.
weekday_peak AS (
    SELECT
        route_id,
        toNullable(argMax(hour, tuple(departures, -toInt16(hour)))) AS peak_hour_weekday,
        max(departures) AS peak_departures_per_hour
    FROM {{ ref('mart_route_hourly_frequency') }}
    WHERE day_type = 'Hari kerja'
    GROUP BY route_id
)

SELECT
    r.route_id AS route_id,
    r.route_short_name AS route_short_name,
    r.route_long_name AS route_long_name,
    r.service_type AS service_type,
    r.route_color AS route_color,
    f.fare_idr AS fare_idr,
    f.fare_idr = 0 AS is_free,
    rm.trip_variants AS trip_variants,
    rs.station_count AS station_count,
    round(rm.route_length_km, 1) AS route_length_km,
    round(rm.avg_travel_time_min, 0) AS avg_travel_time_min,
    round(rm.avg_speed_kmh, 1) AS avg_speed_kmh,
    {{ seconds_to_hhmm('oh.first_departure_sec') }} AS first_departure,
    {{ seconds_to_hhmm('oh.last_departure_sec') }} AS last_departure,
    oh.last_departure_sec >= 22 * 3600 AS runs_after_22,
    dd.departures_weekday AS departures_weekday,
    dd.departures_saturday AS departures_saturday,
    dd.departures_sunday AS departures_sunday,
    wp.peak_hour_weekday AS peak_hour_weekday,
    wp.peak_departures_per_hour AS peak_departures_per_hour
FROM routes AS r
LEFT JOIN fares AS f ON f.route_id = r.route_id
LEFT JOIN route_metrics AS rm ON rm.route_id = r.route_id
LEFT JOIN route_stations AS rs ON rs.route_id = r.route_id
LEFT JOIN departures_by_day AS dd ON dd.route_id = r.route_id
LEFT JOIN operating_hours AS oh ON oh.route_id = r.route_id
LEFT JOIN weekday_peak AS wp ON wp.route_id = r.route_id
