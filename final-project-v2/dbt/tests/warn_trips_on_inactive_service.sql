-- Warning: trips whose service period does not include today are left out of the departure counts.
{{ config(severity = 'warn') }}
SELECT t.feed_version, t.trip_id, t.service_id, c.start_date, c.end_date
FROM {{ ref('stg_trips') }} AS t
INNER JOIN {{ ref('stg_calendar') }} AS c
    ON c.feed_version = t.feed_version
   AND c.service_id = t.service_id
WHERE t.feed_version IN {{ latest_feed_version() }}
  AND c.is_active = 0
