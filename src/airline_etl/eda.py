import json
from pathlib import Path

import pandas as pd

from .extract import EXTRACTED_DIR

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = PROJECT_ROOT / "reports"

def basic_eda(df):
    summary = {
        "rows": len(df),
        "columns": len(df.columns),
        "data_types": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_mib": df.memory_usage(deep=True).sum() / (1024 ** 2)
    }

    return summary

def statistical_summary(df):
    return df.describe().to_dict()

def categorical_summary(df, columns, top_n=10):
    summary = {}

    for col in columns:
        summary[col] = df[col].value_counts().head(top_n).to_dict()

    return summary

def validate_dates(df, date_column, expected_year=2023):
    dates = pd.to_datetime(df[date_column], errors="coerce")

    return {
        "earliest_date": str(dates.min()),
        "latest_date": str(dates.max()),
        "invalid_dates": int(dates.isna().sum()),
        "incorrect_year": int(
            (dates.notna() & (dates.dt.year != expected_year)).sum()
        )
    }

def validate_airport_codes(df, airports):
    valid_codes = airports["IATA_CODE"]

    return {
        "unmatched_departure_airports": int(
            (~df["Dep_Airport"].isin(valid_codes)).sum()
        ),
        "unmatched_arrival_airports": int(
            (~df["Arr_Airport"].isin(valid_codes)).sum()
        )
    }

def validate_flights(df):
    return {
        "negative_departure_delays": int(
            (df["Dep_Delay"] < 0).sum()
        ),
        "negative_arrival_delays": int(
            (df["Arr_Delay"] < 0).sum()
        ),
        "zero_flight_duration": int(
            (df["Flight_Duration"] == 0).sum()
        ),
        "negative_flight_duration": int(
            (df["Flight_Duration"] < 0).sum()
        ),
        "extreme_departure_delays": int(
            (df["Dep_Delay"] > 1440).sum()
        ),
        "extreme_arrival_delays": int(
            (df["Arr_Delay"] > 1440).sum()
        )
    }

def validate_weather(df, airports):
    return {
        "duplicate_airport_dates": int(
            df.duplicated(subset=["airport_id", "time"]).sum()
        ),
        "unmatched_airports": int(
            (~df["airport_id"].isin(airports["IATA_CODE"])).sum()
        ),
        "invalid_min_max_temperature": int(
            (df["tmin"] > df["tmax"]).sum()
        ),
        "invalid_average_temperature": int(
            ((df["tavg"] < df["tmin"]) |
             (df["tavg"] > df["tmax"])).sum()
        ),
        "negative_precipitation": int(
            (df["prcp"] < 0).sum()
        ),
        "negative_snow": int(
            (df["snow"] < 0).sum()
        ),
        "negative_wind_speed": int(
            (df["wspd"] < 0).sum()
        ),
        "invalid_wind_direction": int(
            (~df["wdir"].between(0, 360)).sum()
        )
    }

def validate_airports(df):
    return {
        "unique_airport_codes": int(
            df["IATA_CODE"].nunique()
        ),
        "duplicate_airport_codes": int(
            df["IATA_CODE"].duplicated().sum()
        ),
        "invalid_airport_codes": int(
            (~df["IATA_CODE"].str.fullmatch(
                r"[A-Z]{3}", na=False
            )).sum()
        ),
        "invalid_latitudes": int(
            (~df["LATITUDE"].between(-90, 90)).sum()
        ),
        "invalid_longitudes": int(
            (~df["LONGITUDE"].between(-180, 180)).sum()
        )
    }

def validate_flight_details(df):
    dates = pd.to_datetime(df["FlightDate"], errors="coerce")
    expected_day = dates.dt.day_of_week + 1

    summary = {
        "incorrect_day_of_week": int(
            (dates.notna() & (df["Day_Of_Week"] != expected_day)).sum()
        )
    }

    if "Aicraft_age" in df.columns:
        summary["minimum_aircraft_age"] = int(df["Aicraft_age"].min())
        summary["maximum_aircraft_age"] = int(df["Aicraft_age"].max())
        summary["negative_aircraft_age"] = int(
            (df["Aicraft_age"] < 0).sum()
        )

    return summary

def validate_status_flags(df):
    return {
        "cancelled_flights": int(
            (df["Cancelled"] == 1).sum()
        ),
        "diverted_flights": int(
            (df["Diverted"] == 1).sum()
        ),
        "invalid_cancelled_flags": int(
            (~df["Cancelled"].isin([0, 1])).sum()
        ),
        "invalid_diverted_flags": int(
            (~df["Diverted"].isin([0, 1])).sum()
        ),
        "conflicting_status_flags": int(
            ((df["Cancelled"] == 1) &
             (df["Diverted"] == 1)).sum()
        ),
        "neither_cancelled_nor_diverted": int(
            ((df["Cancelled"] == 0) &
             (df["Diverted"] == 0)).sum()
        )
    }

def generate_eda_report(df, dataset_name, categorical_columns):
    report = {
        "dataset": dataset_name,
        "basic_summary": basic_eda(df),
        "statistical_summary": statistical_summary(df),
        "categorical_summary": categorical_summary(
            df, categorical_columns
        )
    }

    return report

def dataset_validations(df, dataset_type, airports=None):
    if dataset_type == "airports":
        return validate_airports(df)

    elif dataset_type == "weather":
        return {
            **validate_dates(df, "time"),
            **validate_weather(df, airports)
        }

    elif dataset_type in ["flights", "cancelled"]:
        results = {
            **validate_dates(df, "FlightDate"),
            **validate_airport_codes(df, airports),
            **validate_flights(df),
            **validate_flight_details(df)
        }

        if dataset_type == "cancelled":
            results.update(validate_status_flags(df))

        return results

    else:
        raise ValueError(f"Unknown dataset type: {dataset_type}")

def run_eda():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    airports = pd.read_parquet(
        EXTRACTED_DIR / "airports_geolocation.parquet"
    )

    datasets = {
        "airports": (
            "airports_geolocation.parquet",
            ["STATE", "COUNTRY"]
        ),
        "weather": (
            "weather_meteo_by_airport.parquet",
            ["airport_id"]
        ),
        "cancelled": (
            "Cancelled_Diverted_2023.parquet",
            ["Airline", "DepTime_label", "Distance_type",
             "Dep_Delay_Type", "Arr_Delay_Type"]
        ),
        "flights": (
            "US_flights_2023.parquet",
            ["Airline", "DepTime_label", "Distance_type",
             "Dep_Delay_Type", "Arr_Delay_Type"]
        )
    }

    reports = {}

    for dataset_type, (filename, columns) in datasets.items():
        print(f"Analysing: {filename}")

        df = pd.read_parquet(EXTRACTED_DIR / filename)

        report = generate_eda_report(df, filename, columns)

        report["validations"] = dataset_validations(
            df, dataset_type, airports
        )

        reports[dataset_type] = report

        del df

    return reports

def save_eda_report(reports):
    report_path = REPORTS_DIR / "eda_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(reports, file, indent=4, default=str)

    print(f"EDA report saved to: {report_path}")

    return report_path

if __name__ == "__main__":
    reports = run_eda()
    save_eda_report(reports)