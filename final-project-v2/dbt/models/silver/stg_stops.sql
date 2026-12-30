-- Platforms (location_type 0) point to their station through parent_station.
-- station_* columns give the station a stop belongs to, or the stop itself when it has no station.
WITH stops AS (
    SELECT
        feed_version,
        trim(stop_id) AS stop_id,
        trim(stop_name) AS stop_name,
        toFloat64OrNull(trim(stop_lat)) AS lat,
        toFloat64OrNull(trim(stop_lon)) AS lon,
        -- An empty location_type means 0 (a normal stop) in the GTFS specification.
        toUInt8OrZero(trim(location_type)) AS location_type,
        nullIf(trim(parent_station), '') AS parent_station,
        toUInt8OrZero(trim(wheelchair_boarding)) AS wheelchair_boarding
    FROM {{ source('bronze', 'raw_stops') }}
    WHERE trim(stop_id) != ''
)

SELECT
    s.feed_version AS feed_version,
    s.stop_id AS stop_id,
    s.stop_name AS stop_name,
    s.lat AS lat,
    s.lon AS lon,
    s.location_type AS location_type,
    s.parent_station AS parent_station,
    s.wheelchair_boarding AS wheelchair_boarding,
    coalesce(s.parent_station, s.stop_id) AS station_id,
    if(s.parent_station IS NULL, s.stop_name, p.stop_name) AS station_name,
    if(s.parent_station IS NULL, s.lat, p.lat) AS station_lat,
    if(s.parent_station IS NULL, s.lon, p.lon) AS station_lon
FROM stops AS s
LEFT JOIN stops AS p
    ON p.feed_version = s.feed_version
   AND p.stop_id = s.parent_station
