import pandas as pd

from airline_etl.clean import (
    remove_duplicates,
    standardise_airport_codes,
    clean_dates,
    clean_airport_codes,
    clean_flight_duration,
    flag_extreme_delays,
    validate_status_flags,
    clean_cancelled_diverted,
    clean_weather_temperature,
    validate_weather_keys
)


# Test 1: Duplicate removal
def test_remove_duplicates():
    df = pd.DataFrame({
        "Airline": ["Delta", "Delta", "United"],
        "Dep_Airport": ["JFK", "JFK", "LAX"]
    })

    result = remove_duplicates(df)

    assert len(result) == 2
    assert result.duplicated().sum() == 0


# Test 2: Airport code standardisation
def test_standardise_airport_codes():
    df = pd.DataFrame({
        "Dep_Airport": [" jfk ", "lax", "ORD"],
        "Arr_Airport": [" lax ", "ord", "jfk"]
    })

    result = standardise_airport_codes(
        df, ["Dep_Airport", "Arr_Airport"]
    )

    assert result["Dep_Airport"].tolist() == ["JFK", "LAX", "ORD"]
    assert result["Arr_Airport"].tolist() == ["LAX", "ORD", "JFK"]


# Test 3: Invalid date rejection
def test_clean_dates():
    df = pd.DataFrame({
        "FlightDate": [
            "2023-01-15",
            "invalid_date",
            "2023-06-20"
        ]
    })

    cleaned, rejected = clean_dates(df, "FlightDate")

    assert len(cleaned) == 2
    assert len(rejected) == 1
    assert cleaned["FlightDate"].notna().all()
    assert pd.api.types.is_datetime64_any_dtype(
        cleaned["FlightDate"]
    )
    assert rejected["rejection_reason"].iloc[0] == "Invalid date"


# Test 4: Unknown airport rejection
def test_clean_airport_codes():
    airports = pd.DataFrame({
        "IATA_CODE": ["JFK", "LAX", "ORD"]
    })

    df = pd.DataFrame({
        "Dep_Airport": ["JFK", "XXX", "ORD"],
        "Arr_Airport": ["LAX", "ORD", "YYY"]
    })

    cleaned, rejected = clean_airport_codes(df, airports)

    assert len(cleaned) == 1
    assert len(rejected) == 2
    assert cleaned["Dep_Airport"].isin(airports["IATA_CODE"]).all()
    assert cleaned["Arr_Airport"].isin(airports["IATA_CODE"]).all()


# Test 5: Invalid flight duration
def test_clean_flight_duration():
    df = pd.DataFrame({
        "Flight_Duration": [120, 0, -10, 180]
    })

    result = clean_flight_duration(df)

    assert len(result) == 4
    assert result["invalid_flight_duration"].tolist() == [
        False, True, True, False
    ]
    assert result["Flight_Duration"].isna().sum() == 2
    assert result["Flight_Duration"].dropna().tolist() == [120, 180]


# Test 6: Extreme delay identification
def test_flag_extreme_delays():
    df = pd.DataFrame({
        "Dep_Delay": [-10, 30, 1440, 1500],
        "Arr_Delay": [-5, 60, 1600, 1440]
    })

    result = flag_extreme_delays(df)

    assert result["extreme_dep_delay"].tolist() == [
        False, False, False, True
    ]
    assert result["extreme_arr_delay"].tolist() == [
        False, False, True, False
    ]
    assert result["Dep_Delay"].tolist() == [-10, 30, 1440, 1500]
    assert result["Arr_Delay"].tolist() == [-5, 60, 1600, 1440]


# Test 7: Invalid flight status rejection
def test_validate_status_flags():
    df = pd.DataFrame({
        "Cancelled": [1, 0, 1, 0, 2],
        "Diverted": [0, 1, 1, 0, 0]
    })

    cleaned, rejected = validate_status_flags(df)

    assert len(cleaned) == 2
    assert len(rejected) == 3
    assert cleaned["Cancelled"].tolist() == [1, 0]
    assert cleaned["Diverted"].tolist() == [0, 1]


# Test 8: Cancelled and diverted flight handling
def test_clean_cancelled_diverted():
    df = pd.DataFrame({
        "Cancelled": [1, 0],
        "Diverted": [0, 1],
        "Arr_Delay": [0, 0],
        "Flight_Duration": [0, 0],
        "Dep_Delay": [20, 30]
    })

    result = clean_cancelled_diverted(df)

    assert len(result) == 2
    assert result["Arr_Delay"].isna().all()
    assert result["Flight_Duration"].isna().all()
    assert result["Dep_Delay"].tolist() == [20, 30]


# Test 9: Weather temperature validation
def test_clean_weather_temperature():
    df = pd.DataFrame({
        "tmin": [10.0, 30.0, 10.0],
        "tmax": [25.0, 20.0, 20.0],
        "tavg": [18.0, 25.0, 35.0]
    })

    result = clean_weather_temperature(df)

    assert len(result) == 3
    assert result["invalid_weather_temperature"].tolist() == [
        False, True, True
    ]


# Test 10: Duplicate weather key validation
def test_validate_weather_keys():
    df = pd.DataFrame({
        "airport_id": ["JFK", "JFK", "LAX"],
        "time": pd.to_datetime([
            "2023-01-01",
            "2023-01-01",
            "2023-01-01"
        ])
    })

    cleaned, rejected = validate_weather_keys(df)

    assert len(cleaned) == 1
    assert len(rejected) == 2
    assert cleaned.duplicated(
        subset=["airport_id", "time"]
    ).sum() == 0
    assert cleaned["airport_id"].tolist() == ["LAX"]