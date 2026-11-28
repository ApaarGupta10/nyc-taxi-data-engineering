
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

EXPECTED_EXPORTS = {
    "hourly_demand.csv": {
        "rows": 24,
        "columns": [
            "pickup_hour",
            "total_trips",
            "avg_trip_distance",
            "avg_total_amount"
        ]
    },
    "weekday_demand.csv": {
        "rows": 7,
        "columns": [
            "day_number",
            "day_name",
            "total_trips",
            "avg_trip_distance",
            "avg_total_amount"
        ]
    },
    "weekday_weekend_revenue.csv": {
        "rows": 48,
        "columns": [
            "day_category",
            "pickup_hour",
            "avg_trips_per_day",
            "avg_revenue_per_day",
            "avg_revenue_per_trip"
        ]
    }
}


def validate_exports():
    all_valid = True

    for filename, expected in EXPECTED_EXPORTS.items():
        file_path = OUTPUT_DIR / filename

        if not file_path.exists():
            print(f"FAIL: {filename} does not exist")
            all_valid = False
            continue

        try:
            df = pd.read_csv(file_path)

            if len(df) != expected["rows"]:
                print(
                    f"FAIL: {filename} expected "
                    f"{expected['rows']} rows, found {len(df)}"
                )
                all_valid = False
                continue

            if list(df.columns) != expected["columns"]:
                print(f"FAIL: {filename} has unexpected columns")
                print(f"Found: {list(df.columns)}")
                all_valid = False
                continue

            if df.empty:
                print(f"FAIL: {filename} is empty")
                all_valid = False
                continue

            print(
                f"PASS: {filename} "
                f"({len(df)} rows, {len(df.columns)} columns)"
            )

        except Exception as error:
            print(f"FAIL: {filename} - {error}")
            all_valid = False

    if not all_valid:
        raise SystemExit("Export validation failed")

    print("\nAll export validations passed!")


if __name__ == "__main__":
    validate_exports()
