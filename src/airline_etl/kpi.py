import duckdb
import pandas as pd

from airline_etl.load import DB_PATH
from airline_etl.quality_report import REPORTS_DIR


KPI_PATH = REPORTS_DIR / "kpi_summary.xlsx"


KPI_METRICS = """
    COUNT(*) AS total_flights,

    COUNT(*) FILTER (
        WHERE status IN ('on_time', 'delayed')
    ) AS completed_flights,

    COUNT(*) FILTER (
        WHERE status = 'on_time'
    ) AS on_time_flights,

    COUNT(*) FILTER (
        WHERE status = 'delayed'
    ) AS delayed_flights,

    COUNT(*) FILTER (
        WHERE status = 'cancelled'
    ) AS cancelled_flights,

    COUNT(*) FILTER (
        WHERE status = 'diverted'
    ) AS diverted_flights,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'on_time'
        ) / NULLIF(COUNT(*) FILTER (
            WHERE status IN ('on_time', 'delayed')
        ), 0), 2
    ) AS on_time_pct,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'delayed'
        ) / NULLIF(COUNT(*) FILTER (
            WHERE status IN ('on_time', 'delayed')
        ), 0), 2
    ) AS delayed_pct,

    ROUND(AVG(Arr_Delay), 2) AS avg_arrival_delay,

    ROUND(MEDIAN(Arr_Delay), 2) AS median_arrival_delay,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'cancelled'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS cancellation_pct,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'diverted'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS diversion_pct,

    SUM(Delay_Carrier) AS carrier_delay_minutes,

    SUM(Delay_Weather) AS weather_delay_minutes,

    SUM(Delay_NAS) AS nas_delay_minutes,

    SUM(Delay_Security) AS security_delay_minutes,

    SUM(Delay_LastAircraft) AS late_aircraft_delay_minutes,

    SUM(
        COALESCE(Delay_Carrier, 0)
        + COALESCE(Delay_Weather, 0)
        + COALESCE(Delay_NAS, 0)
        + COALESCE(Delay_Security, 0)
        + COALESCE(Delay_LastAircraft, 0)
    ) AS total_cause_minutes
"""


def calculate_overall_kpis(conn):

    return conn.execute(f"""
        SELECT {KPI_METRICS}
        FROM flights
    """).df()


def calculate_airline_kpis(conn):

    return conn.execute(f"""
        SELECT Airline, {KPI_METRICS}
        FROM flights
        GROUP BY Airline
        ORDER BY on_time_pct DESC
    """).df()


def add_delay_cause_percentages(df):

    causes = [
        "carrier",
        "weather",
        "nas",
        "security",
        "late_aircraft"
    ]

    total = df["total_cause_minutes"].replace(
        0, float("nan")
    )

    for cause in causes:

        df[f"{cause}_delay_pct"] = (
            df[f"{cause}_delay_minutes"]
            / total * 100
        ).round(2)

    return df


def generate_kpi_report():

    with duckdb.connect(
        str(DB_PATH), read_only=True
    ) as conn:

        overall = add_delay_cause_percentages(
            calculate_overall_kpis(conn)
        )

        airlines = add_delay_cause_percentages(
            calculate_airline_kpis(conn)
        )

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with pd.ExcelWriter(
        KPI_PATH, engine="openpyxl"
    ) as writer:

        overall.to_excel(
            writer,
            sheet_name="Overall KPIs",
            index=False
        )

        airlines.to_excel(
            writer,
            sheet_name="Airline KPIs",
            index=False
        )

        for worksheet in writer.sheets.values():

            worksheet.freeze_panes = "B2"

            worksheet.auto_filter.ref = (
                worksheet.dimensions
            )

            for column in worksheet.columns:

                max_length = max(
                    len(str(cell.value))
                    if cell.value is not None else 0
                    for cell in column
                )

                worksheet.column_dimensions[
                    column[0].column_letter
                ].width = min(max_length + 3, 40)

    print(overall.T)

    print(f"KPI report generated: {KPI_PATH}")


if __name__ == "__main__":
    generate_kpi_report()