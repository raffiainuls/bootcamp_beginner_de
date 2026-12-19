-- Error: every reference must point to a row of the SAME feed version.
-- (dbt's built-in relationships test ignores feed_version, so a route deleted in the
--  newest version would still pass because an older version has it.)
SELECT 'stg_trips.route_id' AS reference, t.feed_version, t.route_id AS missing_id
FROM {{ ref('stg_trips') }} AS t
LEFT ANTI JOIN {{ ref('stg_routes') }} AS r
    ON r.feed_version = t.feed_version AND r.route_id = t.route_id
UNION ALL
SELECT 'stg_trips.service_id', t.feed_version, t.service_id
FROM {{ ref('stg_trips') }} AS t
LEFT ANTI JOIN {{ ref('stg_calendar') }} AS c
    ON c.feed_version = t.feed_version AND c.service_id = t.service_id
UNION ALL
SELECT 'stg_stop_times.trip_id', st.feed_version, st.trip_id
FROM {{ ref('stg_stop_times') }} AS st
LEFT ANTI JOIN {{ ref('stg_trips') }} AS t
    ON t.feed_version = st.feed_version AND t.trip_id = st.trip_id
UNION ALL
SELECT 'stg_stop_times.stop_id', st.feed_version, st.stop_id
FROM {{ ref('stg_stop_times') }} AS st
LEFT ANTI JOIN {{ ref('stg_stops') }} AS s
    ON s.feed_version = st.feed_version AND s.stop_id = st.stop_id
UNION ALL
SELECT 'stg_frequencies.trip_id', f.feed_version, f.trip_id
FROM {{ ref('stg_frequencies') }} AS f
LEFT ANTI JOIN {{ ref('stg_trips') }} AS t
    ON t.feed_version = f.feed_version AND t.trip_id = f.trip_id
