# Airline ETL and Analysis — Preparation Questions

**Name:** Santhosh Baskar

**Role:** AWS Data Engineer Trainee

**Organisation:** Qentelli Solutions

# Basic Questions

## ETL and Data Concepts

### Q1. What do E, T and L stand for in ETL, and how is ELT different?

ETL stands for Extract, Transform and Load.

- Extract: Collect data from source systems such as CSV files, APIs or databases.
- Transform: Clean, validate, standardise and enrich the extracted data.
- Load: Store the transformed data in a target database or storage system.

ELT stands for Extract, Load and Transform. In ELT, raw data is loaded into the target system before transformation takes place.

ETL transforms data before loading, whereas ELT transforms data after loading.

**Project example:** We extracted airline CSV files, cleaned and transformed them using Pandas, and loaded the curated data into Parquet and DuckDB.

### Q2. What is the difference between structured, semi-structured and unstructured data? Give one example of each.

| Data type | Description | Example |
|---|---|---|
| Structured | Organised using a predefined schema | Relational database table |
| Semi-structured | Contains keys, tags or metadata without a rigid tabular structure | JSON |
| Unstructured | Does not follow a predefined tabular schema | Image or video |

**Project example:** Our airline CSV datasets contain structured data because they follow a defined row-and-column format. Our generated EDA JSON report is an example of semi-structured data.

### Q3. What is EDA, and what would you check first in a new dataset?

Exploratory Data Analysis is the process of examining a dataset to understand its structure, quality, distributions and relationships before processing or analysing it.

Initial checks include:

- Dataset shape and column names.
- Data types.
- Missing values.
- Duplicate records.
- Statistical distributions.
- Invalid values and outliers.

```python
df.head()
df.shape
df.info()
df.describe()
df.isna().sum()
df.duplicated().sum()
```

**Project example:** During EDA, we discovered that the January 2024-labelled dataset actually contained duplicate January 2023 records. We excluded it to prevent double-counting.

### Q4. What are a primary key and a foreign key? How would you join a flights table to an airports table?

A primary key uniquely identifies each record in a table and cannot contain null values.

A foreign key references a key in another table and establishes a relationship between tables.

In our project, `IATA_CODE` uniquely identifies airports, while `Dep_Airport` in the flights dataset acts as a logical foreign key.

```python
result = flights.merge(
    airports,
    left_on="Dep_Airport",
    right_on="IATA_CODE",
    how="left",
    validate="many_to_one"
)
```

A left join preserves all flight records while adding matching airport information.

The source flight dataset does not provide a unique flight identifier.

### Q5. Why might you save data as Parquet instead of CSV?

CSV is a row-oriented text format, whereas Parquet is a binary columnar storage format.

Advantages of Parquet include:

- Efficient compression.
- Preservation of data types.
- Reduced storage requirements.
- Column pruning.
- Predicate pushdown when supported by the query engine.
- Efficient analytical queries.

```python
df.to_parquet("flights.parquet", index=False)

df = pd.read_parquet("flights.parquet")
```

**Project example:** Our main flight CSV was approximately 1,098.56 MiB. After conversion to Parquet, its size decreased to 68.92 MiB, representing approximately 93.7% storage reduction.

## Jupyter, Pandas and NumPy

### Q6. Why use a Jupyter notebook for EDA, and why shouldn't a production pipeline live in a notebook?

Jupyter notebooks are useful for interactive exploration, experimentation, visualisation and inspecting intermediate results.

However, production pipelines should generally use reusable Python modules because they provide better support for:

- Automated execution.
- Testing.
- Logging.
- Exception handling.
- Version control.
- Reproducibility.

**Project example:** We explored our datasets in `01_eda.ipynb` and moved reusable processing logic into the `airline_etl` Python package.

The complete pipeline can be executed using:

```bash
python -m airline_etl.run
```

### Q7. What is the difference between a Pandas Series and a DataFrame?

A Series is a one-dimensional labelled data structure.

