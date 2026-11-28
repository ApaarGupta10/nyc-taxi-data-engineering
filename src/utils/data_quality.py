
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from src.utils.logger import get_logger

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")

logger = get_logger("data_quality")

TABLE = "analytics.yellow_taxi_trips"

CHECKS = [
    {
        "rule_name": "missing_passenger_count",
        "flag_column": "missing_passenger_count",
        "threshold_percentage": 5.00
    },
    {
        "rule_name": "invalid_trip_duration",
        "flag_column": "invalid_duration",
        "threshold_percentage": 0.01
    },
    {
        "rule_name": "negative_fare",
        "flag_column": "negative_fare",
        "threshold_percentage": 1.50
    },
    {
        "rule_name": "negative_total",
        "flag_column": "negative_total",
        "threshold_percentage": 1.50
    },
    {
        "rule_name": "zero_trip_distance",
        "flag_column": "zero_distance",
        "threshold_percentage": 2.50
    },
    {
        "rule_name": "negative_trip_distance",
        "flag_column": "negative_distance",
        "threshold_percentage": 0.01
    }
]


def run_data_quality_checks(run_id):
    engine = create_engine(DATABASE_URL)

    try:
        with engine.begin() as connection:
            records_checked = connection.execute(
                text(f"SELECT COUNT(*) FROM {TABLE}")
            ).scalar_one()

            for check in CHECKS:
                rule = connection.execute(
                    text("""
                        SELECT rule_id, severity, treatment
                        FROM metadata.data_quality_rules
                        WHERE rule_name = :rule_name
                    """),
                    {"rule_name": check["rule_name"]}
                ).mappings().first()

                if rule is None:
                    raise ValueError(
                        f"Data-quality rule not found: {check['rule_name']}"
                    )

                failed_records = connection.execute(
                    text(
                        f"SELECT COUNT(*) FROM {TABLE} "
                        f"WHERE {check['flag_column']} = TRUE"
                    )
                ).scalar_one()

                actual_percentage = (
                    (failed_records / records_checked) * 100
                    if records_checked > 0 else 0.0
                )

                threshold_percentage = check["threshold_percentage"]
                threshold_exceeded = (
                    actual_percentage > threshold_percentage
                )

                check_status = (
                    "PASS" if failed_records == 0 else "FAIL"
                )

                details = (
                    f"Severity: {rule['severity']}; "
                    f"Treatment: {rule['treatment']}; "
                    f"Rule: {check['rule_name']}; "
                    f"Scope: all records in {TABLE}; "
                    f"Threshold: {threshold_percentage:.4f}%; "
                    f"Actual: {actual_percentage:.4f}%"
                )

                connection.execute(
                    text("""
                        INSERT INTO metadata.data_quality_results (
                            run_id,
                            rule_id,
                            records_checked,
                            failed_records,
                            check_status,
                            details,
                            threshold_percentage,
                            actual_percentage,
                            threshold_exceeded
                        )
                        VALUES (
                            :run_id,
                            :rule_id,
                            :records_checked,
                            :failed_records,
                            :check_status,
                            :details,
                            :threshold_percentage,
                            :actual_percentage,
                            :threshold_exceeded
                        )
                    """),
                    {
                        "run_id": run_id,
                        "rule_id": rule["rule_id"],
                        "records_checked": records_checked,
                        "failed_records": failed_records,
                        "check_status": check_status,
                        "details": details,
                        "threshold_percentage": threshold_percentage,
                        "actual_percentage": round(actual_percentage, 4),
                        "threshold_exceeded": threshold_exceeded
                    }
                )

                logger.info(
                    "%s | %s | Failed: %s/%s | Actual: %.4f%% | "
                    "Threshold: %.4f%%",
                    check_status,
                    check["rule_name"],
                    failed_records,
                    records_checked,
                    actual_percentage,
                    threshold_percentage
                )

                if threshold_exceeded:
                    logger.warning(
                        "QUALITY THRESHOLD EXCEEDED: %s | "
                        "Actual: %.4f%% | Threshold: %.4f%% | "
                        "Pipeline will continue",
                        check["rule_name"],
                        actual_percentage,
                        threshold_percentage
                    )

        logger.info(
            "All data-quality checks and threshold evaluations completed"
        )

    finally:
        engine.dispose()
