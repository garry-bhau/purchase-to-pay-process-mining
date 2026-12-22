"""Check every compliance rule on small made-up cases where we know the answer."""
import sys
from pathlib import Path

import duckdb
import pandas as pd

sys.path.append(str(Path(__file__).parent.parent / "src"))
from build_model import build_model
from clean_data import clean
from run_compliance import run_rules

AFTER = "3-way match, invoice after GR"
BEFORE = "3-way match, invoice before GR"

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


def check(category, steps):
    """Return {rule: flagged} for one case. Each step is (name, day in March 2018, user)."""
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
    return dict(db.execute("SELECT rule_id, flagged FROM fact_rule_results").fetchall())


def flags(category, steps):
    """Return only the names of the broken rules."""
    return {rule for rule, flagged in check(category, steps).items() if flagged}


def test_normal_cases_have_no_flags():
    assert flags(AFTER, [("order", 1), ("goods", 2), ("invoice", 3), ("clear", 4)]) == set()
    assert flags(BEFORE, [("order", 1), ("invoice", 2), ("goods", 3), ("unblock", 4), ("clear", 5)]) == set()
    assert flags("2-way match", [("order", 1), ("invoice", 2), ("clear", 3)]) == set()
    assert flags("Consignment", [("order", 1), ("goods", 2)]) == set()


def test_open_order_is_not_a_problem():
    # Nothing was invoiced yet, so no receipt or invoice rule is even tested
    assert check(AFTER, [("order", 1)]) == {}


def test_vendor_invoice_before_order():
    assert flags(AFTER, [("vendor", 1), ("order", 2)]) == {"M1"}
    assert flags(AFTER, [("vendor", 2), ("order", 2)]) == set()


def test_cleared_without_active_invoice():
    assert "M2" in flags("2-way match", [("order", 1), ("clear", 2)])
    assert "M2" in flags("2-way match", [("order", 1), ("invoice", 2), ("cancel invoice", 3), ("clear", 4)])


def test_invoice_after_deletion():
    assert "M3" in flags("2-way match", [("order", 1), ("delete", 2), ("invoice", 3)])
    assert "M3" not in check("2-way match", [("order", 1), ("delete", 2), ("reactivate", 3), ("invoice", 4)])


def test_price_change_after_invoice():
    assert flags("2-way match", [("order", 1), ("invoice", 2), ("price", 3)]) == {"M4"}
    assert flags("2-way match", [("order", 1), ("price", 2), ("invoice", 3)]) == set()


def test_invoice_without_receipt():
    assert flags(AFTER, [("order", 1), ("invoice", 2), ("goods", 3), ("clear", 4)]) == {"A1", "A3"}
    # A cancelled receipt no longer counts
    assert flags(AFTER, [("order", 1), ("goods", 2), ("cancel goods", 3), ("invoice", 4), ("clear", 5)]) == {"A1", "A2", "A3"}
    # A service entry sheet is also a receipt
    assert flags(AFTER, [("order", 1), ("service", 2), ("invoice", 3)]) == set()


def test_several_invoices_use_a_running_count():
    # The second invoice comes before the second receipt
    steps = [("order", 1), ("goods", 2), ("invoice", 3), ("invoice", 4), ("goods", 5)]
    assert flags(AFTER, steps) == {"A3"}
    # Two receipts and two invoices in the right order are fine
    steps = [("order", 1), ("goods", 2), ("invoice", 3), ("goods", 4), ("invoice", 5)]
    assert flags(AFTER, steps) == set()


def test_same_minute_gets_benefit_of_the_doubt():
    assert flags(AFTER, [("order", 1), ("invoice", 2), ("goods", 2), ("clear", 3)]) == set()
    assert flags(AFTER, [("order", 1), ("goods", 2), ("cancel goods", 3), ("invoice", 3)]) == set()


def test_invoice_before_goods_category():
    assert flags(BEFORE, [("order", 1), ("invoice", 2), ("clear", 3)]) == {"B1"}
    assert flags(BEFORE, [("order", 1), ("invoice", 2), ("goods", 3), ("clear", 4)]) == {"B2"}


def test_unexpected_steps():
    assert flags("2-way match", [("order", 1), ("goods", 2)]) == {"C1"}
    assert "D1" in flags("Consignment", [("order", 1), ("goods", 2), ("invoice", 3)])


def test_same_person():
    # One person does everything
    one = [("order", 1, "user_1"), ("goods", 2, "user_1"), ("invoice", 3, "user_1"),
           ("unblock", 4, "user_1"), ("clear", 5, "user_1")]
    assert flags(BEFORE, one) == {"S1", "S2", "S3", "S4", "S5"}
    # Batch programs and missing users are not tested
    assert "S1" not in check(BEFORE, [("order", 1, "batch_1"), ("goods", 2, "batch_1")])
    assert "S5" not in check(BEFORE, [("order", 1), ("invoice", 2, "user_1"), ("clear", 3, "NONE")])
    # The match may be with any of several receipts
    assert flags(AFTER, [("order", 1, "user_1"), ("goods", 2, "user_2"), ("goods", 3, "user_1")]) == {"S1"}
