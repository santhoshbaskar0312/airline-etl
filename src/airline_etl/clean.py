import pandas as pd
import logging
from pathlib import Path
from .extract import EXTRACTED_DIR
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REJECTED_DIR = PROJECT_ROOT / "data" / "rejected"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_PATH = LOG_DIR / "pipeline.log"

logger = logging.getLogger(__name__)

def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                LOG_PATH,
                mode="a",
                encoding="utf-8"
            )
        ]
    )

def remove_duplicates(df):
    before = len(df)

    df = df.drop_duplicates()

    after = len(df)

    logger.info(f"Duplicate records removed: {before - after}")

    return df

def standardise_airport_codes(df, columns):
    for col in columns:
        df[col] = df[col].str.strip().str.upper()

    return df

def clean_dates(df, date_column):
    parsed_dates = pd.to_datetime(
        df[date_column], errors="coerce"
    )

    invalid_mask = parsed_dates.isna()

    rejected = df.loc[invalid_mask].copy()
    rejected["rejection_reason"] = "Invalid date"

    df = df.loc[~invalid_mask].copy()
    df[date_column] = parsed_dates.loc[~invalid_mask]

    logger.info(f"Invalid dates rejected: {len(rejected)}")

    return df, rejected

def clean_flight_duration(df):
    invalid_mask = df["Flight_Duration"] <= 0

    df["invalid_flight_duration"] = invalid_mask

    df.loc[invalid_mask, "Flight_Duration"] = pd.NA

    logger.info(f"Invalid flight durations: {invalid_mask.sum()}")

    return df

def flag_extreme_delays(df):
    df["extreme_dep_delay"] = df["Dep_Delay"] > 1440

    df["extreme_arr_delay"] = df["Arr_Delay"] > 1440

    logger.info(
        f"Extreme departure delays: {df['extreme_dep_delay'].sum()}"
    )

    logger.info(
        f"Extreme arrival delays: {df['extreme_arr_delay'].sum()}"
    )

    return df

def clean_cancelled_diverted(df):
    df["Arr_Delay"] = pd.NA

    df["Flight_Duration"] = pd.NA

    logger.info(
        f"Unavailable arrival delays and durations handled: {len(df)}"
    )

    return df

def validate_status_flags(df):
    invalid_cancelled = ~df["Cancelled"].isin([0, 1])

    invalid_diverted = ~df["Diverted"].isin([0, 1])

    conflicting_status = (
        (df["Cancelled"] == 1) & (df["Diverted"] == 1)
    )

    missing_status = (
        (df["Cancelled"] == 0) & (df["Diverted"] == 0)
    )

    invalid_mask = (
        invalid_cancelled
        | invalid_diverted
        | conflicting_status
        | missing_status
    )

    rejected = df.loc[invalid_mask].copy()
    rejected["rejection_reason"] = "Invalid flight status"

    df = df.loc[~invalid_mask].copy()

    logger.info(f"Invalid flight statuses rejected: {len(rejected)}")

    return df, rejected

def clean_aircraft_info(df):
    df = df.rename(
        columns={"Aicraft_age": "aircraft_age"}
    )

    invalid_age = df["aircraft_age"] < 0

    df.loc[invalid_age, "aircraft_age"] = pd.NA

    logger.info(f"Invalid aircraft ages: {invalid_age.sum()}")

    return df


def clean_weather_temperature(df):
    invalid_min_max = df["tmin"] > df["tmax"]

    invalid_average = (
        (df["tavg"] < df["tmin"])
        | (df["tavg"] > df["tmax"])
    )

    df["invalid_weather_temperature"] = (
        invalid_min_max | invalid_average
    )

    logger.info(
        f"Inconsistent weather temperatures: "
        f"{df['invalid_weather_temperature'].sum()}"
    )

    return df

