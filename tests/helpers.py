"""Shared helper for the tests: builds a small database from one made-up case."""
import sys
from pathlib import Path

import duckdb
import pandas as pd

sys.path.append(str(Path(__file__).parent.parent / "src"))
from build_model import build_model
from clean_data import clean
from run_compliance import run_rules

# Short names keep the test cases readable
STEPS = {
    "order": "Create Purchase Order Item",
    "vendor": "Vendor creates invoice",
    "goods": "Record Goods Receipt",
    "service": "Record Service Entry Sheet",
    "cancel goods": "Cancel Goods Receipt",
    "invoice": "Record Invoice Receipt",
    "cancel invoice": "Cancel Invoice Receipt",
    "unblock": "Remove Payment Block",
    "clear": "Clear Invoice",
    "price": "Change Price",
    "delete": "Delete Purchase Order Item",
    "reactivate": "Reactivate Purchase Order Item",
}


def make_database(category, steps):
    """Build the model for one case. Each step is (name, day in March 2018, user)."""
    # Build the event table. If no user is given, each step gets a different one.
    rows = []
    for number, (name, day, *user) in enumerate(steps, start=1):
        rows.append({
            "case_id": "A", "event_number": number, "activity": STEPS[name],
            "event_time": pd.Timestamp(2018, 3, day, 12, tz="UTC"),
            "user_name": user[0] if user else f"user_{number}", "value_eur": 10.0,
        })
    cases = pd.DataFrame({"case_id": ["A"], "vendor_id": ["v"], "vendor_name": ["n"],
                          "purchase_document": ["P"], "item_category": [category]})
    for column in ["item_type", "company", "document_type",
                   "spend_classification", "spend_area", "sub_spend_area"]:
        cases[column] = "x"

    # Run the real cleaning, model and rules
    cases_clean, events_clean = clean(cases, pd.DataFrame(rows))
    db = duckdb.connect()
    db.register("cases_clean", cases_clean)
    db.register("events_clean", events_clean)
    build_model(db)
    run_rules(db)
    return db
