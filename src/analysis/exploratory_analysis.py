
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

def load_analytics_data():
    queries = {
        "hourly_demand": "SELECT * FROM analytics.v_hourly_demand ORDER BY 1",
        "weekday_demand": "SELECT * FROM analytics.v_weekday_demand ORDER BY 1",
        "weekday_weekend_revenue": "SELECT * FROM analytics.v_weekday_weekend_revenue ORDER BY 1"
    }

    datasets = {}

    for name, query in queries.items():
        datasets[name] = pd.read_sql(query, engine)
        print(f"\n{name.upper()}")
        print(f"Rows: {len(datasets[name])}")
        print(f"Columns: {list(datasets[name].columns)}")
        print(datasets[name].head())

    return datasets

def main():
    datasets = load_analytics_data()

    print("\nDATASET SUMMARY")
    for name, df in datasets.items():
        print(f"\n{name}")
        print(df.info())

    print("\nAll analytical datasets loaded successfully!")

if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
