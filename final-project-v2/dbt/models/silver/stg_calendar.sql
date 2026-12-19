SELECT
    feed_version,
    trim(service_id) AS service_id,
    toUInt8(trim(monday) = '1') AS monday,
    toUInt8(trim(tuesday) = '1') AS tuesday,
    toUInt8(trim(wednesday) = '1') AS wednesday,
    toUInt8(trim(thursday) = '1') AS thursday,
    toUInt8(trim(friday) = '1') AS friday,
    toUInt8(trim(saturday) = '1') AS saturday,
    toUInt8(trim(sunday) = '1') AS sunday,
    toDate(parseDateTimeOrNull(trim(start_date), '%Y%m%d')) AS start_date,
    toDate(parseDateTimeOrNull(trim(end_date), '%Y%m%d')) AS end_date,
    multiIf(
        monday + tuesday + wednesday + thursday + friday + saturday + sunday = 7, 'Setiap hari',
        monday + tuesday + wednesday + thursday + friday = 5 AND saturday + sunday = 0, 'Hari kerja',
        monday + tuesday + wednesday + thursday + friday = 0 AND saturday + sunday = 2, 'Akhir pekan',
        monday + tuesday + wednesday + thursday + friday + saturday = 0 AND sunday = 1, 'Minggu',
        monday + tuesday + wednesday + thursday + friday + saturday = 6 AND sunday = 0, 'Senin-Sabtu',
        'Lainnya'
    ) AS day_pattern,
    toUInt8(today() BETWEEN start_date AND end_date) AS is_active
FROM {{ source('bronze', 'raw_calendar') }}
WHERE trim(service_id) != ''
