"""Check the cleaning rules on small made-up cases where we know the answer."""
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).parent.parent / "src"))
from clean_data import clean

CREATE = "Create Purchase Order Item"


def run(events, category="3-way match, invoice before GR"):
    """Clean one made-up case. Each event is (activity, date, user, value)."""
    table = pd.DataFrame(events, columns=["activity", "event_time", "user_name", "value_eur"])
    table["event_time"] = pd.to_datetime(table["event_time"], format="ISO8601", utc=True)
    table["case_id"] = "A"
    table["event_number"] = range(1, len(table) + 1)
    cases = pd.DataFrame({"case_id": ["A"], "item_category": [category]})
    return clean(cases, table)


def status(activities, category="3-way match, invoice before GR"):
    """Return the status of a case with these activities after creation."""
    events = [(name, "2018-03-01", "user_1", 5.0) for name in [CREATE] + activities]
    cases, _ = run(events, category)
    return cases["case_status"].iloc[0]


def test_date_filter_removes_the_event_but_keeps_the_case():
    cases, events = run([
        ("Vendor creates invoice", "1948-01-26", "NONE", 5.0),   # too early
        ("Vendor creates invoice", "2017-01-01", "NONE", 5.0),   # first allowed day
        (CREATE, "2018-03-01", "user_1", 5.0),
        ("Clear Invoice", "2019-01-18 23:59", "user_1", 5.0),    # last allowed minute
        ("Vendor creates invoice", "2019-01-19", "NONE", 5.0),   # too late
    ])
    assert events["event_number"].tolist() == [2, 3, 4]
    assert len(cases) == 1


def test_user_types():
    _, events = run([
        (CREATE, "2018-03-01", "user_1", 5.0),
        ("Remove Payment Block", "2018-03-02", "batch_01", 5.0),
        ("Vendor creates invoice", "2018-03-03", "NONE", 5.0),
    ])
    assert events["user_type"].tolist() == ["human", "batch", "not recorded"]


def test_order_value_is_the_value_at_creation():
    cases, _ = run([
        (CREATE, "2018-03-01", "user_1", 100.0),
        ("Record Goods Receipt", "2018-03-02", "user_1", 900.0),
    ])
    assert cases["order_value_eur"].iloc[0] == 100.0


def test_case_status():
    delete = "Delete Purchase Order Item"
    reactivate = "Reactivate Purchase Order Item"
    assert status([]) == "Ordered only"
    assert status(["Record Goods Receipt"]) == "Received, not invoiced"
    assert status(["Record Goods Receipt", "Record Invoice Receipt"]) == "Invoiced, not cleared"
    assert status(["Record Invoice Receipt", "Clear Invoice"]) == "Cleared"
    assert status([delete]) == "Deleted"
    assert status([delete, reactivate]) == "Ordered only"
    assert status(["Record Goods Receipt"], "Consignment") == "No invoice expected"
