import json
from collections import Counter

import pandas as pd


def build_error_summary(invalid_df: pd.DataFrame) -> dict:
    """Count how many times each validation error appears."""
    counter = Counter()

    if invalid_df.empty:
        return {}

    for error_string in invalid_df["validation_errors"].tolist():
        for error in str(error_string).split(";"):
            error = error.strip()
            if error:
                counter[error] += 1

    return dict(sorted(counter.items()))


def build_validation_report(total_records: int, valid_records: int, invalid_records: int, invalid_df: pd.DataFrame) -> dict:
    """Build a JSON-serializable validation summary report."""
    valid_percentage = round((valid_records / total_records) * 100, 2) if total_records else 0.0
    invalid_percentage = round((invalid_records / total_records) * 100, 2) if total_records else 0.0

    return {
        "total_records": total_records,
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "valid_percentage": valid_percentage,
        "invalid_percentage": invalid_percentage,
        "error_summary": build_error_summary(invalid_df),
    }


def save_outputs(clean_df: pd.DataFrame, invalid_df: pd.DataFrame, clean_path, invalid_path, report_path) -> dict:
    """Save clean records, invalid records, and JSON validation report."""
    clean_path.parent.mkdir(parents=True, exist_ok=True)
    invalid_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    clean_df.to_csv(clean_path, index=False)
    invalid_df.to_csv(invalid_path, index=False)

    total_records = len(clean_df) + len(invalid_df)
    report = build_validation_report(
        total_records=total_records,
        valid_records=len(clean_df),
        invalid_records=len(invalid_df),
        invalid_df=invalid_df,
    )

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    return report
