"""Phase 5: check the approved compliance rules and save the results in
docs/compliance_results.md.

Run from the project folder:  python src/run_compliance.py
"""
from pathlib import Path

import duckdb

from report import write_report

PROJECT = Path(__file__).parent.parent
SQL = PROJECT / "sql"


def run_rules(db):
    """Create the table fact_rule_results. The star schema must already exist."""
    for file_name in ["13_running_counts.sql", "14_compliance_rules.sql"]:
        db.execute((SQL / file_name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    # Open the database and check the rules
    db = duckdb.connect(str(PROJECT / "data" / "processed" / "p2p.duckdb"))
    db.execute("SET TimeZone = 'UTC'")
    run_rules(db)

    # Save the results as a page
    write_report(
        db,
        sql_file=SQL / "15_compliance_results.sql",
        output_file=PROJECT / "docs" / "compliance_results.md",
        heading="Compliance results: flags for review",
        script_name="src/run_compliance.py",
    )
    db.close()
