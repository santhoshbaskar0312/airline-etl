from pathlib import Path
import logging
import duckdb

from .clean import setup_logging
from .transform import run_transform

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CURATED_DIR = PROJECT_ROOT / "data" / "curated"

FLIGHTS_PATH = CURATED_DIR / "flights.parquet"

DB_PATH = CURATED_DIR / "airline.duckdb"

logger = logging.getLogger(__name__)

def save_curated_data(df):
    CURATED_DIR.mkdir(parents=True, exist_ok=True)

    df.to_parquet(FLIGHTS_PATH, index=False)

    logger.info(f"Saved curated data: {FLIGHTS_PATH}")
    logger.info(f"Total records saved: {len(df):,}")

def load_to_duckdb():
    with duckdb.connect(str(DB_PATH)) as conn:
        conn.execute("""
            CREATE OR REPLACE TABLE flights AS
            SELECT * FROM read_parquet(?)
        """, [str(FLIGHTS_PATH)])
                
        row_count = conn.execute(
            "SELECT COUNT(*) FROM flights"
        ).fetchone()[0]

        logger.info(f"DuckDB records: {row_count:,}")

        return row_count

    
def run_loading():
    setup_logging()

    logger.info("Starting data loading")

    flights = run_transform()

    expected_rows = len(flights)

    save_curated_data(flights)

    del flights

    actual_rows = load_to_duckdb()

    if actual_rows != expected_rows:
        raise ValueError("Row count mismatch after loading")

    logger.info("Data loading completed successfully")

if __name__ == "__main__":
    run_loading()