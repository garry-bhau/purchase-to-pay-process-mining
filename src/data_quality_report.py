"""Phase 2, step 2: run every check in sql/04_data_quality.sql and save the
answers in docs/data_quality.md.

Run from the project folder:  python src/data_quality_report.py
"""
from pathlib import Path

import duckdb

from report import write_report

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"

# Let SQL use the four Parquet files as tables
db = duckdb.connect()
db.execute("SET TimeZone = 'UTC'")
for name in ["cases", "events", "cases_clean", "events_clean"]:
    db.execute(f"CREATE VIEW {name} AS SELECT * FROM '{(DATA / (name + '.parquet')).as_posix()}'")

# Run the checks and save the page
write_report(
    db,
    sql_file=PROJECT / "sql" / "04_data_quality.sql",
    output_file=PROJECT / "docs" / "data_quality.md",
    heading="Data quality report",
    script_name="src/data_quality_report.py",
)
