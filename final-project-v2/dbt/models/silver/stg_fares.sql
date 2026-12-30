-- Fare per route: fare_rules says which fare a route uses, fare_attributes holds the price.
SELECT
    r.feed_version AS feed_version,
    trim(r.route_id) AS route_id,
    trim(r.fare_id) AS fare_id,
    toUInt32OrNull(trim(a.price)) AS fare_idr,
    trim(a.currency_type) AS currency
FROM {{ source('bronze', 'raw_fare_rules') }} AS r
INNER JOIN {{ source('bronze', 'raw_fare_attributes') }} AS a
    ON a.feed_version = r.feed_version
   AND trim(a.fare_id) = trim(r.fare_id)
WHERE trim(r.route_id) != ''
