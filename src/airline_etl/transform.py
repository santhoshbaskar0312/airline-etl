import pandas as pd
import logging

from .clean import CLEAN_DIR, setup_logging

logger = logging.getLogger(__name__)


def combine_flights(completed, cancelled):
    logger.info(f"Completed flight records: {len(completed):,}")

    logger.info(f"Cancelled and diverted records: {len(cancelled):,}")

    flights = pd.concat(
        [completed, cancelled],
        ignore_index=True
    )

    expected_rows = len(completed) + len(cancelled)

    if len(flights) != expected_rows:
        raise ValueError("Flight row count mismatch after concatenation")

    logger.info(f"Combined flight records: {len(flights):,}")

    return flights

def add_flight_status(df):
    df["status"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    cancelled_mask = df["Cancelled"] == 1

    diverted_mask = df["Diverted"] == 1

    completed_mask = (
        (df["Cancelled"] == 0) &
        (df["Diverted"] == 0)
    )

    df.loc[cancelled_mask, "status"] = "cancelled"

    df.loc[diverted_mask, "status"] = "diverted"

    df.loc[
        completed_mask & (df["Arr_Delay"] >= 15),
        "status"
    ] = "delayed"

    df.loc[
        completed_mask & (df["Arr_Delay"] < 15),
        "status"
    ] = "on_time"

    if df["status"].isna().any():
        raise ValueError("Unclassified flight records found")

    logger.info(f"Flight status counts:\n{df['status'].value_counts()}")

    return df

def join_airport_data(df, airports):
    before = len(df)

    origin_airports = airports.rename(
        columns={
            "IATA_CODE": "Dep_Airport",
            "AIRPORT": "origin_airport_name",
            "CITY": "origin_city",
            "STATE": "origin_state",
            "COUNTRY": "origin_country",
            "LATITUDE": "origin_latitude",
            "LONGITUDE": "origin_longitude"
        }
    )

    df = df.merge(
        origin_airports,
        on="Dep_Airport",
        how="left",
        validate="many_to_one"
    )

    if len(df) != before:
        raise ValueError("Row count changed after airport join")

    logger.info(f"Airport join completed: {len(df):,} records")

    return df

def join_destination_airport(df, airports):
    before = len(df)

    destination_airports = airports.rename(
        columns={
            "IATA_CODE": "Arr_Airport",
            "AIRPORT": "destination_airport_name",
            "CITY": "destination_city",
            "STATE": "destination_state",
            "COUNTRY": "destination_country",
            "LATITUDE": "destination_latitude",
            "LONGITUDE": "destination_longitude"
        }
    )

    df = df.merge(
        destination_airports,
        on="Arr_Airport",
        how="left",
        validate="many_to_one"
    )

    if len(df) != before:
        raise ValueError("Row count changed after destination airport join")

    logger.info(f"Destination airport join completed: {len(df):,} records")

    return df

def join_weather_data(df, weather):
    before = len(df)

    weather = weather.rename(
        columns={
            "airport_id": "Dep_Airport",
            "time": "FlightDate"
        }
    )

    df = df.merge(
        weather,
        on=["Dep_Airport", "FlightDate"],
        how="left",
        validate="many_to_one",
        indicator="_weather_match"
    )

    if len(df) != before:
        raise ValueError("Row count changed after weather join")

    unmatched = (df["_weather_match"] == "left_only").sum()

    logger.info(f"Unmatched weather records: {unmatched:,}")

    df = df.drop(columns=["_weather_match"])

    logger.info(f"Weather join completed: {len(df):,} records")

    return df

def add_route(df):
    df["route"] = (
        df["Dep_Airport"] + "-" + df["Arr_Airport"]
    )

    return df

def add_delay_flag(df):
    df["is_delayed_15"] = (
        df["Arr_Delay"] >= 15
    ).astype("boolean")

    return df

def add_delay_band(df):
    df["delay_band"] = pd.cut(
        df["Arr_Delay"],
        bins=[float("-inf"), 15, 30, 60, 120, float("inf")],
        labels=["On Time", "Minor", "Moderate", "Severe", "Extreme"],
        right=False
    )

    return df

def add_date_features(df):
    df["day_of_week"] = df["FlightDate"].dt.day_name()

    df["month"] = df["FlightDate"].dt.month

    season_mapping = {
        12: "Winter",
        1: "Winter",
        2: "Winter",
        3: "Spring",
        4: "Spring",
        5: "Spring",
        6: "Summer",
        7: "Summer",
        8: "Summer",
        9: "Autumn",
        10: "Autumn",
        11: "Autumn"
    }

    df["season"] = df["month"].map(season_mapping)

    return df

def add_time_features(df):
    df["time_of_day"] = (
        df["DepTime_label"].str.strip().str.title()
    )

    df["dep_hour"] = pd.Series(
        pd.NA,
        index=df.index,
        dtype="Int8"
    )

    logger.info("Exact departure hour unavailable in source data")

    return df

def add_distance_band(df):
    df["distance_band"] = (
        df["Distance_type"]
        .str.strip()
        .str.split()
        .str[:2]
        .str.join(" ")
    )

    return df

def add_aircraft_age_band(df):
    df["aircraft_age_band"] = pd.cut(
        df["aircraft_age"],
        bins=[0, 6, 11, 21, float("inf")],
        labels=[
            "0-5 years",
            "6-10 years",
            "11-20 years",
            "21+ years"
        ],
        right=False
    )

    return df

def add_bad_weather_flag(df):
    heavy_rain = df["prcp"].astype("Float64") >= 10

    snow_present = df["snow"].astype("Float64") > 0

    strong_wind = df["wspd"].astype("Float64") >= 40

    df["bad_weather"] = (
        heavy_rain | snow_present | strong_wind
    )

    return df

def run_transform():
    setup_logging()

    logger.info("Starting data transformation")

    completed = pd.read_parquet(
        CLEAN_DIR / "US_flights_2023.parquet"
    )

    cancelled = pd.read_parquet(
        CLEAN_DIR / "Cancelled_Diverted_2023.parquet"
    )

    airports = pd.read_parquet(
        CLEAN_DIR / "airports_geolocation.parquet"
    )

    weather = pd.read_parquet(
        CLEAN_DIR / "weather_meteo_by_airport.parquet"
    )

    flights = combine_flights(completed, cancelled)

    del completed, cancelled

    flights = add_flight_status(flights)

    flights = join_airport_data(flights, airports)
    flights = join_destination_airport(flights, airports)
    flights = join_weather_data(flights, weather)

    flights = add_route(flights)
    flights = add_delay_flag(flights)
    flights = add_delay_band(flights)
    flights = add_date_features(flights)
    flights = add_time_features(flights)
    flights = add_distance_band(flights)
    flights = add_aircraft_age_band(flights)
    flights = add_bad_weather_flag(flights)

    logger.info(f"Transformed records: {len(flights):,}")
    logger.info(f"Total columns: {len(flights.columns)}")
    logger.info("Data transformation completed")

    return flights

if __name__ == "__main__":
    flights = run_transform()
    