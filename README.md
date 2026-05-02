# Data Validation Pipeline

A Python and SQL-based data validation pipeline that reads raw business event records, applies configurable data quality checks, separates valid and invalid records, generates structured reports, and optionally loads clean records into PostgreSQL.

## Overview

Companies often receive messy data from web apps, mobile apps, partner APIs, and internal systems. Before this data is used for dashboards, analytics, reporting, or machine learning, it must be validated.

This project answers:

1. Which records are valid?
2. Which records are invalid?
3. Why are invalid records invalid?

## Features

- Load raw CSV data
- Validate required fields
- Detect duplicate record IDs
- Validate timestamps
- Validate email format
- Validate allowed statuses
- Validate allowed event types
- Validate allowed source systems
- Validate numeric amount values
- Apply business rules for purchase, refund, and signup events
- Save clean records to CSV
- Save invalid records with error reasons
- Generate JSON validation summary report
- Load clean records into PostgreSQL
- Run unit tests with pytest
- Run CI checks with GitHub Actions

## Tech Stack

- Python 3.10+
- pandas
- NumPy
- python-dateutil
- PostgreSQL
- Docker Compose
- pytest
- GitHub Actions

## Dataset Schema

| Column | Type | Required | Description |
| --- | --- | --- | --- |
| record_id | Integer | Yes | Unique record identifier |
| user_id | String | Yes | User identifier |
| event_type | String | Yes | Type of event |
| amount | Decimal | Yes | Transaction or event amount |
| status | String | Yes | Event status |
| created_at | Timestamp | Yes | Time the event occurred |
| email | String | Yes | User email |
| source_system | String | Yes | Source system |

## Validation Rules

| Rule | Error Name |
| --- | --- |
| Required field missing | missing_required_field |
| Duplicate record_id | duplicate_record_id |
| Invalid timestamp | invalid_timestamp |
| Invalid email | invalid_email |
| Invalid status | invalid_status |
| Invalid event type | invalid_event_type |
| Invalid source system | invalid_source_system |
| Amount is not numeric | invalid_amount |
| Purchase amount must be greater than 0 | invalid_purchase_amount |
| Refund amount must be less than or equal to 0 | invalid_refund_amount |
| Signup amount must be exactly 0 | invalid_signup_amount |

## Project Structure

```text
data-validation-pipeline/
├── data/
│   ├── raw/
│   │   └── sample_records.csv
│   ├── clean/
│   │   └── clean_records.csv
│   └── reports/
│       ├── invalid_records.csv
│       └── validation_report.json
├── src/
│   ├── config.py
│   ├── load_data.py
│   ├── validators.py
│   ├── report.py
│   ├── database.py
│   └── main.py
├── tests/
│   └── test_validators.py
├── README.md
├── requirements.txt
├── docker-compose.yml
└── .github/
    └── workflows/
        └── ci.yml
```

## Setup Instructions

Clone the repository and enter the project folder:

```bash
git clone <your-repo-url>
cd data-validation-pipeline
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Pipeline

Run the CSV validation pipeline:

```bash
python src/main.py
```

Expected outputs:

```text
data/clean/clean_records.csv
data/reports/invalid_records.csv
data/reports/validation_report.json
```

## Running Tests

```bash
pytest -q
```

## PostgreSQL Loading
> Note: PostgreSQL loading support is implemented through `database.py` and `docker-compose.yml`. Local Docker execution may require administrator access on Windows.
Start PostgreSQL with Docker Compose:

```bash
docker compose up -d
```

Run the pipeline and load clean records into PostgreSQL:

```bash
python src/main.py --load-db
```

Database connection:

```text
host: localhost
port: 5432
database: validation_db
user: postgres
password: postgres
```

## Example Output Report

```json
{
  "total_records": 10,
  "valid_records": 4,
  "invalid_records": 6,
  "valid_percentage": 40.0,
  "invalid_percentage": 60.0,
  "error_summary": {
    "duplicate_record_id": 2,
    "invalid_amount": 1,
    "invalid_email": 1,
    "invalid_refund_amount": 1,
    "invalid_status": 1,
    "invalid_timestamp": 1,
    "missing_required_field": 2
  }
}
```

## Future Improvements

- Add YAML-based configurable validation rules
- Add support for JSON input files
- Add PostgreSQL table for invalid records
- Add dashboard for validation results
- Add Slack or email alert simulation
- Add benchmark tests on larger generated datasets
- Add schema versioning
- Add reconciliation checks across two datasets

## Resume Bullets

- Built a configurable data validation pipeline for detecting missing fields, duplicate records, invalid timestamps, malformed emails, inconsistent statuses, and schema mismatches.
- Generated structured validation reports summarizing passed checks, failed checks, affected records, severity, and debugging notes.
- Loaded clean records into PostgreSQL and integrated pytest/GitHub Actions checks to support repeatable validation before database updates.
