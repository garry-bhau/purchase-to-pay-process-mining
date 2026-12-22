"""Phase 7, step 1: compare possible meanings of "late" before any model is
built, and save the numbers in docs/late_definition.md.

Run from the project folder:  python src/late_definition_report.py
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
    sql_file=PROJECT / "sql" / "18_late_definitions.sql",
    output_file=PROJECT / "docs" / "late_definition.md",
    heading="What could late mean",
    script_name="src/late_definition_report.py",
)
