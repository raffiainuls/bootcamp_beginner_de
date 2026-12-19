-- Error: every stop must have coordinates inside a box around Jabodetabek.
SELECT feed_version, stop_id, stop_name, lat, lon
FROM {{ ref('stg_stops') }}
WHERE lat IS NULL
   OR lon IS NULL
   OR NOT (lat BETWEEN -6.8 AND -5.9 AND lon BETWEEN 106.3 AND 107.4)
