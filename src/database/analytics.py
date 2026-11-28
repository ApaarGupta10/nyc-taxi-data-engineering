
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

from src.utils.logger import get_logger
from src.utils.validate_exports import validate_exports

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(PROJECT_ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)
logger = get_logger("analytics")

ANALYTICS_VIEWS = {
    "hourly_demand": "analytics.v_hourly_demand",
    "weekday_demand": "analytics.v_weekday_demand",
    "weekday_weekend_revenue": "analytics.v_weekday_weekend_revenue",
}


def export_analytics():
    logger.info("Starting analytics export")

    try:
        with engine.connect() as connection:
            for report_name, view_name in ANALYTICS_VIEWS.items():
                logger.info("Exporting %s", report_name)

                query = text(f"SELECT * FROM {view_name}")
                df = pd.read_sql(query, connection)

                output_file = OUTPUT_DIR / f"{report_name}.csv"
                df.to_csv(output_file, index=False)

                logger.info(
                    "Exported %s successfully: %s rows",
                    report_name,
                    len(df)
                )

        logger.info("Starting CSV validation")
        validate_exports()
        logger.info("CSV validation completed successfully")

        logger.info("All analytics exports completed successfully")

    except Exception:
        logger.exception("Analytics pipeline failed")
        raise

    finally:
        engine.dispose()



if __name__ == "__main__":
    export_analytics()
