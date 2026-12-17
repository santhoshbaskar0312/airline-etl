import duckdb
from pathlib import Path

from airline_etl.load import DB_PATH, FLIGHTS_PATH
from airline_etl.clean import CLEAN_DIR


# Test 1: Output files exist
def test_output_files_exist():
    assert DB_PATH.exists()
    assert FLIGHTS_PATH.exists()


# Test 2: Parquet and DuckDB row count consistency
def test_row_count_consistency():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        db_count = conn.execute(
            "SELECT COUNT(*) FROM flights"
        ).fetchone()[0]

        parquet_count = conn.execute(
            "SELECT COUNT(*) FROM read_parquet(?)",
            [str(FLIGHTS_PATH)]
        ).fetchone()[0]

    assert db_count == parquet_count
    assert db_count > 0


# Test 3: Expected flight count after joins
def test_expected_flight_count():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM flights"
        ).fetchone()[0]

    assert count == 6846916


# Test 4: Valid departure and arrival airports
def test_valid_airport_codes():
    airport_path = CLEAN_DIR / "airports_geolocation.parquet"

    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        invalid_count = conn.execute("""
            SELECT COUNT(*)
            FROM flights AS f
            LEFT JOIN read_parquet(?) AS origin
                ON f.Dep_Airport = origin.IATA_CODE
            LEFT JOIN read_parquet(?) AS destination
                ON f.Arr_Airport = destination.IATA_CODE
            WHERE origin.IATA_CODE IS NULL
               OR destination.IATA_CODE IS NULL
        """, [str(airport_path), str(airport_path)]).fetchone()[0]

    assert invalid_count == 0


# Test 5: Valid flight statuses
def test_valid_flight_status():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        invalid_count = conn.execute("""
            SELECT COUNT(*)
            FROM flights
            WHERE status IS NULL
               OR status NOT IN (
                   'on_time',
                   'delayed',
                   'cancelled',
                   'diverted'
               )
        """).fetchone()[0]

    assert invalid_count == 0


# Test 6: Arrival delay flag consistency
def test_delay_flag_consistency():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        invalid_count = conn.execute("""
            SELECT COUNT(*)
            FROM flights
            WHERE is_delayed_15 IS DISTINCT FROM
                  (Arr_Delay >= 15)
        """).fetchone()[0]

    assert invalid_count == 0


# Test 7: Flight status consistency
def test_flight_status_consistency():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        invalid_count = conn.execute("""
            SELECT COUNT(*)
            FROM flights
            WHERE status IS DISTINCT FROM
                CASE
                    WHEN Cancelled = 1 THEN 'cancelled'
                    WHEN Diverted = 1 THEN 'diverted'
                    WHEN Arr_Delay >= 15 THEN 'delayed'
                    WHEN Arr_Delay < 15 THEN 'on_time'
                END
        """).fetchone()[0]

    assert invalid_count == 0


# Test 8: Airport join completeness
def test_airport_join_completeness():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        unmatched_count = conn.execute("""
            SELECT COUNT(*)
            FROM flights
            WHERE origin_airport_name IS NULL
               OR destination_airport_name IS NULL
        """).fetchone()[0]

    assert unmatched_count == 0