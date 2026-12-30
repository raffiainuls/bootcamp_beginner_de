-- Grain: route x day type x hour. How many buses of a route leave in each hour.
WITH routes AS (
    SELECT route_id, route_short_name, route_long_name, service_type
    FROM {{ ref('stg_routes') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

trips AS (
    SELECT trip_id, route_id, service_id
    FROM {{ ref('stg_trips') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

service_days AS (
    SELECT service_id, day_type
    FROM {{ ref('stg_service_days') }}
    WHERE feed_version IN {{ latest_feed_version() }}
),

departures AS (
    SELECT trip_id, departure_hour
    FROM {{ ref('stg_trip_departures') }}
    WHERE feed_version IN {{ latest_feed_version() }}
)

SELECT
    r.route_id AS route_id,
    r.route_short_name AS route_short_name,
    r.route_long_name AS route_long_name,
    r.service_type AS service_type,
    sd.day_type AS day_type,
    d.departure_hour AS hour,
    count() AS departures
FROM departures AS d
INNER JOIN trips AS t ON t.trip_id = d.trip_id
INNER JOIN service_days AS sd ON sd.service_id = t.service_id
INNER JOIN routes AS r ON r.route_id = t.route_id
GROUP BY route_id, route_short_name, route_long_name, service_type, day_type, hour
