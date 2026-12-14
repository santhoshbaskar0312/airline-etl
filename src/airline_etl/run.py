import logging
from time import perf_counter

from .extract import extract_all
from .eda import run_eda, save_eda_report
from .clean import run_cleaning, setup_logging
from .load import run_loading

logger = logging.getLogger(__name__)


def run_pipeline():
    setup_logging()

    pipeline_start = perf_counter()

    logger.info("Starting Airline ETL pipeline")
    
    stage_start = perf_counter()

    extract_all()

    logger.info(
        f"Extraction completed in {perf_counter() - stage_start:.2f} seconds"
    )

    stage_start = perf_counter()

    reports = run_eda()

    save_eda_report(reports)

    logger.info(
        f"EDA completed in {perf_counter() - stage_start:.2f} seconds"
    )


    stage_start = perf_counter()

    run_cleaning()

    logger.info(
        f"Cleaning completed in {perf_counter() - stage_start:.2f} seconds"
    )

    stage_start = perf_counter()

    run_loading()

    logger.info(
        f"Transformation and loading completed in {perf_counter() - stage_start:.2f} seconds"
    )

    total_time = perf_counter() - pipeline_start

    logger.info(
        f"Total pipeline execution time: {total_time:.2f} seconds"
    )

    logger.info("Airline ETL pipeline completed successfully")

if __name__ == "__main__":
    try:
        run_pipeline()

    except Exception:
        logger.exception("Airline ETL pipeline failed")
        raise