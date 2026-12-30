-- Error: an id must appear once per feed version. Returns the duplicated ids.
SELECT 'stg_routes' AS model, feed_version, route_id AS id, count() AS n
FROM {{ ref('stg_routes') }} GROUP BY feed_version, route_id HAVING n > 1
UNION ALL
SELECT 'stg_stops', feed_version, stop_id, count() AS n
FROM {{ ref('stg_stops') }} GROUP BY feed_version, stop_id HAVING n > 1
UNION ALL
SELECT 'stg_trips', feed_version, trip_id, count() AS n
FROM {{ ref('stg_trips') }} GROUP BY feed_version, trip_id HAVING n > 1
UNION ALL
SELECT 'stg_stop_times', feed_version, concat(trip_id, '#', toString(stop_sequence)), count() AS n
FROM {{ ref('stg_stop_times') }} GROUP BY feed_version, trip_id, stop_sequence HAVING n > 1
