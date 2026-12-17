import duckdb
import pandas as pd
import streamlit as st
from io import BytesIO

from airline_etl.load import DB_PATH

from airline_etl.kpi import (
    calculate_overall_kpis,
    add_delay_cause_percentages
)

from airline_etl.analysis import (
    airline_performance,
    airport_performance,
    route_performance,
    daily_performance,
    monthly_performance,
    weekday_time_performance,
    airline_delay_causes,
    weather_performance,
    time_of_day_performance,
    aircraft_age_performance
)

from airline_etl.visualisations import (
    airline_on_time_chart,
    airline_cancellation_chart,
    daily_delay_chart,
    monthly_delay_chart,
    weekday_time_heatmap,
    delay_cause_chart,
    route_delay_chart,
    airport_delay_map,
    weather_delay_chart,
    delay_buildup_chart,
    aircraft_age_chart
)


# Page configuration

st.set_page_config(
    page_title="US Airline Performance Dashboard",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ US Airline Performance Dashboard")

st.caption(
    "2023 US Flight Operations and Delay Analysis"
)


# Database validation

if not DB_PATH.exists():

    st.error(
        "Database not found. Please run the ETL pipeline."
    )

    st.stop()


# Load filter options

@st.cache_data
def load_filter_options():

    with duckdb.connect(
        str(DB_PATH), read_only=True
    ) as conn:

        airlines = conn.execute("""
            SELECT DISTINCT Airline
            FROM flights
            WHERE Airline IS NOT NULL
            ORDER BY Airline
        """).df()["Airline"].tolist()

        airports = conn.execute("""
            SELECT DISTINCT Dep_Airport
            FROM flights
            WHERE Dep_Airport IS NOT NULL
            ORDER BY Dep_Airport
        """).df()["Dep_Airport"].tolist()

    return airlines, airports


airlines, airports = load_filter_options()


# Sidebar filters

st.sidebar.header("Dashboard Filters")

selected_airlines = st.sidebar.multiselect(
    "Select Airlines",
    options=airlines,
    default=[]
)

selected_airports = st.sidebar.multiselect(
    "Select Departure Airports",
    options=airports,
    default=[]
)

month_range = st.sidebar.slider(
    "Select Month Range",
    min_value=1,
    max_value=12,
    value=(1, 12)
)

st.sidebar.caption(
    "Leave airline and airport selections empty "
    "to include all available records."
)


# Filtered database connection

def create_filtered_connection(
    selected_airlines,
    selected_airports,
    month_range
):

    conn = duckdb.connect(":memory:")

    database_path = str(DB_PATH).replace("'", "''")

    conn.execute(
        f"ATTACH '{database_path}' "
        "AS source (READ_ONLY)"
    )

    conditions = [
        f"month BETWEEN {int(month_range[0])} "
        f"AND {int(month_range[1])}"
    ]

    if selected_airlines:

        conn.register(
            "airline_filter",
            pd.DataFrame({
                "Airline": selected_airlines
            })
        )

        conditions.append(
            "Airline IN "
            "(SELECT Airline FROM airline_filter)"
        )

    if selected_airports:

        conn.register(
            "airport_filter",
            pd.DataFrame({
                "Dep_Airport": selected_airports
            })
        )

        conditions.append(
            "Dep_Airport IN "
            "(SELECT Dep_Airport FROM airport_filter)"
        )

    where_clause = " AND ".join(conditions)

    conn.execute(f"""
        CREATE VIEW flights AS
        SELECT *
        FROM source.main.flights
        WHERE {where_clause}
    """)

    return conn


# Calculate filtered analytics

@st.cache_data(show_spinner="Calculating flight analytics...")
def load_dashboard_data(
    selected_airlines,
    selected_airports,
    month_range
):

    with create_filtered_connection(
        selected_airlines,
        selected_airports,
        month_range
    ) as conn:

        results = {

            "overall": add_delay_cause_percentages(
                calculate_overall_kpis(conn)
            ),

            "airlines": airline_performance(conn),

            "airports": airport_performance(conn),

            "routes": route_performance(conn),

            "daily": daily_performance(conn),

            "monthly": monthly_performance(conn),

            "weekday_time": weekday_time_performance(conn),

            "airline_causes": airline_delay_causes(conn),

            "weather": weather_performance(conn),

            "time_of_day": time_of_day_performance(conn),

            "aircraft_age": aircraft_age_performance(conn)

        }

        results["flight_records"] = conn.execute("""
            SELECT
                FlightDate,
                Airline,
                Dep_Airport,
                Arr_Airport,
                route,
                status,
                Dep_Delay,
                Arr_Delay,
                time_of_day,
                aircraft_age,
                bad_weather
            FROM flights
            LIMIT 1000
        """).df()

    return results


results = load_dashboard_data(
    selected_airlines,
    selected_airports,
    month_range
)


# KPI cards

overall = results["overall"].iloc[0]

if overall["total_flights"] == 0:

    st.warning(
        "No flights found for the selected filters."
    )

    st.stop()


def format_metric(value, suffix=""):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.2f}{suffix}"


