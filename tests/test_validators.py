import pandas as pd

from src.validators import split_valid_invalid, validate_dataframe, validate_record


def base_record(**overrides):
    record = {
        "record_id": "1",
        "user_id": "U001",
        "event_type": "purchase",
        "amount": "49.99",
        "status": "completed",
        "created_at": "2025-01-10T10:15:00",
        "email": "user1@example.com",
        "source_system": "web",
    }
    record.update(overrides)
    return pd.Series(record)


def test_valid_record_passes():
    errors = validate_record(base_record(), duplicate_record_ids=set())
    assert errors == []


def test_missing_record_id_fails():
    errors = validate_record(base_record(record_id=""), duplicate_record_ids=set())
    assert "missing_required_field" in errors


def test_duplicate_record_id_fails():
    errors = validate_record(base_record(record_id="8"), duplicate_record_ids={"8"})
    assert "duplicate_record_id" in errors


def test_invalid_timestamp_fails():
    errors = validate_record(base_record(created_at="not-a-date"), duplicate_record_ids=set())
    assert "invalid_timestamp" in errors


def test_invalid_email_fails():
    errors = validate_record(base_record(email="invalid-email"), duplicate_record_ids=set())
    assert "invalid_email" in errors


def test_invalid_status_fails():
    errors = validate_record(base_record(status="unknown"), duplicate_record_ids=set())
    assert "invalid_status" in errors


def test_invalid_event_type_fails():
    errors = validate_record(base_record(event_type="click"), duplicate_record_ids=set())
    assert "invalid_event_type" in errors


def test_invalid_source_system_fails():
    errors = validate_record(base_record(source_system="legacy"), duplicate_record_ids=set())
    assert "invalid_source_system" in errors


def test_missing_amount_fails():
    errors = validate_record(base_record(amount=""), duplicate_record_ids=set())
    assert "missing_required_field" in errors
    assert "invalid_amount" in errors


def test_invalid_purchase_amount_fails():
    errors = validate_record(base_record(event_type="purchase", amount="0"), duplicate_record_ids=set())
    assert "invalid_purchase_amount" in errors


def test_invalid_refund_amount_fails():
    errors = validate_record(base_record(event_type="refund", amount="12.00"), duplicate_record_ids=set())
    assert "invalid_refund_amount" in errors


def test_invalid_signup_amount_fails():
    errors = validate_record(base_record(event_type="signup", amount="5.00"), duplicate_record_ids=set())
    assert "invalid_signup_amount" in errors


def test_validate_dataframe_splits_clean_and_invalid_records():
    df = pd.DataFrame(
        [
            base_record(record_id="1").to_dict(),
            base_record(record_id="2", email="bad-email").to_dict(),
        ]
    )

    validated_df = validate_dataframe(df)
    clean_df, invalid_df = split_valid_invalid(validated_df)

    assert len(clean_df) == 1
    assert len(invalid_df) == 1
    assert invalid_df.iloc[0]["validation_errors"] == "invalid_email"
