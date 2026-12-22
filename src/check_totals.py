"""Step 2: compare our totals with the published totals. Stop if any differ.

Run from the project folder:  python src/check_totals.py
"""
import sys
from pathlib import Path

import duckdb

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"

# Totals published on the 4TU dataset page
EXPECTED = {
    "events": 1_595_923,
    "cases": 251_734,
    "purchase_documents": 76_349,
    "activities": 42,
    "users": 627,
}

# Let SQL use the two Parquet files as if they were normal tables
db = duckdb.connect()
db.execute(f"CREATE VIEW cases AS SELECT * FROM '{(DATA / 'cases.parquet').as_posix()}'")
db.execute(f"CREATE VIEW events AS SELECT * FROM '{(DATA / 'events.parquet').as_posix()}'")

# Run the SQL file. The result has one row, with one column per total.
query = (PROJECT / "sql" / "01_check_totals.sql").read_text(encoding="utf-8")
actual = db.execute(query).df().iloc[0]

# Compare each total and remember whether anything was wrong
all_match = True
for name, expected in EXPECTED.items():
    matches = actual[name] == expected
    all_match = all_match and matches
    print(f"{name:20} expected {expected:>10,}   found {actual[name]:>10,}   {'OK' if matches else 'DIFFERENT'}")

# Exit code 1 tells other tools that the check failed
if not all_match:
    sys.exit("STOP: the totals do not match. Do not continue.")
print("All totals match.")
