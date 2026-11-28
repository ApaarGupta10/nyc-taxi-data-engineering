
from pathlib import Path
import os
import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")

EXPECTED_MONTHLY_ROWS = {
    "yellow_tripdata_2024-01.parquet": 2964624,
    "yellow_tripdata_2024-02.parquet": 3007526,
}

@pytest.fixture(scope="session")
def engine():
    if not DATABASE_URL:
        pytest.fail("DATABASE_URL is missing from .env")
    db_engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    try:
        with db_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        yield db_engine
    finally:
        db_engine.dispose()

def test_database_connection(engine):
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()
    assert result == "nyc_taxi_db"

def test_required_tables_exist(engine):
    required_tables = [
        ("raw", "yellow_taxi_trips"),
        ("staging", "yellow_taxi_trips"),
        ("analytics", "yellow_taxi_trips"),
        ("metadata", "pipeline_runs"),
        ("metadata", "data_quality_results"),
    ]
    with engine.connect() as connection:
        for schema_name, table_name in required_tables:
            result = connection.execute(
                text("""
                    SELECT EXISTS (
                        SELECT 1
                        FROM information_schema.tables
                        WHERE table_schema = :schema_name
                        AND table_name = :table_name
                    )
                """),
                {
                    "schema_name": schema_name,
                    "table_name": table_name,
                }
            ).scalar_one()
            assert result, f"Missing table: {schema_name}.{table_name}"

def test_raw_monthly_record_counts(engine):
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT source_file, COUNT(*)
                FROM raw.yellow_taxi_trips
                GROUP BY source_file
            """)
        ).all()
    actual_counts = dict(result)
    for source_file, expected_count in EXPECTED_MONTHLY_ROWS.items():
        assert actual_counts.get(source_file) == expected_count

def test_analytics_monthly_record_counts(engine):
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT source_file,
                       COUNT(*) AS total_rows,
                       COUNT(*) FILTER (
                           WHERE eligible_for_trip_analytics
                       ) AS eligible_rows
                FROM analytics.yellow_taxi_trips
                GROUP BY source_file
            """)
        ).all()
    actual_counts = {
        row.source_file: (row.total_rows, row.eligible_rows)
        for row in result
    }
    expected = {
        "yellow_tripdata_2024-01.parquet": (2964624, 2964550),
        "yellow_tripdata_2024-02.parquet": (3007526, 3007504),
    }
    assert actual_counts == expected

def test_latest_pipeline_run_successful(engine):
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT run_status, ingestion_status,
                       analytics_status, exported_rows
                FROM metadata.pipeline_runs
                ORDER BY run_id DESC
                LIMIT 1
            """)
        ).first()
    assert result is not None
    assert result.run_status == "SUCCESS"
    assert result.ingestion_status == "SUCCESS"
    assert result.analytics_status == "SUCCESS"
    assert result.exported_rows == 79

def test_csv_exports_exist():
    output_dir = PROJECT_ROOT / "data" / "processed"
    expected_files = [
        "hourly_demand.csv",
        "weekday_demand.csv",
        "weekday_weekend_revenue.csv",
    ]
    for filename in expected_files:
        assert (output_dir / filename).is_file(), (
            f"Missing export: {filename}"
        )
