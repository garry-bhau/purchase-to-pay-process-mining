"""Save a small sample of the data as CSV files that open in Excel.

This is only for looking at the data. Never calculate results from it.

Run from the project folder:  python src/make_sample.py
"""
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"

# Load the full tables
cases = pd.read_parquet(DATA / "cases.parquet")
events = pd.read_parquet(DATA / "events.parquet")

# Pick 1,000 random cases. random_state gives the same cases every time.
sample_cases = cases.sample(1000, random_state=42).sort_values("case_id")

# Keep every event of those cases, in their original order
sample_events = events[events["case_id"].isin(sample_cases["case_id"])]
sample_events = sample_events.sort_values(["case_id", "event_number"])

# utf-8-sig helps Excel read special characters correctly
sample_cases.to_csv(DATA / "sample_cases.csv", index=False, encoding="utf-8-sig")
sample_events.to_csv(DATA / "sample_events.csv", index=False, encoding="utf-8-sig")
print(f"Saved {len(sample_cases):,} cases and {len(sample_events):,} events")

# Show one complete case on screen as an example
one_case = events[events["case_id"] == "2000000000_00001"]
print(one_case[["event_number", "activity", "event_time", "user_name", "value_eur"]].to_string(index=False))
