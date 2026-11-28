
from pathlib import Path
import pyarrow.parquet as pq

FILE_PATH = Path(
    "data/raw/yellow_taxi/yellow_tripdata_2024-01.parquet"
)

if not FILE_PATH.exists():
    raise FileNotFoundError(FILE_PATH)

parquet = pq.ParquetFile(FILE_PATH)

print("\n========== DATASET SUMMARY ==========")
print("Rows:", parquet.metadata.num_rows)
print("Columns:", parquet.metadata.num_columns)
print("Row groups:", parquet.num_row_groups)

print(
    "File size:",
    round(FILE_PATH.stat().st_size / (1024 * 1024), 2),
    "MB"
)

print("\n========== COLUMN NAMES ==========")

for column in parquet.schema.names:
    print(column)

print("\n========== PARQUET SCHEMA ==========")
print(parquet.schema)
