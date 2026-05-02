import re
from collections import Counter
from dateutil.parser import parse

import pandas as pd

from src.config import (
    REQUIRED_COLUMNS,
    VALID_EVENT_TYPES,
    VALID_SOURCE_SYSTEMS,
    VALID_STATUSES,
)


EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def is_blank(value) -> bool:
    """Return True when a value is missing or empty."""
    if value is None:
        return True
    if pd.isna(value):
        return True
    return str(value).strip() == ""


def is_numeric(value) -> bool:
    """Return True when value can be converted to float."""
    if is_blank(value):
        return False
    try:
        float(str(value).strip())
        return True
    except ValueError:
        return False


def is_valid_timestamp(value) -> bool:
    """Return True when value can be parsed as a timestamp."""
    if is_blank(value):
        return False
    try:
        parse(str(value).strip())
        return True
    except Exception:
        return False


def is_valid_email(value) -> bool:
    """Return True when value matches a basic email pattern."""
    if is_blank(value):
        return False
    return bool(EMAIL_PATTERN.match(str(value).strip()))


def validate_schema(df: pd.DataFrame) -> None:
    """Raise ValueError when required columns are missing from the input file."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Input data is missing required columns: {missing_columns}")


def get_duplicate_record_ids(df: pd.DataFrame) -> set:
    """Return all non-empty record_id values that appear more than once."""
    if "record_id" not in df.columns:
        return set()

    values = [str(value).strip() for value in df["record_id"].tolist() if not is_blank(value)]
    counts = Counter(values)
    return {record_id for record_id, count in counts.items() if count > 1}


def validate_record(row: pd.Series, duplicate_record_ids: set) -> list[str]:
    """
    Validate a single record and return a list of validation error names.
    Multiple errors can be returned for the same record.
    """
    errors = []

    for column in REQUIRED_COLUMNS:
        if column not in row.index or is_blank(row[column]):
            errors.append("missing_required_field")

    record_id = str(row.get("record_id", "")).strip()
    event_type = str(row.get("event_type", "")).strip()
    amount = row.get("amount", "")
    status = str(row.get("status", "")).strip()
    created_at = row.get("created_at", "")
    email = row.get("email", "")
    source_system = str(row.get("source_system", "")).strip()

    if not is_blank(record_id) and record_id in duplicate_record_ids:
        errors.append("duplicate_record_id")

    if not is_blank(created_at) and not is_valid_timestamp(created_at):
        errors.append("invalid_timestamp")

    if not is_blank(email) and not is_valid_email(email):
        errors.append("invalid_email")

    if not is_blank(status) and status not in VALID_STATUSES:
        errors.append("invalid_status")

    if not is_blank(event_type) and event_type not in VALID_EVENT_TYPES:
        errors.append("invalid_event_type")

    if not is_blank(source_system) and source_system not in VALID_SOURCE_SYSTEMS:
        errors.append("invalid_source_system")

    amount_is_numeric = is_numeric(amount)
    if not amount_is_numeric:
        errors.append("invalid_amount")

    if amount_is_numeric and event_type in VALID_EVENT_TYPES:
        numeric_amount = float(str(amount).strip())

        if event_type == "purchase" and numeric_amount <= 0:
            errors.append("invalid_purchase_amount")

        if event_type == "refund" and numeric_amount > 0:
            errors.append("invalid_refund_amount")

        if event_type == "signup" and numeric_amount != 0:
            errors.append("invalid_signup_amount")

    return list(dict.fromkeys(errors))


def validate_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate the full DataFrame and add a validation_errors column.
    Valid records have an empty validation_errors string.
    """
    validate_schema(df)

    validated_df = df.copy()
    duplicate_record_ids = get_duplicate_record_ids(validated_df)

    validation_errors = []
    for _, row in validated_df.iterrows():
        errors = validate_record(row, duplicate_record_ids)
        validation_errors.append(";".join(errors))

    validated_df["validation_errors"] = validation_errors
    return validated_df


def split_valid_invalid(validated_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split validated data into clean and invalid DataFrames."""
    valid_mask = validated_df["validation_errors"].str.strip() == ""

    clean_df = validated_df.loc[valid_mask].drop(columns=["validation_errors"]).copy()
    invalid_df = validated_df.loc[~valid_mask].copy()

    return clean_df, invalid_df
