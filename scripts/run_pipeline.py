
import csv
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from src.utils.logger import get_logger
from src.utils.data_quality import run_data_quality_checks

PIPELINE_NAME = "nyc_taxi_pipeline"

logger = get_logger("master_pipeline")

load_dotenv(PROJECT_ROOT / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")


def create_pipeline_run(engine):
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                INSERT INTO metadata.pipeline_runs (
                    pipeline_name,
                    run_status,
                    ingestion_status,
                    analytics_status,
                    exported_rows
                )
                VALUES (
                    :pipeline_name,
                    'RUNNING',
                    'PENDING',
                    'PENDING',
                    0
                )
                RETURNING run_id
            """),
            {"pipeline_name": PIPELINE_NAME}
        )
        return result.scalar_one()


def update_pipeline_run(
    engine,
    run_id,
    run_status,
    ingestion_status,
    analytics_status,
    exported_rows,
    error_message=None
):
    with engine.begin() as connection:
        connection.execute(
            text("""
                UPDATE metadata.pipeline_runs
                SET
                    completed_at = CURRENT_TIMESTAMP,
                    run_status = :run_status,
                    ingestion_status = :ingestion_status,
                    analytics_status = :analytics_status,
                    exported_rows = :exported_rows,
                    error_message = :error_message
                WHERE run_id = :run_id
            """),
            {
                "run_id": run_id,
                "run_status": run_status,
                "ingestion_status": ingestion_status,
                "analytics_status": analytics_status,
                "exported_rows": exported_rows,
                "error_message": error_message
            }
        )


def run_step(step_name, module_name):
    logger.info("Starting step: %s", step_name)

    subprocess.run(
        [sys.executable, "-m", module_name],
        cwd=PROJECT_ROOT,
        check=True
    )

    logger.info("Completed step: %s", step_name)


def count_exported_rows():
    output_dir = PROJECT_ROOT / "data" / "processed"
    filenames = [
        "hourly_demand.csv",
        "weekday_demand.csv",
        "weekday_weekend_revenue.csv"
    ]

    total_rows = 0

    for filename in filenames:
        file_path = output_dir / filename

        with file_path.open("r", encoding="utf-8", newline="") as file:
            total_rows += sum(1 for _ in csv.reader(file)) - 1

    return total_rows


def run_pipeline():
    logger.info("=" * 50)
    logger.info("NYC TAXI DATA ENGINEERING PIPELINE STARTED")
    logger.info("=" * 50)

    engine = create_engine(DATABASE_URL)
    run_id = None
    ingestion_status = "PENDING"
    analytics_status = "PENDING"
    exported_rows = 0

    try:
        run_id = create_pipeline_run(engine)
        logger.info("Pipeline run created with run_id: %s", run_id)

        try:
            run_step(
                "Multi-month Parquet ingestion",
                "src.database.loader"
            )
            ingestion_status = "SUCCESS"
        except Exception:
            ingestion_status = "FAILED"
            raise

        try:
            run_step(
                "Staging and analytics transformations",
                "src.transformation.refresh"
            )

            run_step(
                "Analytics export and validation",
                "src.database.analytics"
            )

            analytics_status = "SUCCESS"
        except Exception:
            analytics_status = "FAILED"
            raise

        logger.info("Starting automated data-quality checks")
        run_data_quality_checks(run_id)
        logger.info("Automated data-quality checks completed")

        exported_rows = count_exported_rows()

        update_pipeline_run(
            engine,
            run_id,
            "SUCCESS",
            ingestion_status,
            analytics_status,
            exported_rows
        )

        logger.info("Exported rows recorded: %s", exported_rows)
        logger.info("Pipeline run %s completed successfully", run_id)

        logger.info("=" * 50)
        logger.info("MASTER PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 50)

    except Exception as error:
        logger.exception("MASTER PIPELINE FAILED")

        if run_id is not None:
            update_pipeline_run(
                engine,
                run_id,
                "FAILED",
                ingestion_status,
                analytics_status,
                exported_rows,
                str(error)
            )

        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    run_pipeline()
