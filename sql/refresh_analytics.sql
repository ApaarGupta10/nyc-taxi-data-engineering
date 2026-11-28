
ROLLBACK;
BEGIN;
DELETE FROM analytics.yellow_taxi_trips;
INSERT INTO analytics.yellow_taxi_trips (
    vendor_id,
    pickup_datetime,
    dropoff_datetime,
    passenger_count,
    trip_distance,
    rate_code_id,
    store_and_fwd_flag,
    pickup_location_id,
    dropoff_location_id,
    payment_type,
    fare_amount,
    extra,
    mta_tax,
    tip_amount,
    tolls_amount,
    improvement_surcharge,
    total_amount,
    congestion_surcharge,
    airport_fee,
    source_file,
    missing_passenger_count,
    invalid_duration,
    zero_distance,
    negative_distance,
    negative_fare,
    negative_total,
    eligible_for_trip_analytics
)
SELECT
    vendor_id,
    pickup_datetime,
    dropoff_datetime,
    passenger_count,
    trip_distance,
    rate_code_id,
    store_and_fwd_flag,
    pickup_location_id,
    dropoff_location_id,
    payment_type,
    fare_amount,
    extra,
    mta_tax,
    tip_amount,
    tolls_amount,
    improvement_surcharge,
    total_amount,
    congestion_surcharge,
    airport_fee,
    source_file,
    passenger_count IS NULL,
    NOT is_valid_duration,
    trip_distance = 0,
    trip_distance < 0,
    fare_amount < 0,
    total_amount < 0,
    is_source_month_pickup AND is_valid_duration AND is_valid_distance
FROM staging.yellow_taxi_trips;
COMMIT;
ANALYZE analytics.yellow_taxi_trips;
