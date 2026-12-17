import pandas as pd

from airline_etl.transform import (
    combine_flights,
    add_flight_status,
    join_airport_data,
    join_destination_airport,
    join_weather_data,
    add_route,
    add_delay_flag,
    add_delay_band,
    add_date_features,
    add_time_features,
    add_distance_band,
    add_aircraft_age_band,
    add_bad_weather_flag
)


# Test 1: Combine flight datasets
def test_combine_flights():
    completed = pd.DataFrame({
        "Airline": ["Delta", "United"],
        "Cancelled": [0, 0],
        "Diverted": [0, 0]
    })

    cancelled = pd.DataFrame({
        "Airline": ["Southwest"],
        "Cancelled": [1],
        "Diverted": [0]
    })

    result = combine_flights(completed, cancelled)

    assert len(result) == 3
    assert result["Airline"].tolist() == [
        "Delta", "United", "Southwest"
    ]


# Test 2: Flight status classification
def test_add_flight_status():
    df = pd.DataFrame({
        "Arr_Delay": pd.Series(
            [10, 15, 25, pd.NA, pd.NA],
            dtype="Float64"
        ),
        "Cancelled": [0, 0, 0, 1, 0],
        "Diverted": [0, 0, 0, 0, 1]
    })

    result = add_flight_status(df)

    assert result["status"].tolist() == [
        "on_time",
        "delayed",
        "delayed",
        "cancelled",
        "diverted"
    ]


# Test 3: Origin airport join
def test_join_airport_data():
    flights = pd.DataFrame({
        "Dep_Airport": ["JFK", "LAX", "JFK"]
    })

    airports = pd.DataFrame({
        "IATA_CODE": ["JFK", "LAX"],
        "AIRPORT": ["John F Kennedy", "Los Angeles"],
        "CITY": ["New York", "Los Angeles"],
        "STATE": ["NY", "CA"],
        "COUNTRY": ["USA", "USA"],
        "LATITUDE": [40.64, 33.94],
        "LONGITUDE": [-73.78, -118.40]
    })

    result = join_airport_data(flights, airports)

    assert len(result) == 3
    assert result["origin_city"].tolist() == [
        "New York", "Los Angeles", "New York"
    ]
    assert result["origin_airport_name"].notna().all()


# Test 4: Destination airport join
def test_join_destination_airport():
    flights = pd.DataFrame({
        "Arr_Airport": ["LAX", "JFK"]
    })

    airports = pd.DataFrame({
        "IATA_CODE": ["JFK", "LAX"],
        "AIRPORT": ["John F Kennedy", "Los Angeles"],
        "CITY": ["New York", "Los Angeles"],
        "STATE": ["NY", "CA"],
        "COUNTRY": ["USA", "USA"],
        "LATITUDE": [40.64, 33.94],
        "LONGITUDE": [-73.78, -118.40]
    })

    result = join_destination_airport(flights, airports)

    assert len(result) == 2
    assert result["destination_city"].tolist() == [
        "Los Angeles", "New York"
    ]
    assert result["destination_airport_name"].notna().all()


# Test 5: Weather data join
def test_join_weather_data():
    flights = pd.DataFrame({
        "Dep_Airport": ["JFK", "JFK", "LAX"],
        "FlightDate": pd.to_datetime([
            "2023-01-01",
            "2023-01-02",
            "2023-01-01"
        ])
    })

    weather = pd.DataFrame({
        "airport_id": ["JFK", "JFK", "LAX"],
        "time": pd.to_datetime([
            "2023-01-01",
            "2023-01-02",
            "2023-01-01"
        ]),
        "tavg": [5.0, 8.0, 20.0],
        "prcp": [10.0, 0.0, 2.0]
    })

    result = join_weather_data(flights, weather)

    assert len(result) == 3
    assert result["tavg"].tolist() == [5.0, 8.0, 20.0]
    assert result["prcp"].tolist() == [10.0, 0.0, 2.0]


# Test 6: Route creation
def test_add_route():
    df = pd.DataFrame({
        "Dep_Airport": ["JFK", "LAX"],
        "Arr_Airport": ["LAX", "ORD"]
    })

    result = add_route(df)

    assert result["route"].tolist() == [
        "JFK-LAX", "LAX-ORD"
    ]


# Test 7: Delay flag classification
def test_add_delay_flag():
    df = pd.DataFrame({
        "Arr_Delay": pd.Series(
            [-5, 14, 15, 30, pd.NA],
            dtype="Float64"
        )
    })

    result = add_delay_flag(df)

    assert result["is_delayed_15"].iloc[:4].tolist() == [
        False, False, True, True
    ]
    assert pd.isna(result["is_delayed_15"].iloc[4])


# Test 8: Delay band classification
def test_add_delay_band():
    df = pd.DataFrame({
        "Arr_Delay": pd.Series(
            [-10, 14, 15, 30, 60, 120, pd.NA],
            dtype="Float64"
        )
    })

    result = add_delay_band(df)

    assert result["delay_band"].iloc[:6].tolist() == [
        "On Time",
        "On Time",
        "Minor",
        "Moderate",
        "Severe",
        "Extreme"
    ]
    assert pd.isna(result["delay_band"].iloc[6])


# Test 9: Date feature extraction
def test_add_date_features():
    df = pd.DataFrame({
        "FlightDate": pd.to_datetime([
            "2023-01-01",
            "2023-04-01",
            "2023-07-01",
            "2023-10-01"
        ])
    })

    result = add_date_features(df)

    assert result["month"].tolist() == [1, 4, 7, 10]

    assert result["day_of_week"].tolist() == [
        "Sunday", "Saturday", "Saturday", "Sunday"
    ]

    assert result["season"].tolist() == [
        "Winter", "Spring", "Summer", "Autumn"
    ]


# Test 10: Time-of-day features
def test_add_time_features():
    df = pd.DataFrame({
        "DepTime_label": [
            " morning ",
            "AFTERNOON",
            "evening",
            "Night"
        ]
    })

    result = add_time_features(df)

    assert result["time_of_day"].tolist() == [
        "Morning", "Afternoon", "Evening", "Night"
    ]

    assert result["dep_hour"].isna().all()


# Test 11: Distance band classification
def test_add_distance_band():
    df = pd.DataFrame({
        "Distance_type": [
            "Short Haul >1500Mi",
            "Medium Haul <3000Mi",
            "Long Haul <6000Mi"
        ]
    })

    result = add_distance_band(df)

    assert result["distance_band"].tolist() == [
        "Short Haul", "Medium Haul", "Long Haul"
    ]


# Test 12: Aircraft age classification
def test_add_aircraft_age_band():
    df = pd.DataFrame({
        "aircraft_age": pd.Series(
            [1, 5, 6, 10, 11, 20, 21, 40, pd.NA],
            dtype="Int16"
        )
    })

    result = add_aircraft_age_band(df)

    assert result["aircraft_age_band"].iloc[:8].tolist() == [
        "0-5 years",
        "0-5 years",
        "6-10 years",
        "6-10 years",
        "11-20 years",
        "11-20 years",
        "21+ years",
        "21+ years"
    ]

    assert pd.isna(result["aircraft_age_band"].iloc[8])


# Test 13: Bad weather identification
def test_add_bad_weather_flag():
    df = pd.DataFrame({
        "prcp": [0.0, 10.0, 0.0, 0.0],
        "snow": [0.0, 0.0, 5.0, 0.0],
        "wspd": [10.0, 10.0, 10.0, 40.0]
    })

    result = add_bad_weather_flag(df)

    assert result["bad_weather"].tolist() == [
        False, True, True, True
    ]