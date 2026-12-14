# Airline ETL - Data Cleaning Rules

## 1. Objective

Ensure data quality, consistency and reliability before
transforming and loading data into the analytical layer.

## 2. Cleaning Rules

| Rule ID | Data Quality Issue | Cleaning Action |
|---|---|---|
| CR01 | Exact duplicate records | Remove exact duplicates and log removed counts. |
| CR02 | Invalid flight dates | Convert dates to datetime and reject invalid dates. |
| CR03 | Inconsistent airport codes | Strip whitespace and convert codes to uppercase. |
| CR04 | Unknown airport codes | Validate against the airport lookup and reject unmatched flight records. |
| CR05 | Negative flight delays | Retain negative delays because they represent early departures or arrivals. |
| CR06 | Extreme flight delays | Flag delays exceeding 1,440 minutes without automatically removing them. |
| CR07 | Invalid flight duration | Flag zero or negative durations in completed flights and set invalid durations to null. |
| CR08 | Placeholder arrival measurements | Convert unavailable arrival delays and flight durations to null for cancelled and diverted flights. |
| CR09 | Inconsistent delay categories | Derive standardized delay categories using numerical delay values. |
| CR10 | Inconsistent column names | Rename Aicraft_age to aircraft_age. |
| CR11 | Invalid weather temperatures | Flag inconsistent minimum, maximum and average temperatures. |
| CR12 | Duplicate weather keys | Validate uniqueness of airport_id and observation date before joining. |
| CR13 | Duplicate January dataset | Exclude the incorrectly labelled January 2024 file from ingestion. |
| CR14 | Missing aircraft information | Preserve missing aircraft attributes as null. |
| CR15 | Invalid flight status | Validate cancellation and diversion indicators and reject conflicting records. |
| CR16 | Inconsistent text values | Strip unnecessary whitespace and standardize category spelling. |
| CR17 | Placeholder aircraft identifiers | Treat confirmed placeholder identifiers as null. |

## 3. Data Quality Logging

The ETL pipeline should record:

- Input record counts.
- Output record counts.
- Duplicate records removed.
- Invalid records rejected.
- Reasons for rejection.
- Extreme delay records flagged.
- Inconsistent weather records flagged.
- Unmatched airport and weather records.
- Pipeline execution status.

## 4. Source Data Preservation

- Never modify original raw CSV files.
- Store cleaned data separately.
- Preserve rejected records with rejection reasons.
- Ensure repeated pipeline executions do not duplicate data.

## 5. Known Limitations

- Exact duplicate removal may remove legitimate flights
  because a unique flight identifier is unavailable.
- Exact departure times are unavailable, so HHMM and
  midnight rollover validation cannot be performed.
- Numerical flight distances are unavailable.
- Weather measurement definitions require verification.
- Extreme delay thresholds are project-defined quality
  checks rather than confirmed source-system limits.
- Placeholder values require cautious interpretation.