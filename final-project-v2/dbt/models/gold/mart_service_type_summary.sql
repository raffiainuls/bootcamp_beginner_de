-- Grain: one row per service type (BRT, Mikrotrans, ...).
WITH route_types AS (
    SELECT route_id, service_type
    FROM {{ ref('mart_route_summary') }}
),

stations_per_type AS (
    SELECT rt.service_type AS service_type, uniqExact(s.station_id) AS station_count
    FROM {{ ref('stg_stop_times') }} AS st
    INNER JOIN {{ ref('stg_trips') }} AS t
        ON t.feed_version = st.feed_version AND t.trip_id = st.trip_id
    INNER JOIN {{ ref('stg_stops') }} AS s
        ON s.feed_version = st.feed_version AND s.stop_id = st.stop_id
    INNER JOIN route_types AS rt ON rt.route_id = t.route_id
    WHERE st.feed_version IN {{ latest_feed_version() }}
    GROUP BY service_type
)

SELECT
    rs.service_type AS service_type,
    count() AS route_count,
    any(spt.station_count) AS station_count,
    sum(rs.departures_weekday) AS departures_weekday,
    sum(rs.departures_saturday) AS departures_saturday,
    sum(rs.departures_sunday) AS departures_sunday,
    min(rs.fare_idr) AS min_fare_idr,
    max(rs.fare_idr) AS max_fare_idr,
    countIf(rs.fare_idr = 0) AS free_routes,
    countIf(rs.fare_idr IS NULL) AS routes_without_fare,
    round(avg(rs.route_length_km), 1) AS avg_route_length_km
FROM {{ ref('mart_route_summary') }} AS rs
LEFT JOIN stations_per_type AS spt ON spt.service_type = rs.service_type
GROUP BY service_type
