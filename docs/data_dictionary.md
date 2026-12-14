# Airline ETL - Data Dictionary

## 1. Overview

This document describes the source datasets used in the
Airline ETL project, including column names, data types,
descriptions, units and missing-value handling.

## 2. Airport Geolocation Dataset

- Source file: airports_geolocation.csv
- Total records: 364
- Total columns: 7
- Primary key: IATA_CODE

| Column | Data Type | Description | Unit |
|---|---|---|---|
| IATA_CODE | String | Three-letter airport identifier | N/A |
| AIRPORT | String | Airport name | N/A |
| CITY | String | Airport city | N/A |
| STATE | String | State or territory abbreviation | N/A |
| COUNTRY | String | Country label | N/A |
| LATITUDE | Float64 | Airport latitude | Degrees |
| LONGITUDE | Float64 | Airport longitude | Degrees |

### Missing Value Handling

- No missing values were identified.
- Missing or invalid airport identifiers must be flagged.
- Invalid geographical coordinates must be flagged.

## 3. Weather Dataset

- Source file: weather_meteo_by_airport.csv
- Total records: 132,860
- Total columns: 10
- Composite key: airport_id and time

| Column | Data Type | Description | Unit |
|---|---|---|---|
| time | String | Weather observation date | YYYY-MM-DD |
| tavg | Float64 | Average temperature | Celsius |
| tmin | Float64 | Minimum temperature | Celsius |
| tmax | Float64 | Maximum temperature | Celsius |
| prcp | Float64 | Precipitation | mm |
| snow | Float64 | Snow depth | mm |
| wdir | Float64 | Wind direction | Degrees |
| wspd | Float64 | Wind speed | km/h |
| pres | Float64 | Atmospheric pressure | hPa |
| airport_id | String | Airport identifier | N/A |

### Missing Value Handling

- No missing values were identified.
- Missing weather measurements should remain null.
- Flag inconsistent temperature measurements.
- Do not replace missing weather measurements with zero.

### Data Quality Findings

- 358 records contain inconsistent temperature measurements.
- No duplicate airport-date combinations were identified.
- All airport identifiers match the airport lookup dataset.

Note: Weather units are assumed from standard Meteostat
conventions and require source documentation verification.

## 4. US Flights 2023 Dataset

- Source file: US_flights_2023.csv
- Total records: 6,743,404
- Total columns: 24
- Date range: 2023-01-01 to 2023-12-31
- Primary key: No unique flight identifier available.

| Column | Data Type | Description | Unit |
|---|---|---|---|
| FlightDate | String | Flight date | YYYY-MM-DD |
| Day_Of_Week | Int8 | Day of week, Monday=1 and Sunday=7 | N/A |
| Airline | String | Airline name | N/A |
| Tail_Number | String | Aircraft registration identifier | N/A |
| Dep_Airport | String | Departure airport code | N/A |
| Dep_CityName | String | Departure city name | N/A |
| DepTime_label | String | Departure time category | N/A |
| Dep_Delay | Int32 | Departure delay | Minutes |
| Dep_Delay_Tag | Int8 | Source departure delay indicator | 0 or 1 |
| Dep_Delay_Type | String | Source departure delay category | N/A |
| Arr_Airport | String | Arrival airport code | N/A |
| Arr_CityName | String | Arrival city name | N/A |
| Arr_Delay | Int32 | Arrival delay | Minutes |
| Arr_Delay_Type | String | Source arrival delay category | N/A |
| Flight_Duration | Int32 | Flight duration | Minutes |
| Distance_type | String | Flight distance category | N/A |
| Delay_Carrier | Int32 | Delay attributed to airline operations | Minutes |
| Delay_Weather | Int32 | Delay attributed to weather | Minutes |
| Delay_NAS | Int32 | National Airspace System delay | Minutes |
| Delay_Security | Int32 | Security-related delay | Minutes |
| Delay_LastAircraft | Int32 | Delay attributed to late-arriving aircraft | Minutes |
| Manufacturer | String | Aircraft manufacturer | N/A |
| Model | String | Aircraft model | N/A |
| Aicraft_age | Int16 | Aircraft age | Years |

### Missing Value Handling