st.subheader("Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Flights",
    f"{int(overall['total_flights']):,}"
)

col2.metric(
    "On-Time Rate",
    format_metric(overall["on_time_pct"], "%")
)

col3.metric(
    "Delay Rate",
    format_metric(overall["delayed_pct"], "%")
)

col4.metric(
    "Avg. Arrival Delay",
    format_metric(overall["avg_arrival_delay"], " min")
)

col5.metric(
    "Cancellation Rate",
    format_metric(overall["cancellation_pct"], "%")
)

st.divider()


# Dashboard tabs

tab1, tab2, tab3, tab4, tab5 = st.tabs([

    "Airline Performance",
    "Airport & Route Analysis",
    "Time Analysis",
    "Weather & Aircraft",
    "Flight Records"

])


# Airline performance

with tab1:

    st.subheader("Airline Performance Analysis")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            airline_on_time_chart(results["airlines"]),
            use_container_width=True
        )

    with col2:

        st.plotly_chart(
            airline_cancellation_chart(results["airlines"]),
            use_container_width=True
        )

    st.plotly_chart(
        delay_cause_chart(results["airline_causes"]),
        use_container_width=True
    )

    st.dataframe(
        results["airlines"],
        use_container_width=True
    )


# Airport and route analysis

with tab2:

    st.subheader("Airport and Route Performance")

    valid_airports = results["airports"].dropna(
        subset=[
            "origin_latitude",
            "origin_longitude",
            "delay_pct"
        ]
    )

    if not valid_airports.empty:

        st.plotly_chart(
            airport_delay_map(valid_airports),
            use_container_width=True
        )

    st.plotly_chart(
        route_delay_chart(results["routes"]),
        use_container_width=True
    )

    st.subheader("Top 10 Airports by Delay Rate")

    top_airports = results["airports"]

    top_airports = top_airports[
        top_airports["completed_flights"] >= 1000
    ].nlargest(10, "delay_pct")

    st.dataframe(
        top_airports,
        use_container_width=True
    )

    st.caption(
        "Airport rankings require at least "
        "1,000 completed flights. "
        "Route rankings require at least 500."
    )


# Temporal analysis

with tab3:

    st.subheader("Flight Delay Trends")

    st.plotly_chart(
        daily_delay_chart(results["daily"]),
        use_container_width=True
    )

    st.plotly_chart(
        monthly_delay_chart(results["monthly"]),
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            weekday_time_heatmap(
                results["weekday_time"]
            ),
            use_container_width=True
        )

    with col2:

        st.plotly_chart(
            delay_buildup_chart(
                results["time_of_day"]
            ),
            use_container_width=True
        )

    st.caption(
        "Departure periods are used because exact "
        "departure hours are unavailable."
    )


# Weather and aircraft analysis

with tab4:

    st.subheader("Weather and Aircraft Performance")

    st.plotly_chart(
        weather_delay_chart(results["weather"]),
        use_container_width=True
    )

    st.caption(
        "Daily airport weather indicates an association "
        "with flight performance, not proven causation."
    )

    st.plotly_chart(
        aircraft_age_chart(results["aircraft_age"]),
        use_container_width=True
    )

@st.cache_data
def convert_to_csv(df):

    return df.to_csv(index=False).encode("utf-8")


@st.cache_data
def convert_to_excel(df):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Flight Records",
            index=False
        )

        worksheet = writer.sheets["Flight Records"]

        worksheet.freeze_panes = "A2"

        worksheet.auto_filter.ref = worksheet.dimensions

        for column in worksheet.columns:

            max_length = max(
                len(str(cell.value))
                for cell in column
            )

            worksheet.column_dimensions[
                column[0].column_letter
            ].width = min(max_length + 3, 40)

    return output.getvalue()

# Filtered flight records

# Filtered flight records

with tab5:

    st.subheader("Filtered Flight Records")

    st.write(
        f"Matching flights: "
        f"{int(overall['total_flights']):,}"
    )

    st.caption(
        "Displaying and exporting up to 1,000 "
        "matching flight records."
    )

    flight_records = results["flight_records"]

    st.dataframe(
        flight_records,
        use_container_width=True
    )

    st.subheader("Download Flight Records")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="Download CSV",
            data=convert_to_csv(flight_records),
            file_name="filtered_flights.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            label="Download Excel",
            data=convert_to_excel(flight_records),
            file_name="filtered_flights.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            use_container_width=True
        )

# Footer

st.divider()

st.caption(
    "Airline ETL and Analysis Project | "
    "Python · DuckDB · Parquet · Plotly · Streamlit"
)