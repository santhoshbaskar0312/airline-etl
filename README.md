# Airline Data ETL and Analysis

## Project Overview

An end-to-end data engineering and analytics project that processes 2023 US airline flight data to evaluate airline performance, flight delays, cancellations, airport operations, weather conditions and aircraft characteristics.

The project implements a reusable ETL pipeline, automated data validation, analytical queries, interactive visualisations and a Streamlit dashboard.

## Technology Stack

- Python
- Pandas and NumPy
- Apache Parquet and PyArrow
- DuckDB and SQL
- Jupyter Notebook
- Plotly
- Streamlit
- Pytest
- OpenPyXL
- Git and GitHub

## Dataset

Source: [2023 US Civil Flights Delay, Meteo and Aircraft — Kaggle](https://www.kaggle.com/datasets/bordanova/2023-us-civil-flights-delay-meteo-and-aircraft)

| Source file | Records |
|---|---:|
| US_flights_2023.csv | 6,743,404 |
| Cancelled_Diverted_2023.csv | 104,488 |
| airports_geolocation.csv | 364 |
| weather_meteo_by_airport.csv | 132,860 |
| maj us flight - january 2024.csv | 527,197 |

The January 2024-labelled file was excluded after EDA confirmed that its records duplicated January 2023 data.

## Project Architecture

```text
Kaggle CSV datasets
        |
        v
Data Extraction
        |
        v
Exploratory Data Analysis
        |
        v
Data Cleaning and Validation
        |
        v
Data Transformation and Joins
        |
        v
Curated Parquet and DuckDB
        |
        v
KPI Calculation and Analysis
        |
        v
Interactive Visualisations
        |
        v
Streamlit Dashboard and Exports
```

## Repository Structure

```text
airline-etl/
|-- data/
|   |-- raw/
|   |-- clean/
|   |-- curated/
|-- dashboard/
|   |-- app.py
|-- docs/
|   |-- data_dictionary.md
|   |-- cleaning_rules.md
|   |-- insights.md
|-- notebooks/
|   |-- 01_eda.ipynb
|   |-- 02_analysis.ipynb
|-- reports/
|   |-- eda_report.json
|   |-- data_quality_report.html
|   |-- kpi_summary.xlsx
|   |-- analysis_results.txt
|-- src/
|   |-- airline_etl/
|       |-- __init__.py
|       |-- extract.py
|       |-- eda.py
|       |-- clean.py
|       |-- transform.py
|       |-- load.py
|       |-- run.py
|       |-- quality_report.py
|       |-- kpi.py
|       |-- analysis.py
|       |-- visualisations.py
|-- tests/
|   |-- test_clean.py
|   |-- test_transform.py
|   |-- test_pipeline.py
|-- logs/
|-- .gitignore
|-- pyproject.toml
|-- Requirements.txt
|-- NOTES.md
|-- README.md
```

Local datasets, databases, virtual environments and runtime logs are excluded from version control.

## Installation and Setup

Clone the repository:

```powershell
git clone https://github.com/santhoshbaskar0312/airline-etl.git
cd airline-etl
git checkout feature/airline-etl
```

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r Requirements.txt
python -m pip install -e .
```

Configure Kaggle API authentication and download the dataset:

```powershell
kaggle datasets download -d bordanova/2023-us-civil-flights-delay-meteo-and-aircraft -p data/raw --unzip
```

Kaggle credentials must not be committed to GitHub.

## Running the ETL Pipeline

```powershell
python -m airline_etl.run
```

The pipeline performs:

1. CSV extraction and Parquet conversion.
2. Exploratory data analysis.
3. Data cleaning and validation.
4. Airport and weather data integration.
5. Business feature engineering.
6. Curated Parquet generation.
7. DuckDB database loading.
8. Execution logging and exception handling.

## Data Quality and Transformation

The pipeline implements:

- Explicit data types during extraction.
- Exact duplicate removal.
- Date and airport-code validation.
- Invalid-record rejection handling.
- Extreme-delay flagging.
- Missing-value handling.
- Flight status classification.
- Origin and destination airport joins.
- Daily weather integration.
- Route, delay band, departure period, season and aircraft age feature engineering.

Negative delay values are retained because they represent early departures or arrivals.

## Pipeline Results

| Metric | Result |
|---|---:|
| Original flight records | 6,847,892 |
| Exact duplicates removed | 976 |
| Final curated records | 6,846,916 |
| Curated columns | 62 |
| Unmatched weather records after join | 0 |
| Automated tests passed | 31 |

The pipeline was rerun to validate idempotency. Record counts and aggregate row hashes remained unchanged.

## Performance Optimisation

The project uses Parquet and DuckDB to improve storage efficiency and analytical performance.

The main flight CSV was reduced from approximately 1,098.56 MiB to 68.92 MiB after conversion to Parquet, representing approximately 93.7% storage reduction.

The observed CSV and Parquet read times were 9.98 seconds and 0.69 seconds respectively during the recorded benchmark.

These timings represent a local benchmark and may vary across environments.

## Automated Testing

Run the test suite after generating the curated dataset:

```powershell
python -m pytest -v
```

Tests cover cleaning functions, transformation logic and curated dataset validation.

The project passed 31 automated tests during development.

## Generate Reports

Generate the HTML data quality report:

```powershell
python -m airline_etl.quality_report
```

Generate the Excel KPI report:

```powershell
python -m airline_etl.kpi
```

Execute analytical queries:

```powershell
python -m airline_etl.analysis
```

## Key Performance Indicators

| KPI | Result |
|---|---:|
| Total flight records | 6,846,916 |
| Completed flights | 6,743,373 |
| On-time flights | 5,356,674 |
| Delayed flights | 1,386,699 |
| Cancelled flights | 86,991 |
| Diverted flights | 16,552 |
| On-time rate | 79.44% |
| Delay rate | 20.56% |
| Cancellation rate | 1.27% |
| Diversion rate | 0.24% |
| Average arrival delay | 6.63 minutes |
| Median arrival delay | -6 minutes |

On-time and delay rates use completed flights as the denominator. Cancellation and diversion rates use total flight records.

## Analytical Visualisations

The analysis notebook includes 12 interactive Plotly visualisations covering:

- Airline on-time performance
- Airline cancellation rates
- Airport geographical performance
- Route delay rankings
- Daily flight delays
- Monthly delay trends
- Weekday and departure-period heatmap
- Delay-cause contribution
- Weather performance
- Delay buildup throughout the day
- Aircraft age and delay performance
- Arrival delay distribution

## Streamlit Dashboard

Launch the dashboard:

```powershell
python -m streamlit run dashboard/app.py
```

Open:

http://localhost:8501

Dashboard features:

- Airline filters
- Departure airport filters
- Month-range filters
- Dynamic KPI cards
- Interactive Plotly charts
- Filtered flight records
- CSV and Excel downloads

DuckDB performs filtering and aggregation without requiring the entire curated dataset to be loaded into Pandas.

The current dashboard displays and exports up to 1,000 matching flight records.

## Key Business Findings

- Republic Airways achieved the highest on-time rate of 86.93%.
- Late aircraft and carrier-related delays contributed 76.46% of reported delay-cause minutes.
- Bad-weather conditions were associated with a delay rate of 30.67%, compared with 19.45% during normal weather.
- Evening flights recorded a delay rate of 28.45%, compared with 14.01% during morning operations.
- Aircraft age showed different delay patterns across airlines and was not sufficient on its own to explain performance.

Detailed findings and business recommendations are available in `docs/insights.md`.

## Data Limitations

- Exact departure timestamps are unavailable.
- Unique flight identifiers are unavailable.
- Weather observations are available at daily airport level.
- Weather measurement units require source verification.
- Aircraft information is unavailable for cancelled and diverted flights.
- Exact duplicate removal may remove indistinguishable but legitimate flight records.
- Observed analytical relationships do not establish causation.
- Dashboard exports are currently limited to 1,000 records.
- The implementation is designed for local processing rather than distributed cloud execution.

## Future Enhancements

- AWS S3 integration for data storage.
- AWS Glue for distributed ETL processing.
- AWS Glue Data Catalog and Athena for serverless analytics.
- Incremental data ingestion and partitioned Parquet storage.
- Automated pipeline orchestration and monitoring.
- Large-volume filtered data exports.

## Author

Santhosh Baskar

AWS Data Engineer 

Qentelli Solutions