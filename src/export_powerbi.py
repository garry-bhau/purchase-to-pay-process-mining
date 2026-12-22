"""Phase 8: export clean tables for Power BI and write the totals to check
the dashboard against. Run src/train_late_model.py first.

Run from the project folder:  python src/export_powerbi.py
"""
import sys
from pathlib import Path

import duckdb

from report import write_report

PROJECT = Path(__file__).parent.parent
OUTPUT = PROJECT / "powerbi" / "data"
TABLES = ["items", "waits", "rule_results", "vendors", "item_kinds", "rules", "dates"]

if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)

    # Build the tables and save each one as a Parquet file
    db = duckdb.connect(str(PROJECT / "data" / "processed" / "p2p.duckdb"))
    db.execute("SET TimeZone = 'UTC'")
    db.execute((PROJECT / "sql" / "20_powerbi_tables.sql").read_text(encoding="utf-8"))
    for name in TABLES:
        db.execute(f"COPY pbi_{name} TO '{(OUTPUT / (name + '.parquet')).as_posix()}' (FORMAT parquet)")

    # Remember the size of the main tables, to compare with the files
    expected_items, expected_value = db.execute(
        "SELECT COUNT(*), SUM(order_value_eur) FROM fact_cases").fetchall()[0]
    expected_rules = db.execute("SELECT COUNT(*) FROM fact_rule_results").fetchall()[0][0]
    db.close()

    # Open the exported files, so the totals describe exactly what Power BI reads
    files = duckdb.connect()
    for name in TABLES:
        files.execute(f"CREATE VIEW {name} AS SELECT * FROM '{(OUTPUT / (name + '.parquet')).as_posix()}'")
        rows = files.execute(f"SELECT COUNT(*) FROM {name}").fetchall()[0][0]
        print(f"{name:14} {rows:>10,} rows")

    # Stop if rows or money got lost on the way
    items, value = files.execute("SELECT COUNT(*), SUM(order_value_eur) FROM items").fetchall()[0]
    rules = files.execute("SELECT COUNT(*) FROM rule_results").fetchall()[0][0]
    if items != expected_items or rules != expected_rules or abs(value - expected_value) > 0.01:
        sys.exit("STOP: the exported files do not match the database.")

    # Write the totals for checking the dashboard
    write_report(
        files,
        sql_file=PROJECT / "sql" / "21_powerbi_totals.sql",
        output_file=PROJECT / "powerbi" / "check_totals.md",
        heading="Totals to check the dashboard against",
        script_name="src/export_powerbi.py",
    )
