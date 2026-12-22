"""Phase 2, step 1: create the cleaned tables.

The raw Parquet files are never changed. We save new files next to them.

Run from the project folder:  python src/clean_data.py
"""
from pathlib import Path

import duckdb
import pandas as pd

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"
SQL = PROJECT / "sql"


def clean(cases, events):
    """Run the two cleaning queries and return (cases_clean, events_clean)."""
    # Make the two tables available to SQL
    db = duckdb.connect()
    db.execute("SET TimeZone = 'UTC'")
    db.register("cases", cases)
    db.register("events", events)

    # Clean the events first, because the case query uses the cleaned events
    events_clean = db.execute((SQL / "02_clean_events.sql").read_text(encoding="utf-8")).df()
    db.register("events_clean", events_clean)
    cases_clean = db.execute((SQL / "03_clean_cases.sql").read_text(encoding="utf-8")).df()

    # SQL does not promise any row order, so sort to get the same file every time
    events_clean = events_clean.sort_values(["case_id", "event_number"], ignore_index=True)
    cases_clean = cases_clean.sort_values("case_id", ignore_index=True)
    return cases_clean, events_clean


if __name__ == "__main__":
    # Load the raw tables
    cases = pd.read_parquet(DATA / "cases.parquet")
    events = pd.read_parquet(DATA / "events.parquet")

    # Clean and save
    cases_clean, events_clean = clean(cases, events)
    cases_clean.to_parquet(DATA / "cases_clean.parquet", index=False)
    events_clean.to_parquet(DATA / "events_clean.parquet", index=False)

    # Report how many rows the filter removed
    print(f"Events: {len(events):,} before, {len(events_clean):,} after, {len(events) - len(events_clean):,} removed")
    print(f"Cases:  {len(cases):,} before, {len(cases_clean):,} after, {len(cases) - len(cases_clean):,} removed")
