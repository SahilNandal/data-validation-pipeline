import psycopg2
from psycopg2.extras import execute_values

from src.config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER


CREATE_CLEAN_EVENTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS clean_events (
    record_id INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    amount NUMERIC NOT NULL,
    status TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    email TEXT NOT NULL,
    source_system TEXT NOT NULL
);
"""


INSERT_CLEAN_EVENTS_SQL = """
INSERT INTO clean_events (
    record_id,
    user_id,
    event_type,
    amount,
    status,
    created_at,
    email,
    source_system
)
VALUES %s
ON CONFLICT (record_id) DO UPDATE SET
    user_id = EXCLUDED.user_id,
    event_type = EXCLUDED.event_type,
    amount = EXCLUDED.amount,
    status = EXCLUDED.status,
    created_at = EXCLUDED.created_at,
    email = EXCLUDED.email,
    source_system = EXCLUDED.source_system;
"""


def get_connection():
    """Create a PostgreSQL connection using local Docker credentials."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def create_clean_events_table(connection) -> None:
    """Create clean_events table if it does not already exist."""
    with connection.cursor() as cursor:
        cursor.execute(CREATE_CLEAN_EVENTS_TABLE_SQL)
    connection.commit()


def load_clean_records_to_postgres(clean_df) -> int:
    """
    Load clean records into PostgreSQL.

    Returns number of rows attempted for insert/upsert.
    """
    if clean_df.empty:
        return 0

    records = [
        (
            int(row["record_id"]),
            row["user_id"],
            row["event_type"],
            float(row["amount"]),
            row["status"],
            row["created_at"],
            row["email"],
            row["source_system"],
        )
        for _, row in clean_df.iterrows()
    ]

    with get_connection() as connection:
        create_clean_events_table(connection)
        with connection.cursor() as cursor:
            execute_values(cursor, INSERT_CLEAN_EVENTS_SQL, records)
        connection.commit()

    return len(records)
