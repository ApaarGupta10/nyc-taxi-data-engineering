
from pathlib import Path
import pyarrow.parquet as pq

from src.database.connection import get_connection

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "yellow_taxi"

BATCH_SIZE = 25_000

COLUMN_MAPPING = {
    "VendorID": "vendor_id",
    "tpep_pickup_datetime": "pickup_datetime",
    "tpep_dropoff_datetime": "dropoff_datetime",
    "passenger_count": "passenger_count",
    "trip_distance": "trip_distance",
    "RatecodeID": "rate_code_id",
    "store_and_fwd_flag": "store_and_fwd_flag",
    "PULocationID": "pickup_location_id",
    "DOLocationID": "dropoff_location_id",
    "payment_type": "payment_type",
    "fare_amount": "fare_amount",
    "extra": "extra",
    "mta_tax": "mta_tax",
    "tip_amount": "tip_amount",
    "tolls_amount": "tolls_amount",
    "improvement_surcharge": "improvement_surcharge",
    "total_amount": "total_amount",
    "congestion_surcharge": "congestion_surcharge",
    "Airport_fee": "airport_fee",
}

COPY_SQL = """
COPY raw.yellow_taxi_trips (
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
    source_file
)
FROM STDIN
"""


def load_file(data_file):
    if not data_file.exists():
        raise FileNotFoundError(data_file)

    source_file = data_file.name
    parquet = pq.ParquetFile(data_file)
    expected_rows = parquet.metadata.num_rows
    loaded_rows = 0

    source_columns = set(parquet.schema.names)
    missing_columns = set(COLUMN_MAPPING) - source_columns

    if missing_columns:
        raise ValueError(
            f"Missing Parquet columns in {source_file}: {missing_columns}"
        )

    print(f"\nSource file: {source_file}")
    print(f"Expected rows: {expected_rows:,}")
    print(f"Batch size: {BATCH_SIZE:,}")

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute(
                    "SELECT pg_advisory_xact_lock(hashtext(%s))",
                    (source_file,)
                )

                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM metadata.load_history
                    WHERE source_file = %s
                    AND load_status = 'SUCCESS'
                    """,
                    (source_file,)
                )

                if cur.fetchone()[0] > 0:
                    print(
                        f"SKIPPED: {source_file} already loaded successfully."
                    )
                    return "SKIPPED"

                cur.execute(
                    """
                    SELECT EXISTS (
                        SELECT 1
                        FROM raw.yellow_taxi_trips
                        WHERE source_file = %s
                    )
                    """,
                    (source_file,)
                )

                if cur.fetchone()[0]:
                    raise RuntimeError(
                        f"Rows for {source_file} already exist in raw table. "
                        "Inspect the data before retrying."
                    )

                cur.execute(
                    """
                    INSERT INTO metadata.load_history (
                        source_file,
                        load_status
                    )
                    VALUES (%s, 'RUNNING')
                    RETURNING load_id
                    """,
                    (source_file,)
                )

                load_id = cur.fetchone()[0]
                print(f"Load ID: {load_id}")

                for batch_number, batch in enumerate(
                    parquet.iter_batches(
                        batch_size=BATCH_SIZE,
                        columns=list(COLUMN_MAPPING)
                    ),
                    start=1
                ):
                    batch_rows = batch.to_pylist()

                    with cur.copy(COPY_SQL) as copy:
                        for record in batch_rows:
                            values = tuple(
                                record[source]
                                for source in COLUMN_MAPPING
                            )
                            copy.write_row(values + (source_file,))

                    loaded_rows += len(batch_rows)

                    print(
                        f"Batch {batch_number}: "
                        f"{loaded_rows:,}/{expected_rows:,} rows loaded"
                    )

                if loaded_rows != expected_rows:
                    raise RuntimeError(
                        f"Row count mismatch for {source_file}: "
                        f"expected {expected_rows:,}, "
                        f"loaded {loaded_rows:,}"
                    )

                cur.execute(
                    """
                    UPDATE metadata.load_history
                    SET completed_at = CURRENT_TIMESTAMP,
                        rows_loaded = %s,
                        load_status = 'SUCCESS'
                    WHERE load_id = %s
                    """,
                    (loaded_rows, load_id)
                )

        print(f"SUCCESS: {source_file}")
        print(f"Rows loaded: {loaded_rows:,}")

        return "SUCCESS"

    except Exception as error:
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO metadata.load_history (
                            source_file,
                            completed_at,
                            rows_loaded,
                            load_status,
                            error_message
                        )
                        VALUES (
                            %s,
                            CURRENT_TIMESTAMP,
                            0,
                            'FAILED',
                            %s
                        )
                        """,
                        (source_file, str(error)[:4000])
                    )
        except Exception as log_error:
            print("Could not record failure:", log_error)

        raise


def load_all_months():
    if not RAW_DIR.exists():
        raise FileNotFoundError(
            f"Raw data directory does not exist: {RAW_DIR}"
        )

    data_files = sorted(
        RAW_DIR.glob("yellow_tripdata_*.parquet")
    )

    if not data_files:
        raise FileNotFoundError(
            f"No monthly Parquet files found in {RAW_DIR}"
        )

    print("=" * 60)
    print("NYC TAXI MULTI-MONTH INGESTION")
    print("=" * 60)
    print(f"Monthly files discovered: {len(data_files)}")

    successful = 0
    skipped = 0

    for data_file in data_files:
        result = load_file(data_file)

        if result == "SUCCESS":
            successful += 1
        elif result == "SKIPPED":
            skipped += 1

    print("\n" + "=" * 60)
    print("INGESTION SUMMARY")
    print("=" * 60)
    print(f"Files discovered: {len(data_files)}")
    print(f"Files loaded: {successful}")
    print(f"Files skipped: {skipped}")
    print("Multi-month ingestion completed successfully.")


if __name__ == "__main__":
    load_all_months()
