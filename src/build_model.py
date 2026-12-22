"""Phase 3, step 1: build the star schema in a DuckDB database file.

Run from the project folder:  python src/build_model.py
"""
import sys
from pathlib import Path

import duckdb

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"
SQL = PROJECT / "sql"

# The order matters: the fact tables use the dimension tables
MODEL_FILES = ["05_dimensions.sql", "06_fact_events.sql", "07_fact_cases.sql", "10_case_variants.sql"]


def build_model(db):
    """Create all tables. The database must already have cases_clean and events_clean."""
    db.execute("SET TimeZone = 'UTC'")
    for file_name in MODEL_FILES:
        db.execute((SQL / file_name).read_text(encoding="utf-8"))


def find_problems(db):
    """Return the names of the checks that did not give 0."""
    checks = db.execute((SQL / "08_check_model.sql").read_text(encoding="utf-8")).df().iloc[0]
    # A tiny difference in a sum of decimals is only rounding, so allow 0.01
    return [name for name, problems in checks.items() if problems > 0.01]


if __name__ == "__main__":
    # Open the database file and load the cleaned tables into it
    db = duckdb.connect(str(DATA / "p2p.duckdb"))
    for name in ["cases_clean", "events_clean"]:
        db.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM '{(DATA / (name + '.parquet')).as_posix()}'")

    # Build the model and show the size of each table
    build_model(db)
    for table in ["dim_vendor", "dim_user", "dim_activity", "dim_item", "dim_date", "fact_events", "fact_cases", "case_variants"]:
        rows = db.execute(f"SELECT COUNT(*) FROM {table}").fetchall()[0][0]
        print(f"{table:14} {rows:>10,} rows")

    # Stop if any check fails
    problems = find_problems(db)
    db.close()
    if problems:
        sys.exit(f"STOP: these checks failed: {problems}")
    print("All model checks passed.")
