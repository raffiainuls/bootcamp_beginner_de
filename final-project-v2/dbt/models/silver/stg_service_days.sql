-- Which active service runs on which kind of day.
-- Monday stands for a working day; Saturday and Sunday are counted separately.
SELECT
    feed_version,
    service_id,
    day_type
FROM {{ ref('stg_calendar') }}
ARRAY JOIN
    ['Hari kerja', 'Sabtu', 'Minggu'] AS day_type,
    [monday, saturday, sunday] AS runs_that_day
WHERE runs_that_day = 1
  AND is_active = 1
