-- Error: a frequency period needs a positive headway and must end after it starts.
SELECT feed_version, trip_id, start_sec, end_sec, headway_secs
FROM {{ ref('stg_frequencies') }}
WHERE headway_secs = 0
   OR start_sec IS NULL
   OR end_sec IS NULL
   OR end_sec <= start_sec
