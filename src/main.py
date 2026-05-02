import argparse
import json
import sys
from pathlib import Path

# Allows this file to run with: python src/main.py
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    CLEAN_OUTPUT_PATH,
    INVALID_OUTPUT_PATH,
    RAW_DATA_PATH,
    REPORT_OUTPUT_PATH,
)
from src.load_data import load_csv
from src.report import save_outputs
from src.validators import split_valid_invalid, validate_dataframe


def run_pipeline(load_db: bool = False) -> dict:
    """Run the complete data validation pipeline."""
    raw_df = load_csv(RAW_DATA_PATH)
    validated_df = validate_dataframe(raw_df)
    clean_df, invalid_df = split_valid_invalid(validated_df)

    report = save_outputs(
        clean_df=clean_df,
        invalid_df=invalid_df,
        clean_path=CLEAN_OUTPUT_PATH,
        invalid_path=INVALID_OUTPUT_PATH,
        report_path=REPORT_OUTPUT_PATH,
    )

    db_rows_loaded = 0
    if load_db:
        # Lazy import so the CSV-only pipeline can run even before PostgreSQL dependencies are installed.
        from src.database import load_clean_records_to_postgres

        db_rows_loaded = load_clean_records_to_postgres(clean_df)

    report["database_rows_loaded"] = db_rows_loaded
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Data Validation Pipeline")
    parser.add_argument(
        "--load-db",
        action="store_true",
        help="Load clean records into local PostgreSQL after validation",
    )
    args = parser.parse_args()

    report = run_pipeline(load_db=args.load_db)

    print("Data validation pipeline completed successfully.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
