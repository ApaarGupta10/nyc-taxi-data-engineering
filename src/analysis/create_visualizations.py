
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

OUTPUT_DIR = "reports/figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")

def load_data():
    queries = {
        "hourly": "SELECT * FROM analytics.v_hourly_demand ORDER BY pickup_hour",
        "weekday": "SELECT * FROM analytics.v_weekday_demand ORDER BY day_number",
        "revenue": "SELECT * FROM analytics.v_weekday_weekend_revenue ORDER BY pickup_hour"
    }

    return {
        name: pd.read_sql(query, engine)
        for name, query in queries.items()
    }

def plot_hourly_demand(df):
    plt.figure(figsize=(12, 6))
    sns.barplot(data=df, x="pickup_hour", y="total_trips")
    plt.title("NYC Taxi Trip Demand by Hour | Q1 2024")
    plt.xlabel("Pickup Hour")
    plt.ylabel("Total Trips")
    plt.xticks(range(24))
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/hourly_demand.png", dpi=300)
    plt.show()
    plt.close()

def plot_weekday_demand(df):
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x="day_name", y="total_trips")
    plt.title("NYC Taxi Trip Demand by Weekday | Q1 2024")
    plt.xlabel("Day of Week")
    plt.ylabel("Total Trips")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/weekday_demand.png", dpi=300)
    plt.show()
    plt.close()

def plot_revenue_comparison(df):
    plt.figure(figsize=(12, 6))
    sns.lineplot(
        data=df,
        x="pickup_hour",
        y="avg_revenue_per_trip",
        hue="day_category",
        marker="o"
    )
    plt.title("Average Revenue per Trip: Weekday vs Weekend | Q1 2024")
    plt.xlabel("Pickup Hour")
    plt.ylabel("Average Revenue per Trip")
    plt.xticks(range(24))
    plt.legend(title="Day Category")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/weekday_weekend_revenue.png", dpi=300)
    plt.show()
    plt.close()

def main():
    datasets = load_data()

    plot_hourly_demand(datasets["hourly"])
    plot_weekday_demand(datasets["weekday"])
    plot_revenue_comparison(datasets["revenue"])

    print("\nAll three visualizations created successfully!")
    print(f"Charts saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
