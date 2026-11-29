
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise ValueError("DATABASE_URL not found. Check your .env file.")

engine = create_engine(database_url)

views = [
    "analytics.v_hourly_demand",
    "analytics.v_weekday_demand",
    "analytics.v_weekday_weekend_revenue"
]

try:
    with engine.connect() as connection:
        print("PostgreSQL connection successful!\n")

        for view in views:
            query = text(f"SELECT COUNT(*) FROM {view}")
            row_count = connection.execute(query).scalar()
            print(f"{view}: {row_count} rows")

    print("\nAll analytical views are accessible!")

except Exception as error:
    print("Database connection failed:")
    print(error)

finally:
    engine.dispose()
