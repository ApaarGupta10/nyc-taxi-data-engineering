# NYC Taxi Data Engineering & Analytics Platform

An end-to-end data engineering and analytics project built using Python, PostgreSQL, SQL, and Power BI. The project processes NYC Yellow Taxi trip records for Q1 2024, implements data quality checks, creates analytical views, and delivers interactive business intelligence dashboards.

## 1. Project Overview

This project demonstrates an end-to-end data engineering workflow using the official NYC Taxi and Limousine Commission (TLC) Yellow Taxi Trip Records.

The pipeline ingests monthly Parquet files, loads raw data into PostgreSQL, transforms and validates records, generates analytical datasets, and exports results for visualization in Power BI.

**Coverage:** January–March 2024 (Q1 2024)

## 2. Business Problem

Taxi trip data contains millions of records with information about pickup and drop-off times, trip distances, fares, passenger counts, and payment details.

Analyzing this data can help identify:
- Peak taxi demand hours.
- Differences in demand across weekdays.
- Revenue patterns across weekdays and weekends.
- Variations in average trip distance.
- Revenue trends throughout the day.

The project builds a structured data pipeline to turn raw trip records into reliable analytical datasets and business insights.

## 3. Project Objectives

- Build a repeatable data ingestion pipeline.
- Process large Parquet datasets efficiently.
- Store raw and transformed data in PostgreSQL.
- Implement data validation and quality monitoring.
- Create analytical SQL views.
- Automate CSV exports.
- Validate pipeline outputs using automated tests.
- Build interactive Power BI dashboards.

## 4. Dataset Information

**Source:** NYC Taxi and Limousine Commission (TLC)

**Dataset:** Yellow Taxi Trip Records

**Period:** January–March 2024

Official monthly datasets:

- [January 2024](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet)
- [February 2024](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-02.parquet)
- [March 2024](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-03.parquet)

### Monthly Record Counts

| Month | Raw Records | Analytics-Eligible Records |
|---|---:|---:|
| January 2024 | 2,964,624 | 2,964,550 |
| February 2024 | 3,007,526 | 3,007,504 |
| March 2024 | 3,582,628 | 3,582,488 |
| **Q1 Total** | **9,554,778** | **9,554,542** |

The raw record count and analytics-eligible record count represent different stages of processing.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Data ingestion and pipeline orchestration |
| Pandas | Data processing and analysis |
| PyArrow | Parquet file processing |
| PostgreSQL 18 | Database storage |
| SQL | Data transformation and analytical views |
| Psycopg | PostgreSQL connectivity and bulk loading |
| SQLAlchemy | Database integration |
| Python-dotenv | Environment configuration |
| Pytest | Automated testing |
| DBeaver | Database management |
| Power BI Desktop | Interactive dashboards |
| Git and GitHub | Version control and project hosting |
| Visual Studio Code | Development environment |

## 6. Data Architecture

The project follows a layered data architecture:

**NYC TLC Parquet Files → Python Ingestion → PostgreSQL Raw Layer → Staging Layer → Analytics Layer → CSV Exports → Power BI**

### Database Schemas

| Schema | Purpose |
|---|---|
| `raw` | Stores ingested source records |
| `staging` | Applies validation flags and prepares records |
| `analytics` | Stores analytics-ready records and reporting views |
| `metadata` | Tracks pipeline execution and data quality results |

## 7. Pipeline Workflow

The master pipeline is executed through:

```cmd
python -m scripts.run_pipeline
```

The workflow consists of the following stages:

1. **Ingestion:** Discovers and processes monthly Parquet files.
2. **Bulk Loading:** Loads records into PostgreSQL using PyArrow batches and PostgreSQL COPY.
3. **Duplicate Protection:** Uses ingestion metadata to prevent unnecessary reloading of previously processed files.
4. **Staging Transformation:** Applies validation flags and prepares source records.
5. **Analytics Transformation:** Identifies records eligible for trip analytics.
6. **Analytical Aggregation:** Refreshes SQL reporting views.
7. **CSV Export:** Exports analytical datasets into the processed data directory.
8. **Export Validation:** Checks generated files, expected row counts, and column names.
9. **Data Quality Monitoring:** Evaluates quality metrics and records results.
10. **Pipeline Logging:** Records execution status and processing information.

## 8. Analytical SQL Views

The project generates three primary analytical views.

| View | Description | Expected Rows |
|---|---|---:|
| `analytics.v_hourly_demand` | Taxi demand by pickup hour | 24 |
| `analytics.v_weekday_demand` | Taxi demand by weekday | 7 |
| `analytics.v_weekday_weekend_revenue` | Revenue metrics by weekday/weekend and pickup hour | 48 |

These views support the reporting and visualization requirements of the Power BI dashboard.

## 9. Data Quality Framework

The pipeline includes data quality monitoring to evaluate important trip-data conditions.

The checks include:

- Missing passenger counts.
- Invalid trip durations.
- Zero trip distances.
- Negative trip distances.
- Negative fare amounts.
- Negative total amounts.

### Latest Recorded Data Quality Results

| Quality Check | Failed Records | Observed Percentage |
|---|---:|---:|
| Missing Passenger Count | 751,962 | 7.8700% |
| Invalid Trip Duration | 180 | 0.0019% |
| Negative Fare | 136,567 | 1.4293% |
| Negative Total Amount | 115,895 | 1.2130% |
| Zero Trip Distance | 215,764 | 2.2582% |
| Negative Trip Distance | 0 | 0.0000% |

Quality thresholds are configured in the data quality monitoring logic.

A quality check can report failed records even when its configured threshold has not been exceeded. Threshold warnings are tracked separately from the presence of failed records.

