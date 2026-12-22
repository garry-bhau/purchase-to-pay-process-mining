"""Check the late-invoice data and the baseline on small made-up tables."""
import datetime as dt
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.append(str(Path(__file__).parent.parent / "src"))
from train_late_model import prepare_categories, split_by_time, vendor_baseline, TEXT_COLUMNS

SQL_FILE = Path(__file__).parent.parent / "sql" / "19_model_data.sql"


def model_data(items):
    """Run the real query. Each item is (case_id, order day, vendor invoice day, clear day)."""
    table = pd.DataFrame(items, columns=["case_id", "created_date", "first_vendor_date", "first_clear_date"])

    # Same vendor and user for all items, so they share one history
    cases = table[["case_id", "created_date", "first_clear_date"]].assign(
        vendor_id="v", created_by="u", item_key=1, order_value_eur=10.0,
        invoice_count=1, case_status="Cleared")
    checks = table[["case_id", "first_vendor_date"]]
    items_table = pd.DataFrame([{
        "item_key": 1, "item_category": "x", "item_type": "x", "company": "x", "document_type": "x",
        "spend_classification": "x", "spend_area": "x", "sub_spend_area": "x"}])

    # Put the tables in a small database and run the query
    db = duckdb.connect()
    db.register("cases_view", cases)
    db.execute("CREATE TABLE fact_cases AS SELECT * REPLACE (created_date::DATE AS created_date, first_clear_date::DATE AS first_clear_date) FROM cases_view")
    db.register("checks_view", checks)
    db.execute("CREATE TABLE case_checks AS SELECT case_id, 'x' AS item_category, first_vendor_date::DATE AS first_vendor_date FROM checks_view")
    db.register("dim_item", items_table)
    db.register("dim_user", pd.DataFrame([{"user_name": "u", "user_type": "human"}]))
    db.execute("CREATE TABLE fact_rule_results (case_id VARCHAR, rule_id VARCHAR, flagged BOOLEAN)")
    db.execute(SQL_FILE.read_text(encoding="utf-8"))
    return db.execute("SELECT * FROM model_data ORDER BY case_id").df().set_index("case_id")


def test_late_on_time_and_unknown():
    data = model_data([
        ("A", "2018-01-01", "2018-01-01", "2018-03-02"),  # exactly 60 days: on time
        ("B", "2018-01-01", "2018-01-01", "2018-03-03"),  # 61 days: late
        ("C", "2018-10-01", "2018-10-01", None),          # open, over 60 days: late
        ("D", "2018-12-20", "2018-12-20", None),          # open, 29 days: unknown
    ])
    assert data.loc["A", "is_late"] == 0
    assert data.loc["B", "is_late"] == 1
    assert data.loc["C", "is_late"] == 1
    assert pd.isna(data.loc["D", "is_late"])


def test_vendor_history_never_uses_the_future():
    data = model_data([
        ("A", "2018-01-01", "2018-01-01", "2018-02-10"),  # 40 days
        ("B", "2018-01-01", "2018-01-01", "2018-03-22"),  # 80 days
        ("C", "2018-02-10", "2018-02-15", "2018-03-01"),  # ordered on the day A was cleared
        ("D", "2018-02-11", "2018-02-15", "2018-04-01"),  # ordered one day later
    ])
    # The clearing of A is only known after that day
    assert data.loc["C", "vendor_cleared_before"] == 0
    assert data.loc["D", "vendor_cleared_before"] == 1
    assert data.loc["D", "vendor_average_days_before"] == 40


def test_time_split_leaves_a_gap():
    days = [dt.date(2018, 4, 30), dt.date(2018, 5, 1), dt.date(2018, 6, 15),
            dt.date(2018, 8, 1), dt.date(2018, 9, 30), dt.date(2018, 10, 1)]
    train, tune, test = split_by_time(pd.DataFrame({"created_date": days}))
    assert (train.index.tolist(), tune.index.tolist(), test.index.tolist()) == ([0], [1], [3, 4])


def test_vendor_baseline():
    # Vendor a: 10 items, all late. Vendor b: 10 items, none late. Overall: 50%.
    train = pd.DataFrame({"vendor_id": ["a"] * 10 + ["b"] * 10, "is_late": [1] * 10 + [0] * 10})
    result = vendor_baseline(train, pd.DataFrame({"vendor_id": ["a", "b", "new"]}))
    # (10 + 10 x 0.5) / 20 = 0.75, (0 + 5) / 20 = 0.25, new vendor = 0.5
    assert result.tolist() == pytest.approx([0.75, 0.25, 0.5])


def test_new_categories_become_empty():
    train = pd.DataFrame({column: ["known"] for column in TEXT_COLUMNS})
    test = pd.DataFrame({column: ["known", "new"] for column in TEXT_COLUMNS})
    prepare_categories(train, [test])
    assert test["vendor_id"].isna().tolist() == [False, True]
