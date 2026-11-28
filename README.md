
# NYC Taxi Trip Data Engineering & Analytics Platform

An end-to-end data engineering and analytics project built using Python, PostgreSQL, SQL, and Pandas to ingest, process, validate, and analyze NYC Yellow Taxi trip data for January, February and March 2024.

The project demonstrates a structured data pipeline with automated ingestion, layered data processing, data quality monitoring, analytical SQL views, CSV exports, execution logging, and automated testing.

---

## 1. Project Overview

The NYC Taxi Trip Data Engineering & Analytics Platform is designed to transform raw NYC Yellow Taxi trip records into structured and analytics-ready datasets.

The project uses monthly Parquet files published by the New York City Taxi and Limousine Commission (TLC). These files contain detailed trip-level information, including pickup and drop-off timestamps, passenger counts, trip distances, payment types, fare amounts, and total trip charges.

The pipeline processes the source data through multiple stages:

1. Extract monthly Parquet files.
2. Load raw records into PostgreSQL.
3. Transform raw records into a staging layer.
4. Apply data quality flags and validation rules.
5. Populate an analytics-ready database table.
6. Generate analytical SQL views.
7. Export analytical results into CSV files.
8. Validate exported datasets.
9. Execute automated data quality checks.
10. Record pipeline execution status and logs.

The final outputs are structured datasets that can be used for further analysis and visualization in Power BI.

## 2. Business Problem

Transportation datasets often contain millions of records collected across different periods, with inconsistent, missing, or invalid values.

Working directly with raw data makes analytical reporting difficult because:

- Source files may contain millions of records.
- Data can contain missing passenger counts.
- Pickup and drop-off timestamps may be invalid.
- Trip distances and monetary values may contain unusual or negative values.
- Records may have pickup dates outside their expected source month.
- Repeated ingestion can create duplicate records.
- Analytical reporting requires consistent and validated datasets.

This project addresses these challenges by implementing a repeatable data engineering workflow that separates raw ingestion, data transformation, data quality monitoring, and analytical processing.

## 3. Project Objectives

- Build a multi-month automated data ingestion pipeline.
- Process large Parquet datasets efficiently using batch-based loading.
- Store raw data in PostgreSQL while preserving source information.
- Implement separate raw, staging, analytics, and metadata schemas.
- Create reusable SQL transformations.
- Implement record-level data quality indicators.
- Monitor data quality against configurable thresholds.
- Develop analytical views for demand and revenue analysis.
- Automate CSV exports and output validation.
- Implement centralized logging and pipeline execution tracking.
- Build automated tests to validate database connectivity, record counts, pipeline execution, and exports.
- Prepare analytics-ready outputs for Power BI integration.

## 4. Dataset Information

**Source:** NYC Taxi and Limousine Commission (TLC) Trip Record Data

**Dataset:** Yellow Taxi Trip Records

**Data format:** Apache Parquet

**Time period:** January 2024 – March 2024

**Source files:**


| Month | Source file | Raw records |
|---|---|---:|
| January 2024 | `yellow_tripdata_2024-01.parquet` | 2,964,624 |
| February 2024 | `yellow_tripdata_2024-02.parquet` | 3,007,526 |
| March 2024 | `yellow_tripdata_2024-03.parquet` | 3,582,628 |
| **Total** | | **9,554,778** |


**Official dataset download links:**