The latest pipeline execution completed successfully, with the missing passenger count metric exceeding its configured 5% threshold. This result is recorded for monitoring rather than being treated as an automatic pipeline failure.


## Distance Quality Analysis

An additional distance-quality indicator is implemented in the analytics layer.

The `is_plausible_distance` flag classifies trips with distances greater than 0 and up to 30 miles as plausible. Trips with zero, negative, or greater-than-30-mile distances are flagged.

The 30-mile cutoff is a project-defined analytical assumption, not an official TLC rule.

### Q1 2024 findings

- Eligible trips: 9,554,542
- Plausible distance trips: 9,330,610
- Flagged distance trips: 223,932
- Original average positive trip distance: 4.14 miles
- Cleaned average trip distance: 3.27 miles
- Median positive trip distance: 1.74 miles

The project preserves original records and existing trip eligibility rules. Cleaned distance metrics are calculated separately and used for selected dashboard analyses.

The Streamlit dashboard compares original and cleaned hourly trip-distance averages to demonstrate the impact of extreme values.


## 10. Automated Testing

The project uses Pytest to validate important pipeline components.

Run the test suite using:

```cmd
python -m pytest tests -v
```

The current test suite includes six tests:

1. Database connection validation.
2. Required database table validation.
3. Raw monthly record count validation.
4. Raw, staging, and analytics record consistency validation.
5. Latest pipeline execution status validation.
6. CSV export existence validation.

**Latest recorded test result: 6 passed.**

## 11. Power BI Dashboard

The project includes a three-page Power BI dashboard covering Q1 2024.

### Page 1 — Executive Overview

Provides a high-level summary of taxi operations.

Key metrics:
- Total Trips.
- Total Revenue.
- Average Revenue per Trip.
- Average Trip Distance.

Visualizations:
- Hourly Taxi Trip Demand.
- Taxi Trip Demand by Weekday.
- Average Revenue per Trip: Weekday vs Weekend.

### Page 2 — Revenue Analysis

Focuses on revenue patterns across weekdays and weekends.

Key metrics:
- Total Revenue.
- Average Revenue per Trip.
- Eligible Revenue Trips.

Visualizations:
- Average Daily Revenue: Weekday vs Weekend.
- Average Revenue per Trip by Pickup Hour, comparing weekdays and weekends.

### Page 3 — Trip Distance & Revenue Analysis

Examines trip distance patterns and revenue differences.

Key metric:
- Average Trip Distance.

Visualizations:
- Average Trip Distance by Pickup Hour.
- Average Trip Distance by Weekday.
- Average Revenue per Trip: Weekday vs Weekend.

## 12. Project Directory Structure

```text
nyc-taxi-data-engineering/
│
├── config/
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
├── requirements.txt
├── README.md
└── data_dictionary.md
```

## 13. Generated Outputs

The pipeline generates the following analytical CSV files:

| File | Description | Rows |
|---|---|---:|
| `hourly_demand.csv` | Hourly taxi demand | 24 |
| `weekday_demand.csv` | Weekday taxi demand | 7 |
| `weekday_weekend_revenue.csv` | Weekday/weekend revenue analysis | 48 |
| **Total** | | **79** |

Generated CSV files are stored in:

```text
data/processed/
```

The raw Parquet files, generated data, logs, and environment configuration are excluded from Git using `.gitignore`.

## 14. Current Project Results

| Metric | Result |
|---|---:|
| Reporting period | Q1 2024 |
| Monthly source files | 3 |
| Total raw records processed | 9,554,778 |
| Analytics-eligible records | 9,554,542 |
| Analytical SQL views | 3 |
| CSV exports | 3 |
| Total exported data rows | 79 |
| Automated tests passed | 6 / 6 |
| Latest recorded master pipeline run | SUCCESS |

## 15. Setup and Execution

### Prerequisites

- Python 3.12
- PostgreSQL
- DBeaver (optional, for database management)
- Git
- Power BI Desktop (for dashboard visualization)

### Step 1 — Clone the Repository

```cmd
git clone https://github.com/ApaarGupta10/nyc-taxi-data-engineering.git
cd nyc-taxi-data-engineering
```

### Step 2 — Create a Virtual Environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### Step 3 — Install Dependencies

```cmd
pip install -r requirements.txt
```

### Step 4 — Configure Database Credentials

Create a `.env` file in the project root and configure the PostgreSQL connection.

Example:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/nyc_taxi_db
```

Replace `YOUR_PASSWORD` with your local PostgreSQL password.

Do not commit `.env` or expose database credentials.

### Step 5 — Prepare the Database

Create the `nyc_taxi_db` database in PostgreSQL and configure the required schemas and tables using the project's database setup scripts and SQL definitions.

### Step 6 — Download Source Data

Download the January, February, and March 2024 Yellow Taxi Parquet files from the official TLC links in the Dataset Information section.

Place the files in:

```text
data/raw/yellow_taxi/
```

### Step 7 — Execute the Pipeline

From the project root:

```cmd
python -m scripts.run_pipeline
```

### Step 8 — Run Automated Tests

```cmd
python -m pytest tests -v
```

## 16. Future Enhancements

Potential improvements include:

- Extending the analysis to additional quarters and years.
- Adding more detailed geographical and payment-type analysis.
- Implementing automated pipeline scheduling.
- Deploying the database and pipeline to a cloud environment.
- Adding more advanced analytical metrics and reporting.

## 17. Acknowledgements

Dataset provided by the [New York City Taxi and Limousine Commission (TLC)](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).

## Author

**Apaar Gupta**

GitHub: [ApaarGupta10](https://github.com/ApaarGupta10)

Project Repository: [NYC Taxi Data Engineering & Analytics](https://github.com/ApaarGupta10/nyc-taxi-data-engineering)