def validate_weather_keys(df):
    duplicate_mask = df.duplicated(
        subset=["airport_id", "time"],
        keep=False
    )

    rejected = df.loc[duplicate_mask].copy()

    rejected["rejection_reason"] = "Duplicate weather key"

    df = df.loc[~duplicate_mask].copy()

    logger.info(
        f"Duplicate weather key records rejected: {len(rejected)}"
    )

    return df, rejected

def validate_airport_reference(df):
    invalid_code = ~df["IATA_CODE"].str.fullmatch(
        r"[A-Z]{3}", na=False
    )

    duplicate_code = df["IATA_CODE"].duplicated(keep=False)

    invalid_latitude = ~df["LATITUDE"].between(-90, 90)

    invalid_longitude = ~df["LONGITUDE"].between(-180, 180)

    invalid_mask = (
        invalid_code
        | duplicate_code
        | invalid_latitude
        | invalid_longitude
    )

    rejected = df.loc[invalid_mask].copy()
    rejected["rejection_reason"] = "Invalid airport reference"

    df = df.loc[~invalid_mask].copy()

    logger.info(f"Invalid airport records rejected: {len(rejected)}")

    return df, rejected

def validate_year(df, date_column, expected_year=2023):
    invalid_mask = df[date_column].dt.year != expected_year

    rejected = df.loc[invalid_mask].copy()
    rejected["rejection_reason"] = "Unexpected year"

    df = df.loc[~invalid_mask].copy()

    logger.info(f"Incorrect year records rejected: {len(rejected)}")

    return df, rejected

def clean_text_columns(df, columns):
    for col in columns:
        if col in df.columns:
            df[col] = df[col].str.strip()

            df[col] = df[col].replace("", pd.NA)

    return df

def clean_airports(df):
    logger.info("Cleaning airport dataset")

    df = remove_duplicates(df)

    df = standardise_airport_codes(df, ["IATA_CODE"])

    df = clean_text_columns(
        df, ["AIRPORT", "CITY", "STATE", "COUNTRY"]
    )

    df, rejected = validate_airport_reference(df)

    return df, rejected

def clean_weather_measurements(df):
    for col in ["prcp", "snow", "wspd"]:
        invalid_mask = df[col] < 0

        logger.info(
            f"Invalid {col} values: {invalid_mask.sum()}"
        )

        df.loc[invalid_mask, col] = pd.NA

    invalid_direction = (
        (df["wdir"] < 0) | (df["wdir"] > 360)
    )

    logger.info(
        f"Invalid wind directions: {invalid_direction.sum()}"
    )

    df.loc[invalid_direction, "wdir"] = pd.NA

    return df

def validate_weather_airports(df, airports):
    valid_codes = airports["IATA_CODE"]

    invalid_mask = ~df["airport_id"].isin(valid_codes)

    rejected = df.loc[invalid_mask].copy()
    rejected["rejection_reason"] = "Unknown weather airport"

    df = df.loc[~invalid_mask].copy()

    logger.info(f"Invalid weather airports rejected: {len(rejected)}")

    return df, rejected

def clean_weather(df, airports):
    logger.info("Cleaning weather dataset")

    df = remove_duplicates(df)

    df = standardise_airport_codes(df, ["airport_id"])

    df, rejected_dates = clean_dates(df, "time")

    df, rejected_year = validate_year(df, "time")

    df, rejected_airports = validate_weather_airports(
        df, airports
    )

    df, rejected_keys = validate_weather_keys(df)

    df = clean_weather_temperature(df)

    df = clean_weather_measurements(df)

    rejected = pd.concat(
        [
            rejected_dates,
            rejected_year,
            rejected_airports,
            rejected_keys
        ],
        ignore_index=True
    )

    return df, rejected

def clean_airport_codes(df, airports):
    valid_codes = airports["IATA_CODE"]

    invalid_dep = ~df["Dep_Airport"].isin(valid_codes)

    invalid_arr = ~df["Arr_Airport"].isin(valid_codes)

    invalid_mask = invalid_dep | invalid_arr

    rejected = df.loc[invalid_mask].copy()
    rejected["rejection_reason"] = "Unknown airport code"

    df = df.loc[~invalid_mask].copy()

    logger.info(f"Invalid airport records rejected: {len(rejected)}")

    return df, rejected

