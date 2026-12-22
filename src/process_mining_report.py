"""Phase 4, step 1: run the queries in sql/12_process_mining.sql and save the
answers in docs/process_mining.md.

Run from the project folder:  python src/process_mining_report.py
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
    sql_file=PROJECT / "sql" / "12_process_mining.sql",
    output_file=PROJECT / "docs" / "process_mining.md",
    heading="Process variants and bottlenecks",
    script_name="src/process_mining_report.py",
)
