
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from the .env file")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

def execute_sql_file(filename):
    sql_path = PROJECT_ROOT / "sql" / filename

    if not sql_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_path}")

    sql_script = sql_path.read_text(encoding="utf-8")

    if not sql_script.strip():
        raise ValueError(f"SQL file is empty: {sql_path}")

    with engine.begin() as connection:
        connection.exec_driver_sql(sql_script)

    print(f"SUCCESS: {filename} executed")

def refresh_all():
    print("Starting database transformations...")
    execute_sql_file("refresh_staging.sql")
    execute_sql_file("refresh_analytics.sql")
    print("All database transformations completed successfully.")

if __name__ == "__main__":
    refresh_all()
