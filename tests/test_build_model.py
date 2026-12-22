"""Check the star schema on two small made-up cases where we know the answer."""
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.append(str(Path(__file__).parent.parent / "src"))
from build_model import build_model, find_problems
from clean_data import clean


@pytest.fixture
def db():
    """Build the model from two made-up cases."""
    # Case A: ordered, price changed, two receipts, invoiced, cleared
    # Case B: the invoice comes before the goods
    rows = [
        ("A", "Create Purchase Order Item", "2018-03-01 10:00"),
        ("A", "Change Price", "2018-03-02 10:00"),
        ("A", "Record Goods Receipt", "2018-03-05 10:00"),
        ("A", "Record Goods Receipt", "2018-03-06 22:00"),
        ("A", "Record Invoice Receipt", "2018-03-10 10:00"),
        ("A", "Clear Invoice", "2018-03-30 10:00"),
        ("B", "Create Purchase Order Item", "2018-03-01 23:30"),
        ("B", "Record Invoice Receipt", "2018-03-03 23:30"),
        ("B", "Record Goods Receipt", "2018-03-07 23:30"),
        ("B", "Clear Invoice", "2018-03-13 23:30"),
    ]
    events = pd.DataFrame(rows, columns=["case_id", "activity", "event_time"])
    events["event_time"] = pd.to_datetime(events["event_time"], utc=True)
    events["event_number"] = events.groupby("case_id").cumcount() + 1
    events["user_name"] = "user_1"
    events["value_eur"] = 10.0

    # Both cases have the same description, so they should share one dim_item row
    cases = pd.DataFrame({"case_id": ["A", "B"], "vendor_id": ["v1", "v2"], "vendor_name": ["n1", "n2"]})
    cases["purchase_document"] = "P1"
    for column in ["item_category", "item_type", "company", "document_type",
                   "spend_classification", "spend_area", "sub_spend_area"]:
        cases[column] = "x"

    # Clean the data and build the model in memory
    cases_clean, events_clean = clean(cases, events)
    db = duckdb.connect()
    db.register("cases_clean", cases_clean)
    db.register("events_clean", events_clean)
    build_model(db)
    return db


def test_model_checks_pass(db):
    assert find_problems(db) == []
    assert db.execute("SELECT COUNT(*) FROM dim_item").fetchall() == [(1,)]


def test_lag_lead_and_row_number(db):
    rows = db.execute("""
        SELECT waiting_days, previous_activity, next_activity, occurrence_number
        FROM fact_events WHERE case_id = 'A' ORDER BY event_number
    """).fetchall()
    # First step: nothing before it. Last step: nothing after it.
    assert rows[0] == (None, None, "Change Price", 1)
    assert rows[5] == (20.0, "Record Invoice Receipt", None, 1)
    # The second goods receipt comes 1.5 days after the first
    assert rows[3] == (1.5, "Record Goods Receipt", "Record Invoice Receipt", 2)


def test_case_durations_and_rework(db):
    rows = db.execute("""
        SELECT days_order_to_receipt, days_receipt_to_invoice, days_invoice_to_clear,
               days_order_to_first_clear, rework_count, is_simple_case
        FROM fact_cases ORDER BY case_id
    """).fetchall()
    assert rows[0] == (4.0, 5.0, 20.0, 29.0, 1, False)
    # Case B: invoice 4 days before the goods, so the middle duration is -4
    assert rows[1] == (6.0, -4.0, 10.0, 12.0, 0, True)


def test_dates_use_the_dutch_calendar(db):
    # 23:30 UTC on 1 March is already 00:30 on 2 March in the Netherlands
    day = db.execute("SELECT CAST(created_date AS VARCHAR) FROM fact_cases WHERE case_id = 'B'").fetchall()
    assert day == [("2018-03-02",)]


def test_variant_lists_steps_in_order(db):
    rows = db.execute("SELECT variant FROM case_variants WHERE case_id = 'B'").fetchall()
    assert rows == [("Create Purchase Order Item > Record Invoice Receipt > "
                     "Record Goods Receipt > Clear Invoice",)]


def test_process_map_arrows(db):
    # Both made-up cases are in category "x" and were ordered in March 2018
    query = (Path(__file__).parent.parent / "sql" / "11_process_map.sql").read_text(encoding="utf-8")
    arrows = db.execute(query, ["x"]).df().set_index(["from_step", "to_step"])

    # Both cases start with the order and end with the clearing
    assert arrows.loc[("Start", "Create Purchase Order Item"), "cases"] == 2
    assert arrows.loc[("Clear Invoice", "End"), "cases"] == 2
    # Only case A has invoice > clearing, and it took 20 days
    assert arrows.loc[("Record Invoice Receipt", "Clear Invoice"), "median_days"] == 20