- [January 2024 Yellow Taxi Data](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet)
- [February 2024 Yellow Taxi Data](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-02.parquet)
- [NYC TLC Trip Record Data Portal](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

### Dataset Record Counts

| Source file | Total records |
|---|---:|
| January 2024 | 2,964,624 |
| February 2024 | 3,007,526 |
| **Total** | **9,554,778** |

The pipeline preserves the original records in the raw layer, including records that may later be excluded from analytical calculations.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Pipeline orchestration and data processing |
| PostgreSQL 18 | Relational database and data storage |
| SQL | Data transformation and analytical queries |
| Pandas | Analytical data handling and CSV exports |
| PyArrow | Efficient Parquet reading and batch processing |
| Psycopg | PostgreSQL database connectivity and bulk loading |
| SQLAlchemy | Database engine and connection management |
| Python-dotenv | Environment variable and database configuration management |
| Pytest | Automated testing |
| DBeaver | Database administration and SQL execution |
| Visual Studio Code | Development environment |
| Git | Version control |

## 6. Data Architecture

The project follows a layered database architecture using four PostgreSQL schemas.

### Raw Layer — `raw`

The raw layer stores records loaded directly from the source Parquet files.

Key characteristics:

- Preserves source trip records.
- Retains the original source-file reference.
- Stores ingestion timestamp information.
- Supports batch-based loading.
- Prevents successful source files from being loaded repeatedly.

Main table:

`raw.yellow_taxi_trips`

### Staging Layer — `staging`

The staging layer transforms raw records and introduces validation indicators.

Key responsibilities:

- Refreshes data from the raw layer.
- Identifies records whose pickup dates fall outside the source month.
- Identifies invalid trip durations.
- Identifies invalid trip distances.
- Flags negative fare and total amounts.
- Preserves records for downstream quality analysis.

Main table:

`staging.yellow_taxi_trips`

### Analytics Layer — `analytics`

The analytics layer contains structured records and indicators designed for analytical processing.

Key responsibilities:

- Stores transformed trip records.
- Identifies missing passenger counts.
- Flags invalid trip durations.
- Flags zero and negative trip distances.
- Flags negative fare and total amounts.
- Identifies records eligible for trip analytics.

Main table:

`analytics.yellow_taxi_trips`

The eligibility indicator is based on source-month pickup validity, trip-duration validity, and trip-distance validity.

### Metadata Layer — `metadata`

The metadata layer maintains pipeline execution and data quality information.

It supports:

- Pipeline execution history.
- Source-file load history.
- Data quality rule definitions.
- Data quality execution results.
- Pipeline run status and exported-row tracking.

---

## 7. Pipeline Workflow

The master pipeline coordinates the complete workflow through Python modules.

### Step 1: Data Ingestion

- Discovers monthly Parquet files in the raw data directory.
- Reads source files using PyArrow.
- Processes records in batches of 25,000.
- Loads data into PostgreSQL using Psycopg COPY.
- Records successful file loads in metadata.
- Skips files already loaded successfully.

### Step 2: Staging Transformation

The staging transformation refreshes the staging table from raw data.

It derives source-month information from the source filename and evaluates validation conditions.

Examples of staging indicators include:

- `is_source_month_pickup`
- `is_valid_duration`
- `is_valid_distance`
- `is_nonnegative_total`
- `is_nonnegative_fare`

### Step 3: Analytics Transformation

The analytics transformation refreshes the analytics table using staging records.

It creates analytical quality indicators such as:

- `missing_passenger_count`
- `invalid_duration`
- `zero_distance`
- `negative_distance`
- `negative_fare`
- `negative_total`
- `eligible_for_trip_analytics`

### Step 4: Analytical SQL Views

The pipeline uses SQL views to organize demand and revenue metrics for downstream analysis.

### Step 5: CSV Export

The Python analytics module queries the analytical views and exports their results into the processed data directory.

### Step 6: Export Validation

The pipeline validates:

- File existence.
- Expected row counts.
- Expected column names.

### Step 7: Data Quality Monitoring

Automated quality checks evaluate selected indicators and compare actual percentages with configured thresholds.

### Step 8: Pipeline Execution Tracking

The master pipeline records execution status, timestamps, and exported-row totals in the metadata layer.

---

## 8. Analytical Views

The project currently contains three analytical SQL views.

### 8.1 Hourly Demand — `analytics.v_hourly_demand`

Analyzes trip demand across the 24 hours of the day.

Output includes hourly trip counts and associated demand metrics.

Exported file:

`hourly_demand.csv`

Expected records: 24

### 8.2 Weekday Demand — `analytics.v_weekday_demand`

Analyzes demand by day of the week.

Provides a weekday-level view of trip activity.

Exported file:

`weekday_demand.csv`

Expected records: 7

### 8.3 Weekday vs Weekend Revenue — `analytics.v_weekday_weekend_revenue`

Compares recorded trip revenue between weekday and weekend periods, organized by hour.

The revenue view excludes records with negative total amounts.

Exported file:

`weekday_weekend_revenue.csv`

Expected records: 48

**Note:** Recorded trip totals represent trip charges in the source data. They should not be interpreted as taxi operator net profit.

---

## 9. Data Quality Framework

The project implements automated data quality checks using SQL indicators and Python-based monitoring.

The checks evaluate:

| Data quality check | Description |
|---|---|
| Missing passenger count | Identifies records without a passenger count |
| Invalid trip duration | Identifies drop-off timestamps earlier than pickup timestamps |
| Negative fare | Identifies negative fare amounts |
| Negative total | Identifies negative total amounts |
| Zero trip distance | Identifies trips with zero recorded distance |
| Negative trip distance | Identifies negative recorded distances |

### Data Quality Thresholds

| Check | Threshold |
|---|---:|
| Missing passenger count | 5.00% |
| Invalid trip duration | 0.01% |
| Negative fare | 1.50% |
| Negative total | 1.50% |
| Zero trip distance | 2.50% |
| Negative trip distance | 0.01% |

The framework records:

- Records checked.
- Failed record counts.
- Actual failure percentage.
- Configured threshold percentage.
- Threshold breach status.
- Check execution status.

The pipeline is designed to continue when a quality threshold is exceeded, while recording the issue for investigation.

---

## 10. Automated Testing

The project includes a Pytest test suite.

The current test suite validates:

1. Database connectivity.
2. Existence of required database tables.
3. Monthly raw record counts.
4. Monthly analytics record counts.
5. Latest pipeline execution status.
6. Existence of analytics CSV exports.

Run the tests using:

```bash
python -m pytest tests -v
```

**Latest test result:**

`6 passed`

---

## 11. Project Directory Structure

```text
nyc-taxi-data-engineering/
│
├── config/
│
├── data/
│   ├── raw/
│   │   └── yellow_taxi/
│   ├── processed/
│   └── rejected/
│
├── logs/
│
├── scripts/
│   └── run_pipeline.py
│
├── sql/
│   ├── refresh_staging.sql
│   └── refresh_analytics.sql
│
├── src/
│   ├── ingestion/
│   ├── transformation/
│   ├── database/
│   └── utils/
│
├── tests/
│   └── test_pipeline.py
│
├── .env
├── .gitignore
└── README.md
```

The `.env` file contains local database configuration and must not be committed to version control.

---

## 12. Setup and Execution

### Prerequisites

- Python 3.12
- PostgreSQL
- DBeaver or another PostgreSQL client
- Git

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
cd nyc-taxi-data-engineering
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows CMD:

```cmd
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install pandas pyarrow "psycopg[binary]" sqlalchemy python-dotenv requests tqdm pytest
```

### Step 4: Create the PostgreSQL Database

Create a database named:

`nyc_taxi_db`

Configure your local connection details using a `.env` file.

Example format:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/nyc_taxi_db
```

Replace the placeholder with your actual database password.

Never publish your real database credentials.

### Step 5: Download the Dataset

Download the January, February and March 2024 Yellow Taxi Parquet files from the official TLC source.

Place them in:

`data/raw/yellow_taxi/`

### Step 6: Run the Master Pipeline

From the project root:

```bash
python -m scripts.run_pipeline
```

### Step 7: Run Automated Tests

```bash
python -m pytest tests -v
```

---

## 13. Generated Outputs

The pipeline generates the following analytics files:

| Output file | Records | Purpose |
|---|---:|---|
| `hourly_demand.csv` | 24 | Hourly trip demand |
| `weekday_demand.csv` | 7 | Demand by weekday |
| `weekday_weekend_revenue.csv` | 48 | Weekday/weekend revenue comparison |

All generated files are stored in:

`data/processed/`

Total exported data rows: **79**

---

## 14. Current Project Results

| Metric | Result |
|---|---:|
| Source months processed | 3 |
| Total raw records | 9,554,778 |
| January raw records | 2,964,624 |
| February raw records | 3,007,526 |
| January analytics-eligible records | 2,964,550 |
| February analytics-eligible records | 3,007,504 |
| Combined analytics-eligible records | 9,554,542 |
| CSV files generated | 3 |
| Total CSV data rows | 79 |
| Automated tests passed | 6 / 6 |
| Latest master pipeline run | SUCCESS |

The analytics-eligible record count reflects the project's current eligibility rules, not a claim that every other source record is unusable for all possible analyses.

---

## 15. Future Enhancements

Potential future improvements include:

- Integrating Power BI dashboards.
- Adding more months of NYC taxi trip data.
- Introducing incremental processing for new monthly files.
- Adding automated pipeline scheduling.
- Implementing more detailed data profiling.
- Adding geographic demand analysis using pickup and drop-off locations.
- Introducing cloud-based data storage and orchestration.
- Adding CI/CD testing through GitHub Actions.

---

## 16. Acknowledgements

Dataset provided by the New York City Taxi and Limousine Commission (TLC).

Official source: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

---

## Author

Developed as an end-to-end data engineering and analytics portfolio project.
