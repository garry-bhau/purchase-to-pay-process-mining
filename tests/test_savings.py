"""Check the discount estimate on made-up cases where we know the answer."""
from pathlib import Path

import pytest

from helpers import make_database
from run_savings import prepare_savings

BEFORE = "3-way match, invoice before GR"


def savings_items(steps):
    """Return (days_to_ready, days_to_clear) for one made-up case."""
    db = make_database(BEFORE, steps)
    prepare_savings(db)
    return db.execute("SELECT days_to_ready, days_to_clear FROM fact_savings_items").fetchall()


def test_ready_when_the_last_step_is_done():
    # Vendor invoice on day 2. The goods arrive last, on day 6: ready after 4 days.
    assert savings_items([("order", 1), ("vendor", 2), ("invoice", 3), ("goods", 6), ("clear", 30)]) == [(4, 28)]
    # The block is removed on day 10: ready after 8 days
    assert savings_items([("order", 1), ("vendor", 2), ("invoice", 3), ("goods", 6),
                          ("unblock", 10), ("clear", 30)]) == [(8, 28)]


def test_items_that_are_left_out():
    # Not cleared
    assert savings_items([("order", 1), ("vendor", 2), ("goods", 3), ("invoice", 4)]) == []
    # No vendor invoice date
    assert savings_items([("order", 1), ("goods", 3), ("invoice", 4), ("clear", 5)]) == []
    # The invoice was cancelled before the clearing
    assert savings_items([("order", 1), ("vendor", 2), ("goods", 3), ("invoice", 4),
                          ("cancel invoice", 5), ("clear", 6)]) == []


def test_net_saving_formula():
    # One item worth 100 million EUR, ready after 4 days, cleared after 28 days
    db = make_database(BEFORE, [("order", 1), ("vendor", 2), ("invoice", 3), ("goods", 6), ("clear", 30)])
    prepare_savings(db)
    db.execute("UPDATE fact_savings_items SET order_value_eur = 100000000")

    # Find the scenario query in the SQL file by its title and run it
    text = (Path(__file__).parent.parent / "sql" / "17_savings_results.sql").read_text(encoding="utf-8")
    query = [q for q in text.split(";") if "scenario, today's process" in q][0]
    table = db.execute(query).df().set_index("scenario")

    # Base, in millions: discount = 100 x 25% x 2% = 0.50
    # Paid 13 days earlier: cost = 100 x 25% x 6% x 13 / 365 = 0.05
    assert table.loc["2 Base", "discount_million"] == pytest.approx(0.50)
    assert table.loc["2 Base", "cost_of_paying_early_million"] == pytest.approx(0.05)
    assert table.loc["2 Base", "net_saving_million"] == pytest.approx(0.45)
    # High: discount = 100 x 40% x 3% = 1.20, cost = 100 x 40% x 6% x 8 / 365 = 0.05
    assert table.loc["3 High", "net_saving_million"] == pytest.approx(1.15)