A DataFrame is a two-dimensional labelled data structure containing rows and columns.

```python
import pandas as pd

series = pd.Series([10, 20, 30])

df = pd.DataFrame({
    "Airline": ["Delta", "United"],
    "Delay": [10, 20]
})
```

Selecting one column generally returns a Series:

```python
df["Delay"]
```

Selecting multiple columns returns a DataFrame:

```python
df[["Airline", "Delay"]]
```

### Q8. How do you find and handle missing values? When is dropping rows a bad idea?

Missing values can be detected using `isna()` and handled using `dropna()` or `fillna()` depending on their business meaning.

```python
df.isna().sum()

df.dropna(subset=["FlightDate"])

df["Delay"] = df["Delay"].fillna(0)
```

Filling missing values with zero is appropriate only when zero has a valid business meaning.

Dropping rows is a bad idea when missing information is expected, when records contain other valuable information or when removal introduces bias.

**Project example:** Cancelled and diverted flights do not have meaningful arrival delays for the originally intended journey. We retained those records and represented unavailable arrival delay and duration values as null rather than deleting the flights.

### Q9. Explain loc vs iloc with an example.

`loc` selects data using index labels, column names or Boolean conditions.

`iloc` selects data using integer positions.

```python
df.loc[0, "Airline"]

df.iloc[0, 0]
```

Conditional selection using `loc`:

```python
df.loc[df["Arr_Delay"] >= 15]
```

Selecting the first five rows using `iloc`:

```python
df.iloc[:5]
```

### Q10. How do groupby and agg work? Write code for the average delay per airline.

`groupby()` divides records into groups based on one or more columns.

`agg()` applies aggregation functions to each group.

```python
result = flights.groupby("Airline").agg(
    average_delay=("Arr_Delay", "mean"),
    median_delay=("Arr_Delay", "median"),
    total_records=("Airline", "size")
)

print(result)
```

This produces summary statistics for each airline.

**Project example:** We performed equivalent grouped aggregations using DuckDB SQL to calculate airline performance indicators efficiently.

### Q11. What is the difference between merge, join and concat? What do inner, left and outer joins return?

- `merge()`: Combines DataFrames using matching columns or keys.
- `join()`: Combines DataFrames, commonly using their indexes.
- `concat()`: Combines DataFrames along rows or columns.

```python
combined = pd.concat(
    [completed_flights, cancelled_flights],
    ignore_index=True
)
```

Join types:

| Join | Result |
|---|---|
| Inner | Only matching records from both tables |
| Left | All left-table records and matching right-table records |
| Outer | All records from both tables |

**Project example:** We used concatenation to combine completed, cancelled and diverted flights. We used left joins to enrich flights with airport and weather information.

## Visualisation

### Q12. When should you use a bar chart, line chart, histogram, box plot and scatter plot?

| Chart | Purpose | Airline example |
|---|---|---|
| Bar chart | Compare categories | On-time rates by airline |
| Line chart | Analyse trends over time | Daily flight delays |
| Histogram | Examine numerical distributions | Arrival delay distribution |
| Box plot | Compare medians, spread and outliers | Delay distribution by airline |
| Scatter plot | Examine relationships between numerical variables | Aircraft age versus arrival delay |

The chart type should be selected according to the analytical question and the characteristics of the data.

### Q13. What is the difference between Matplotlib, Seaborn and Plotly?

Matplotlib is a general-purpose visualisation library that provides detailed control over charts.

Seaborn is built on Matplotlib and provides convenient statistical visualisations and attractive default styling.

Plotly provides interactive visualisations with features such as hover tooltips, zooming and panning.

**Project example:** We used statistical charts during EDA and selected Plotly for our reusable analytical charts and Streamlit dashboard because of its interactive capabilities.

# Advanced Questions

### Q14. Your CSV is 3 GB and Pandas runs out of memory. Name three ways to handle it.

