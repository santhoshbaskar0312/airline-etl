import plotly.express as px


WEEKDAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

TIME_PERIODS = [
    "Morning", "Afternoon", "Evening", "Night"
]

AGE_BANDS = [
    "0-5 years", "6-10 years",
    "11-20 years", "21+ years"
]


def airline_on_time_chart(df):

    return px.bar(
        df.sort_values("on_time_pct"),
        x="on_time_pct",
        y="Airline",
        orientation="h",
        title="On-Time Performance by Airline",
        labels={"on_time_pct": "On-Time Percentage (%)"},
        color="on_time_pct",
        color_continuous_scale="Blues"
    )


def airline_cancellation_chart(df):

    return px.bar(
        df.sort_values("cancellation_pct"),
        x="cancellation_pct",
        y="Airline",
        orientation="h",
        title="Cancellation Rate by Airline",
        labels={"cancellation_pct": "Cancellation Rate (%)"},
        color="cancellation_pct",
        color_continuous_scale="Reds"
    )


def daily_delay_chart(df):

    return px.line(
        df,
        x="FlightDate",
        y="delayed_flights",
        title="Daily Delayed Flights",
        labels={
            "FlightDate": "Date",
            "delayed_flights": "Delayed Flights"
        }
    )


def monthly_delay_chart(df):

    return px.line(
        df,
        x="month",
        y="delay_pct",
        markers=True,
        title="Monthly Delay Rate",
        labels={
            "month": "Month",
            "delay_pct": "Delay Rate (%)"
        }
    )


def weekday_time_heatmap(df):

    matrix = df.pivot(
        index="weekday_name",
        columns="time_of_day",
        values="delay_pct"
    )

    matrix = matrix.reindex(
        index=WEEKDAYS,
        columns=TIME_PERIODS
    )

    return px.imshow(
        matrix,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="YlOrRd",
        title="Delay Rate by Weekday and Departure Period",
        labels={
            "x": "Departure Period",
            "y": "Weekday",
            "color": "Delay Rate (%)"
        }
    )


def delay_cause_chart(df):

    columns = [
        "carrier_delay_pct",
        "weather_delay_pct",
        "nas_delay_pct",
        "security_delay_pct",
        "late_aircraft_delay_pct"
    ]

    chart_data = df.melt(
        id_vars="Airline",
        value_vars=columns,
        var_name="cause",
        value_name="percentage"
    )

    chart_data["cause"] = (
        chart_data["cause"]
        .str.replace("_delay_pct", "", regex=False)
        .str.replace("_", " ")
        .str.title()
    )

    return px.bar(
        chart_data,
        x="Airline",
        y="percentage",
        color="cause",
        barmode="stack",
        title="Delay Cause Contribution by Airline",
        labels={"percentage": "Contribution (%)"}
    )


def route_delay_chart(df, min_flights=500):

    top_routes = (
        df[df["completed_flights"] >= min_flights]
        .nlargest(15, "delay_pct")
        .sort_values("delay_pct")
    )

    return px.bar(
        top_routes,
        x="delay_pct",
        y="route",
        orientation="h",
        color="delay_pct",
        color_continuous_scale="Reds",
        title=f"Top 15 Routes by Delay Rate "
              f"(Minimum {min_flights} Completed Flights)",
        labels={"delay_pct": "Delay Rate (%)"}
    )


def airport_delay_map(df):

    return px.scatter_geo(
        df,
        lat="origin_latitude",
        lon="origin_longitude",
        hover_name="origin_airport_name",
        hover_data=["Dep_Airport", "origin_city"],
        size="total_flights",
        color="delay_pct",
        scope="usa",
        color_continuous_scale="YlOrRd",
        title="US Airport Delay Performance",
        labels={"delay_pct": "Delay Rate (%)"}
    )


def weather_delay_chart(df):

    return px.bar(
        df,
        x="weather_condition",
        y=["delay_pct", "cancellation_pct"],
        barmode="group",
        title="Flight Performance by Weather Condition",
        labels={
            "weather_condition": "Weather Condition",
            "value": "Percentage (%)",
            "variable": "Metric"
        }
    )


def delay_buildup_chart(df):

    return px.line(
        df,
        x="time_of_day",
        y=[
            "avg_departure_delay",
            "avg_arrival_delay"
        ],
        markers=True,
        category_orders={"time_of_day": TIME_PERIODS},
        title="Average Delays Throughout the Day",
        labels={
            "time_of_day": "Departure Period",
            "value": "Average Delay (Minutes)",
            "variable": "Delay Type"
        }
    )


def aircraft_age_chart(df):

    return px.line(
        df,
        x="aircraft_age_band",
        y="delay_pct",
        color="Airline",
        markers=True,
        category_orders={
            "aircraft_age_band": AGE_BANDS
        },
        title="Aircraft Age and Delay Rate by Airline",
        labels={
            "aircraft_age_band": "Aircraft Age",
            "delay_pct": "Delay Rate (%)"
        }
    )


def arrival_delay_boxplot(df):

    return px.box(
        df,
        x="Airline",
        y="Arr_Delay",
        points=False,
        title="Arrival Delay Distribution by Airline",
        labels={"Arr_Delay": "Arrival Delay (Minutes)"}
    )