
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

def main():
    hourly = pd.read_sql(
        "SELECT * FROM analytics.v_hourly_demand ORDER BY pickup_hour",
        engine
    )

    weekday = pd.read_sql(
        "SELECT * FROM analytics.v_weekday_demand ORDER BY day_number",
        engine
    )

    revenue = pd.read_sql(
        "SELECT * FROM analytics.v_weekday_weekend_revenue",
        engine
    )

    peak_hour = hourly.loc[hourly["total_trips"].idxmax()]
    lowest_hour = hourly.loc[hourly["total_trips"].idxmin()]

    busiest_day = weekday.loc[weekday["total_trips"].idxmax()]
    quietest_day = weekday.loc[weekday["total_trips"].idxmin()]

    weekday_peak = revenue.loc[
        revenue["day_category"] == "Weekday"
    ].sort_values("avg_revenue_per_trip", ascending=False).iloc[0]

    weekend_peak = revenue.loc[
        revenue["day_category"] == "Weekend"
    ].sort_values("avg_revenue_per_trip", ascending=False).iloc[0]

    insights = [
        "NYC TAXI BUSINESS INSIGHTS - Q1 2024",
        "=" * 45,
        f"Peak demand hour: {int(peak_hour['pickup_hour']):02d}:00 "
        f"({int(peak_hour['total_trips']):,} trips)",
        f"Lowest demand hour: {int(lowest_hour['pickup_hour']):02d}:00 "
        f"({int(lowest_hour['total_trips']):,} trips)",
        f"Busiest weekday: {busiest_day['day_name']} "
        f"({int(busiest_day['total_trips']):,} trips)",
        f"Quietest weekday: {quietest_day['day_name']} "
        f"({int(quietest_day['total_trips']):,} trips)",
        f"Highest weekday revenue per trip: "
        f"{int(weekday_peak['pickup_hour']):02d}:00 "
        f"(${weekday_peak['avg_revenue_per_trip']:.2f})",
        f"Highest weekend revenue per trip: "
        f"{int(weekend_peak['pickup_hour']):02d}:00 "
        f"(${weekend_peak['avg_revenue_per_trip']:.2f})",
        "",
        "Note: Revenue refers to recorded trip total amounts,",
        "not operator profit."
    ]

    os.makedirs("reports", exist_ok=True)

    report = "\n".join(insights)

    with open("reports/business_insights.txt", "w", encoding="utf-8") as file:
        file.write(report)

    print(report)
    print("\nReport saved to reports/business_insights.txt")

if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
