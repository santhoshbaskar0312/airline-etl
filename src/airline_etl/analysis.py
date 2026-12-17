import duckdb

from airline_etl.load import DB_PATH
from airline_etl.kpi import (
    calculate_airline_kpis,
    calculate_overall_kpis,
    add_delay_cause_percentages
)


PERFORMANCE_METRICS = """
    COUNT(*) AS total_flights,

    COUNT(*) FILTER (
        WHERE status IN ('on_time', 'delayed')
    ) AS completed_flights,

    COUNT(*) FILTER (
        WHERE status = 'delayed'
    ) AS delayed_flights,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'delayed'
        ) / NULLIF(COUNT(*) FILTER (
            WHERE status IN ('on_time', 'delayed')
        ), 0), 2
    ) AS delay_pct,

    ROUND(AVG(Arr_Delay), 2) AS avg_arrival_delay,

    ROUND(MEDIAN(Arr_Delay), 2) AS median_arrival_delay
"""


# 1. Airline performance

def airline_performance(conn):

    return calculate_airline_kpis(conn)


# 2. Airport performance

def airport_performance(conn):

    return conn.execute(f"""
        SELECT
            Dep_Airport,
            origin_airport_name,
            origin_city,
            origin_latitude,
            origin_longitude,
            {PERFORMANCE_METRICS}
        FROM flights
        GROUP BY
            Dep_Airport,
            origin_airport_name,
            origin_city,
            origin_latitude,
            origin_longitude
        ORDER BY delay_pct DESC
    """).df()


# 3. Route performance

def route_performance(conn):

    return conn.execute(f"""
        SELECT
            route,
            {PERFORMANCE_METRICS}
        FROM flights
        GROUP BY route
        ORDER BY delay_pct DESC
    """).df()


# 4. Temporal patterns

def daily_performance(conn):

    return conn.execute(f"""
        SELECT
            FlightDate,
            {PERFORMANCE_METRICS}
        FROM flights
        GROUP BY FlightDate
        ORDER BY FlightDate
    """).df()


def monthly_performance(conn):

    return conn.execute(f"""
        SELECT
            month,
            {PERFORMANCE_METRICS}
        FROM flights
        GROUP BY month
        ORDER BY month
    """).df()


def weekday_performance(conn):

    return conn.execute(f"""
        SELECT
            DAYNAME(FlightDate) AS weekday_name,
            {PERFORMANCE_METRICS}
        FROM flights
        GROUP BY weekday_name
        ORDER BY CASE weekday_name
            WHEN 'Monday' THEN 1
            WHEN 'Tuesday' THEN 2
            WHEN 'Wednesday' THEN 3
            WHEN 'Thursday' THEN 4
            WHEN 'Friday' THEN 5
            WHEN 'Saturday' THEN 6
            WHEN 'Sunday' THEN 7
        END
    """).df()


def weekday_time_performance(conn):

    return conn.execute(f"""
        SELECT
            DAYNAME(FlightDate) AS weekday_name,
            time_of_day,
            {PERFORMANCE_METRICS}
        FROM flights
        GROUP BY weekday_name, time_of_day
    """).df()


# 5. Delay causes

def delay_cause_analysis(conn):

    return add_delay_cause_percentages(
        calculate_overall_kpis(conn)
    )


def airline_delay_causes(conn):

    return add_delay_cause_percentages(
        calculate_airline_kpis(conn)
    )


# 6. Weather impact

def weather_performance(conn):

    return conn.execute(f"""
        SELECT
            CASE
                WHEN bad_weather = TRUE
                    THEN 'Bad Weather'
                WHEN bad_weather = FALSE
                    THEN 'Normal Weather'
                ELSE 'Unknown'
            END AS weather_condition,

            {PERFORMANCE_METRICS},

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE status = 'cancelled'
                ) / NULLIF(COUNT(*), 0), 2
            ) AS cancellation_pct

        FROM flights
        GROUP BY weather_condition
    """).df()


# 7. Delay buildup throughout the day

def time_of_day_performance(conn):

    return conn.execute(f"""
        SELECT
            time_of_day,
            {PERFORMANCE_METRICS},

            ROUND(
                AVG(Dep_Delay) FILTER (
                    WHERE status IN ('on_time', 'delayed')
                ), 2
            ) AS avg_departure_delay

        FROM flights
        GROUP BY time_of_day
        ORDER BY CASE time_of_day
            WHEN 'Morning' THEN 1
            WHEN 'Afternoon' THEN 2
            WHEN 'Evening' THEN 3
            WHEN 'Night' THEN 4
        END
    """).df()


# 8. Aircraft age analysis within airlines

def aircraft_age_performance(conn):

    return conn.execute(f"""
        SELECT
            Airline,
            aircraft_age_band,
            {PERFORMANCE_METRICS}
        FROM flights
        WHERE aircraft_age_band IS NOT NULL
        GROUP BY Airline, aircraft_age_band
        ORDER BY Airline,
            CASE aircraft_age_band
                WHEN '0-5 years' THEN 1
                WHEN '6-10 years' THEN 2
                WHEN '11-20 years' THEN 3
                WHEN '21+ years' THEN 4
            END
    """).df()


# Execute all analytical functions

def run_analysis():

    with duckdb.connect(
        str(DB_PATH), read_only=True
    ) as conn:

        results = {
            "airlines": airline_performance(conn),
            "airports": airport_performance(conn),
            "routes": route_performance(conn),
            "daily": daily_performance(conn),
            "monthly": monthly_performance(conn),
            "weekday": weekday_performance(conn),
            "weekday_time": weekday_time_performance(conn),
            "delay_causes": delay_cause_analysis(conn),
            "airline_causes": airline_delay_causes(conn),
            "weather": weather_performance(conn),
            "time_of_day": time_of_day_performance(conn),
            "aircraft_age": aircraft_age_performance(conn)
        }

    return results


if __name__ == "__main__":

    results = run_analysis()

    for name, df in results.items():

        print("\n" + "=" * 70)

        print(name.upper())

        print("=" * 70)

        print(df.head(10).to_string(index=False))

        print(f"Total result rows: {len(df)}")

    print("\nAll analytical queries completed successfully!")