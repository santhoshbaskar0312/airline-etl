from pathlib import Path
from time import perf_counter
import logging
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted"
logger = logging.getLogger(__name__)

FLIGHT_DTYPES = {
    "FlightDate": "string",
    "Day_Of_Week": "Int8",
    "Airline": "string",
    "Tail_Number": "string",
    "Dep_Airport": "string",
    "Dep_CityName": "string",
    "DepTime_label": "string",
    "Dep_Delay": "Int32",
    "Dep_Delay_Tag": "Int8",
    "Dep_Delay_Type": "string",
    "Arr_Airport": "string",
    "Arr_CityName": "string",
    "Arr_Delay": "Int32",
    "Arr_Delay_Type": "string",
    "Flight_Duration": "Int32",
    "Distance_type": "string",
    "Delay_Carrier": "Int32",
    "Delay_Weather": "Int32",
    "Delay_NAS": "Int32",
    "Delay_Security": "Int32",
    "Delay_LastAircraft": "Int32",
    "Manufacturer": "string",
    "Model": "string",
    "Aicraft_age": "Int16"
}
CANCELLED_DTYPES = {
    "FlightDate": "string",
    "Day_Of_Week": "Int8",
    "Airline": "string",
    "Tail_Number": "string",
    "Cancelled": "float64",
    "Diverted": "float64",
    "Dep_Airport": "string",
    "Dep_CityName": "string",
    "DepTime_label": "string",
    "Dep_Delay": "float64",
    "Dep_Delay_Tag": "Int8",
    "Dep_Delay_Type": "string",
    "Arr_Airport": "string",
    "Arr_CityName": "string",
    "Arr_Delay": "float64",
    "Arr_Delay_Type": "string",
    "Flight_Duration": "float64",
    "Distance_type": "string",
    "Delay_Carrier": "float64",
    "Delay_Weather": "float64",
    "Delay_NAS": "float64",
    "Delay_Security": "float64",
    "Delay_LastAircraft": "float64"
}
AIRPORT_DTYPES = {
    "IATA_CODE": "string",
    "AIRPORT": "string",
    "CITY": "string",
    "STATE": "string",
    "COUNTRY": "string",
    "LATITUDE": "float64",
    "LONGITUDE": "float64"
}
WEATHER_DTYPES = {
    "time": "string",
    "tavg": "float64",
    "tmin": "float64",
    "tmax": "float64",
    "prcp": "float64",
    "snow": "float64",
    "wdir": "float64",
    "wspd": "float64",
    "pres": "float64",
    "airport_id": "string"
}
def read_csv(filename, dtypes):
    file_path = RAW_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Source file not found: {file_path}")

    df = pd.read_csv(file_path, dtype=dtypes)

    return df

def convert_to_parquet(filename, dtypes):
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    csv_path = RAW_DIR / filename
    parquet_path = EXTRACTED_DIR / Path(filename).with_suffix(".parquet")

    start = perf_counter()
    df = read_csv(filename, dtypes)
    csv_read_time = perf_counter() - start

    start = perf_counter()
    df.to_parquet(parquet_path, index=False)
    parquet_write_time = perf_counter() - start

    logger.info(f"Converted: {filename}")
    logger.info(f"Records: {len(df):,}")
    logger.info(f"CSV read time: {csv_read_time:.2f} seconds")
    logger.info(f"Parquet write time: {parquet_write_time:.2f} seconds")

    csv_size = csv_path.stat().st_size / (1024 ** 2)
    parquet_size = parquet_path.stat().st_size / (1024 ** 2)

    del df

    start = perf_counter()
    pd.read_parquet(parquet_path)
    parquet_read_time = perf_counter() - start

    logger.info(f"CSV size: {csv_size:.2f} MiB")
    logger.info(f"Parquet size: {parquet_size:.2f} MiB")
    logger.info(f"Parquet read time: {parquet_read_time:.2f} seconds")

    return parquet_path

def extract_all():
    datasets = {
        "airports_geolocation.csv": AIRPORT_DTYPES,
        "weather_meteo_by_airport.csv": WEATHER_DTYPES,
        "Cancelled_Diverted_2023.csv": CANCELLED_DTYPES,
        "US_flights_2023.csv": FLIGHT_DTYPES
    }

    for filename, dtypes in datasets.items():
        convert_to_parquet(filename, dtypes)
        logger.info("-" * 50)

if __name__ == "__main__":
    extract_all()