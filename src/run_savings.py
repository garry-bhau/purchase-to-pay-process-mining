"""Phase 6: estimate the value of early-payment discounts and save the
results in docs/savings.md. Run src/run_compliance.py first.

Run from the project folder:  python src/run_savings.py
"""
from pathlib import Path

import duckdb

from report import write_report

PROJECT = Path(__file__).parent.parent
SQL = PROJECT / "sql"


def prepare_savings(db):
    """Create the tables dim_scenario and fact_savings_items."""
    db.execute((SQL / "16_savings_items.sql").read_text(encoding="utf-8"))


if __name__ == "__main__":
    # Open the database and choose the items
    db = duckdb.connect(str(PROJECT / "data" / "processed" / "p2p.duckdb"))
    db.execute("SET TimeZone = 'UTC'")
    prepare_savings(db)

    # Save the results as a page
    write_report(
        db,
        sql_file=SQL / "17_savings_results.sql",
        output_file=PROJECT / "docs" / "savings.md",
        heading="Estimated value of early-payment discounts",
        script_name="src/run_savings.py",
    )
    db.close()