- No explicit missing values were identified.
- Missing delay measurements should remain null.
- Missing aircraft information should remain null.
- Invalid dates and airport codes must be flagged.
- Zero flight duration must be flagged for investigation.

### Data Quality Findings

- 31 exact duplicate rows.
- Negative delays represent early departures or arrivals.
- Extreme delays exceeding 24 hours require flagging.
- Source delay category labels are inconsistent.
- Aircraft ages range from 1 to 57 years.
- Aicraft_age contains a spelling error in the column name.
- Exact departure times and numerical distances are unavailable.


## 5. Cancelled and Diverted Flights Dataset

- Source file: Cancelled_Diverted_2023.csv
- Total records: 104,488
- Total columns: 23
- Cancelled records: 87,936
- Diverted records: 16,552
- Primary key: No unique flight identifier available.

| Column | Data Type | Description | Unit |
|---|---|---|---|
| FlightDate | String | Flight date | YYYY-MM-DD |
| Day_Of_Week | Int8 | Day of week | 1-7 |
| Airline | String | Airline name | N/A |
| Tail_Number | String | Aircraft registration identifier | N/A |
| Cancelled | Float64 | Cancellation indicator | 0 or 1 |
| Diverted | Float64 | Diversion indicator | 0 or 1 |
| Dep_Airport | String | Departure airport code | N/A |
| Dep_CityName | String | Departure city name | N/A |
| DepTime_label | String | Departure time category | N/A |
| Dep_Delay | Float64 | Departure delay | Minutes |
| Dep_Delay_Tag | Int8 | Source departure delay indicator | 0 or 1 |
| Dep_Delay_Type | String | Source departure delay category | N/A |
| Arr_Airport | String | Intended arrival airport code | N/A |
| Arr_CityName | String | Intended arrival city name | N/A |
| Arr_Delay | Float64 | Arrival delay | Minutes |
| Arr_Delay_Type | String | Source arrival delay category | N/A |
| Flight_Duration | Float64 | Flight duration | Minutes |
| Distance_type | String | Flight distance category | N/A |
| Delay_Carrier | Float64 | Carrier-related delay | Minutes |
| Delay_Weather | Float64 | Weather-related delay | Minutes |
| Delay_NAS | Float64 | National Airspace System delay | Minutes |
| Delay_Security | Float64 | Security-related delay | Minutes |
| Delay_LastAircraft | Float64 | Late-arriving aircraft delay | Minutes |

### Missing Value Handling

- No explicit missing values were identified.
- Arrival delay and flight duration contain only zeros.
- These zeros are suspected placeholder values.
- Treat unavailable arrival measurements as null
  in the analytical dataset.
- Preserve the original raw values for reference.
- Investigate placeholder aircraft identifiers such as "0".
- Missing aircraft attributes after combining datasets
  should remain null.

### Data Quality Findings

- 945 exact duplicate rows.
- Cancellation and diversion flags are mutually exclusive.
- All airport identifiers match the airport lookup dataset.
- Maximum departure delay is 2,414 minutes.
- Departure delay category contains a spelling error.
- Duplicate removal may affect legitimate flight records
  because a unique flight identifier is unavailable.


## 6. January File

- Source file: maj us flight - january 2024.csv
- Total records: 527,197
- Total columns: 24
- Actual date range: 2023-01-01 to 2023-01-31

### Schema

The column names, data types, descriptions and units
are identical to the US Flights 2023 dataset documented
in Section 4.

### Missing Value Handling

- No explicit missing values were identified.
- The same missing-value rules as Section 4 apply.

### Data Quality Findings

- 3 exact duplicate rows.
- Filename incorrectly indicates January 2024.
- All records actually belong to January 2023.
- The dataset is identical to the January 2023
  subset of the main flight dataset.

### ETL Decision

Exclude this dataset from the main ETL pipeline
to prevent duplicate ingestion and double counting.

Retain the original raw file for reference.


## 7. General Data Limitations

- No unique flight identifier is available.
- Exact departure times are unavailable.
- Numerical flight distances are unavailable.
- Some source category labels are inconsistent.
- Placeholder zero values require careful interpretation.
- Source measurement definitions and units require
  documentation verification.
- Data types documented here represent the ingestion
  schema used during exploratory data analysis.