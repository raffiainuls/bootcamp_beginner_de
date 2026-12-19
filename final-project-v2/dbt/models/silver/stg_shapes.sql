SELECT
    feed_version,
    trim(shape_id) AS shape_id,
    toUInt32(trim(shape_pt_sequence)) AS point_sequence,
    toFloat64(trim(shape_pt_lat)) AS lat,
    toFloat64(trim(shape_pt_lon)) AS lon
FROM {{ source('bronze', 'raw_shapes') }}
WHERE trim(shape_id) != ''