1. Process the CSV in smaller chunks using `chunksize`.
2. Use appropriate data types and load only required columns using `dtype` and `usecols`.
3. Use memory-efficient analytical tools such as DuckDB or Polars.

Example of chunk processing:

```python
for chunk in pd.read_csv(
    "flights.csv",
    chunksize=100000
):
    print(len(chunk))
```

Example of selecting required columns:

```python
df = pd.read_csv(
    "flights.csv",
    usecols=["Airline", "Arr_Delay"],
    dtype={
        "Airline": "string",
        "Arr_Delay": "Int32"
    }
)
```

DuckDB can also query CSV or Parquet files without loading the entire dataset into a Pandas DataFrame.

For substantially larger workloads, distributed processing frameworks such as Apache Spark can be considered.

### Q15. What is vectorisation, and why is df.apply with a Python function slower than column arithmetic?

Vectorisation performs operations on entire arrays or columns rather than explicitly processing individual records in Python.

Vectorised operations often use optimised low-level implementations, reducing Python function-call overhead.

Non-vectorised example:

```python
df["delay_hours"] = df["Arr_Delay"].apply(
    lambda x: x / 60
)
```

Vectorised example:

```python
df["delay_hours"] = df["Arr_Delay"] / 60
```

**Project example:** We used vectorised Boolean conditions to classify flight delays and identify adverse weather conditions.

### Q16. Mean vs median: which better describes flight delays, and why? What does a skewed distribution mean?

The mean is the arithmetic average of all values.

The median is the middle value when observations are sorted.

Flight delays often have a right-skewed distribution because a small number of extremely delayed flights can increase the mean significantly.

For example:

```python
delays = pd.Series([0, 5, 10, 15, 900])

print(delays.mean())    # 186
print(delays.median())  # 10
```

The median better represents a typical flight when extreme delays are present. The mean remains useful for understanding overall delay burden.

**Project result:** Our average arrival delay was 6.63 minutes, while the median was -6 minutes.

### Q17. How would you detect outliers using IQR or z-score? Should a 900-minute delay be removed or kept?

The Interquartile Range method identifies potential outliers using:

IQR = Q3 - Q1

Lower boundary = Q1 - 1.5 × IQR

Upper boundary = Q3 + 1.5 × IQR

```python
q1 = df["Arr_Delay"].quantile(0.25)
q3 = df["Arr_Delay"].quantile(0.75)

iqr = q3 - q1

outliers = df[
    (df["Arr_Delay"] < q1 - 1.5 * iqr) |
    (df["Arr_Delay"] > q3 + 1.5 * iqr)
]
```

The z-score measures how many standard deviations a value is from the mean. Values with an absolute z-score greater than three are commonly flagged for investigation.

A 900-minute delay should not automatically be removed because it may represent a genuine operational disruption.

**Project example:** We retained extreme delays and flagged delays exceeding 1,440 minutes for investigation.

### Q18. What is the difference between a delayed, cancelled and diverted flight, and why must they be analysed separately?

A delayed flight completes its journey but arrives later than the defined delay threshold.

A cancelled flight does not operate as scheduled.

A diverted flight is redirected to an airport other than its originally intended destination.

In our project:

- On-time flight: Arrival delay below 15 minutes.
- Delayed flight: Arrival delay of 15 minutes or more.
- Cancelled flight: Cancellation indicator equals one.
- Diverted flight: Diversion indicator equals one.

Cancelled and diverted flights must be analysed separately because their arrival delays may be unavailable or incomparable with completed flights.

On-time and delay rates use completed flights as the denominator. Cancellation and diversion rates use total flight records.

### Q19. Times like 1430 stored as integers: how would you turn them into proper datetimes? What goes wrong with flights that land after midnight?

An HHMM integer can be separated into hours and minutes using integer division and modulo operations.

```python
time_value = 1430

hours = time_value // 100
minutes = time_value % 100

print(hours, minutes)
# 14 30
```

Combine the time with the flight date:

