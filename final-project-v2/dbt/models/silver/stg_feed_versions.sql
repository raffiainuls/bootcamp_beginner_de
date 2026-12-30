-- One row per loaded feed version. version_rank = 1 is the newest version.
SELECT
    feed_version,
    sha256,
    downloaded_at,
    feed_published_at,
    file_size_bytes,
    files_loaded,
    row_number() OVER (ORDER BY downloaded_at DESC) AS version_rank
FROM {{ source('bronze', 'raw_feed_versions') }}
