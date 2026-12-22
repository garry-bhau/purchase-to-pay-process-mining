"""Phase 3, step 2: run the queries in sql/09_waiting_time.sql and save the
answers in docs/waiting_time.md.

Run from the project folder:  python src/waiting_time_report.py
"""
from pathlib import Path

import duckdb

from report import write_report

PROJECT = Path(__file__).parent.parent

# read_only protects the database from accidental changes
db = duckdb.connect(str(PROJECT / "data" / "processed" / "p2p.duckdb"), read_only=True)

# Run the queries and save the page
write_report(
    db,
    sql_file=PROJECT / "sql" / "09_waiting_time.sql",
    output_file=PROJECT / "docs" / "waiting_time.md",
    heading="Waiting time, rework and throughput",
    script_name="src/waiting_time_report.py",
)