```python
flight_date = pd.Timestamp("2023-01-01")

departure = flight_date + pd.Timedelta(
    hours=hours,
    minutes=minutes
)
```

A value of 2400 represents midnight at the beginning of the following day. Invalid hour or minute values must be validated.

Flights arriving after midnight require the correct arrival date. Otherwise, duration calculations may incorrectly produce negative values.

Time zones must also be considered when calculating flight durations.

**Project limitation:** Our actual dataset provides departure-period labels rather than exact HHMM timestamps. Therefore, exact departure hours could not be derived reliably.

### Q20. What is a data-quality check, and how would you write one as a pytest test?

A data-quality check verifies whether data satisfies expected business rules and technical requirements.

Examples include:

- Valid data types.
- Unique reference keys.
- Valid airport codes.
- Acceptable flight statuses.
- Consistent row counts after joins.

```python
import pandas as pd

def test_airport_codes_are_valid():

    airports = pd.DataFrame({
        "IATA_CODE": ["JFK", "LAX", "ORD"]
    })

    assert airports["IATA_CODE"].str.fullmatch(
        r"[A-Z]{3}"
    ).all()

    assert airports["IATA_CODE"].is_unique
```

**Project example:** Our project passed 31 automated tests covering cleaning, transformation and curated dataset validation.

### Q21. What makes a pipeline idempotent, and why does it matter when you re-run it?

An idempotent pipeline produces the same logical result when executed repeatedly with the same input data.

It should not introduce duplicate records or unintended changes during reruns.

Common techniques include:

- Overwriting deterministic output files.
- Replacing tables instead of repeatedly appending.
- Deduplicating records.
- Using upsert or merge operations for incremental processing.

```sql
CREATE OR REPLACE TABLE flights AS
SELECT *
FROM read_parquet('flights.parquet');
```

**Project example:** We reran the ETL pipeline and compared the curated record count and aggregate row hash before and after execution. Both remained unchanged, providing evidence of idempotency for the tested input.

### Q22. Correlation vs causation: if delays rise on rainy days, what else might explain it?

Correlation means two variables are associated.

Causation means a change in one variable directly produces a change in another.

Flight delays during rainy days may also be influenced by:

- Airport congestion.
- Seasonal travel demand.
- Airline scheduling.
- Air traffic restrictions.
- Aircraft availability.
- Existing operational disruptions.

**Project example:** Our bad-weather group recorded a delay rate of 30.67%, compared with 19.45% during normal weather.

This demonstrates an association but does not prove that weather caused every observed delay.

### Q23. How would you design a star schema for this flight data?

A star schema contains a central fact table connected to surrounding dimension tables.

The fact table stores measurable business events. Dimension tables provide descriptive information used for filtering, grouping and analysis.

**Fact table: Fact_Flights**

- Flight_Key
- Date_Key
- Airline_Key
- Origin_Airport_Key
- Destination_Airport_Key
- Aircraft_Key
- Departure_Delay
- Arrival_Delay
- Flight_Duration
- Cancellation_Flag
- Diversion_Flag
- Delay_Cause_Minutes

**Dimension tables:**

- Dim_Date: Date, weekday, month, quarter and year.
- Dim_Airline: Airline identifier and airline name.
- Dim_Airport: Airport code, name, city, state, latitude and longitude.
- Dim_Aircraft: Aircraft identifier, tail number, manufacturer and model.

Airport weather can be represented in a separate Fact_Airport_Weather table at airport-and-date grain, sharing the airport and date dimensions.

```text
                  Dim_Date
                      |
Dim_Airline ---- Fact_Flights ---- Dim_Aircraft
                   /       \
          Dim_Airport     Dim_Airport
             Origin       Destination
```

The airport dimension plays two roles: departure airport and arrival airport.

A generated surrogate flight key could identify individual curated rows, but it would not resolve the absence of a reliable unique flight identifier in the source data.

**Project implementation:** Our current project uses a denormalised curated DuckDB table for local analytical processing. The star schema is a proposed dimensional design for future data warehouse implementation.