def handle_missing_aircraft_info(df):
    aircraft_columns = {
        "Manufacturer": "string",
        "Model": "string",
        "aircraft_age": "Int16"
    }

    for col, dtype in aircraft_columns.items():
        if col not in df.columns:
            df[col] = pd.Series(
                pd.NA, index=df.index, dtype=dtype
            )

            logger.info(f"Added unavailable column: {col}")

    return df

def clean_flights(df, airports, is_cancelled=False):
    logger.info("Cleaning flight dataset")

    df = remove_duplicates(df)

    df = standardise_airport_codes(
        df, ["Dep_Airport", "Arr_Airport"]
    )

    df, rejected_dates = clean_dates(df, "FlightDate")

    df, rejected_year = validate_year(df, "FlightDate")

    df, rejected_airports = clean_airport_codes(
        df, airports
    )

    df = clean_text_columns(
        df,
        [
            "Airline", "Tail_Number", "Dep_CityName",
            "Arr_CityName", "Manufacturer", "Model",
            "DepTime_label", "Distance_type"
        ]
    )

    rejected_records = [
        rejected_dates,
        rejected_year,
        rejected_airports
    ]

    if is_cancelled:
        df, rejected_status = validate_status_flags(df)

        rejected_records.append(rejected_status)

        df = clean_cancelled_diverted(df)

        df = handle_missing_aircraft_info(df)

        df["invalid_flight_duration"] = False

    else:
        df = clean_flight_duration(df)

        df = clean_aircraft_info(df)

        df["Cancelled"] = 0

        df["Diverted"] = 0

    df["Arr_Delay"] = df["Arr_Delay"].astype("Float64")

    df["Flight_Duration"] = df["Flight_Duration"].astype("Float64")

    df = flag_extreme_delays(df)

    rejected = pd.concat(
        rejected_records, ignore_index=True
    )

    rejected["FlightDate"] = rejected["FlightDate"].astype("string")

    return df, rejected

def save_cleaned_data(df, rejected, filename):
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    clean_path = CLEAN_DIR / filename

    rejected_path = REJECTED_DIR / filename

    df.to_parquet(clean_path, index=False)

    rejected.to_parquet(rejected_path, index=False)

    logger.info(f"Cleaned records saved: {len(df):,}")

    logger.info(f"Rejected records saved: {len(rejected):,}")

    logger.info(f"Cleaned file: {clean_path}")

    logger.info(f"Rejected file: {rejected_path}")

def run_cleaning():
    setup_logging()

    logger.info("Starting data cleaning pipeline")

    airports = pd.read_parquet(
        EXTRACTED_DIR / "airports_geolocation.parquet"
    )

    airports, rejected = clean_airports(airports)

    save_cleaned_data(
        airports, rejected, "airports_geolocation.parquet"
    )

    weather = pd.read_parquet(
        EXTRACTED_DIR / "weather_meteo_by_airport.parquet"
    )

    weather, rejected = clean_weather(weather, airports)

    rejected["time"] = rejected["time"].astype("string")

    save_cleaned_data(
        weather, rejected, "weather_meteo_by_airport.parquet"
    )

    del weather, rejected

    flight_datasets = {
        "Cancelled_Diverted_2023.parquet": True,
        "US_flights_2023.parquet": False
    }

    for filename, is_cancelled in flight_datasets.items():
        logger.info(f"Processing: {filename}")

        df = pd.read_parquet(EXTRACTED_DIR / filename)

        logger.info(f"Input records: {len(df):,}")

        df, rejected = clean_flights(
            df, airports, is_cancelled=is_cancelled
        )

        save_cleaned_data(df, rejected, filename)

        del df, rejected

    logger.info("Data cleaning pipeline completed successfully")


if __name__ == "__main__":
    run_cleaning()
