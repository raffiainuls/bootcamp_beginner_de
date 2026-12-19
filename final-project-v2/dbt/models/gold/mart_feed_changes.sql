-- Grain: one row per route or stop that differs between the two newest feed versions.
-- Empty while only one feed version has been loaded.
WITH versions AS (
    SELECT
        anyIf(feed_version, version_rank = 1) AS new_version,
        anyIf(feed_version, version_rank = 2) AS old_version,
        countIf(version_rank <= 2) AS version_count
    FROM {{ ref('stg_feed_versions') }}
),

new_routes AS (
    SELECT route_id, route_long_name, service_type
    FROM {{ ref('stg_routes') }}
    WHERE feed_version = (SELECT new_version FROM versions)
),

old_routes AS (
    SELECT route_id, route_long_name, service_type
    FROM {{ ref('stg_routes') }}
    WHERE feed_version = (SELECT old_version FROM versions)
),

new_stops AS (
    SELECT stop_id, stop_name, round(lat, 5) AS lat, round(lon, 5) AS lon
    FROM {{ ref('stg_stops') }}
    WHERE feed_version = (SELECT new_version FROM versions)
),

old_stops AS (
    SELECT stop_id, stop_name, round(lat, 5) AS lat, round(lon, 5) AS lon
    FROM {{ ref('stg_stops') }}
    WHERE feed_version = (SELECT old_version FROM versions)
),

-- In a FULL JOIN a missing side gets empty strings, so an empty id means "not in that version".
route_changes AS (
    SELECT
        'Rute' AS object_type,
        if(n.route_id != '', n.route_id, o.route_id) AS object_id,
        if(n.route_id != '', n.route_long_name, o.route_long_name) AS object_name,
        multiIf(o.route_id = '', 'Ditambah', n.route_id = '', 'Dihapus', 'Berubah') AS change_type,
        multiIf(
            o.route_id = '' OR n.route_id = '', '',
            n.route_long_name != o.route_long_name, concat('Nama: ', o.route_long_name, ' -> ', n.route_long_name),
            concat('Jenis layanan: ', o.service_type, ' -> ', n.service_type)
        ) AS detail
    FROM new_routes AS n
    FULL OUTER JOIN old_routes AS o ON o.route_id = n.route_id
    WHERE o.route_id = ''
       OR n.route_id = ''
       OR n.route_long_name != o.route_long_name
       OR n.service_type != o.service_type
),

stop_changes AS (
    SELECT
        'Halte' AS object_type,
        if(n.stop_id != '', n.stop_id, o.stop_id) AS object_id,
        if(n.stop_id != '', n.stop_name, o.stop_name) AS object_name,
        multiIf(o.stop_id = '', 'Ditambah', n.stop_id = '', 'Dihapus', 'Berubah') AS change_type,
        multiIf(
            o.stop_id = '' OR n.stop_id = '', '',
            n.stop_name != o.stop_name, concat('Nama: ', o.stop_name, ' -> ', n.stop_name),
            'Lokasi berpindah'
        ) AS detail
    FROM new_stops AS n
    FULL OUTER JOIN old_stops AS o ON o.stop_id = n.stop_id
    WHERE o.stop_id = ''
       OR n.stop_id = ''
       OR n.stop_name != o.stop_name
       OR n.lat != o.lat
       OR n.lon != o.lon
)

SELECT
    (SELECT old_version FROM versions) AS old_version,
    (SELECT new_version FROM versions) AS new_version,
    c.object_type AS object_type,
    c.object_id AS object_id,
    c.object_name AS object_name,
    c.change_type AS change_type,
    c.detail AS detail
FROM (
    SELECT * FROM route_changes
    UNION ALL
    SELECT * FROM stop_changes
) AS c
WHERE (SELECT version_count FROM versions) = 2
