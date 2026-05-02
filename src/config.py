from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "sample_records.csv"
CLEAN_OUTPUT_PATH = PROJECT_ROOT / "data" / "clean" / "clean_records.csv"
INVALID_OUTPUT_PATH = PROJECT_ROOT / "data" / "reports" / "invalid_records.csv"
REPORT_OUTPUT_PATH = PROJECT_ROOT / "data" / "reports" / "validation_report.json"

REQUIRED_COLUMNS = [
    "record_id",
    "user_id",
    "event_type",
    "amount",
    "status",
    "created_at",
    "email",
    "source_system",
]

VALID_STATUSES = {"completed", "pending", "failed", "cancelled"}
VALID_EVENT_TYPES = {"purchase", "refund", "signup"}
VALID_SOURCE_SYSTEMS = {"web", "mobile", "partner", "internal"}

DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "validation_db"
DB_USER = "postgres"
DB_PASSWORD = "postgres"
