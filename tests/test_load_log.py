"""Check the converter on a tiny made-up log where we know the right answer."""
import sys
from pathlib import Path

import pytest

# Let Python find the files in the src folder
sys.path.append(str(Path(__file__).parent.parent / "src"))
from load_log import CASE_COLUMNS, read_log


def make_case(case_id, events, extra_field=""):
    """Build the text of one case in XES format."""
    # Fill every case field with the word "x", then set the ones we test
    values = {name: "x" for name in CASE_COLUMNS}
    values["concept:name"] = case_id
    values["GR-Based Inv. Verif."] = "false"
    values["Goods Receipt"] = "true"
    text = "".join(f'<string key="{k}" value="{v}"/>' for k, v in values.items())

    # Add the events
    for activity, value in events:
        text += (
            f'<event><string key="User" value="user_1"/>'
            f'<string key="org:resource" value="user_1"/>'
            f'<string key="concept:name" value="{activity}"/>'
            f'<float key="Cumulative net worth (EUR)" value="{value}"/>'
            f'<date key="time:timestamp" value="2018-01-02T12:53:00.000Z"/>{extra_field}</event>'
        )
    return f"<trace>{text}</trace>"


def test_reads_cases_and_events(tmp_path):
    # Two cases: the first has 2 events, the second has 1
    file = tmp_path / "small.xes"
    file.write_text("<log>" + make_case("A", [("Create", 10), ("Clear", 10.5)])
                    + make_case("B", [("Create", 7)]) + "</log>")

    # batch_size=1 also tests that joining batches loses nothing
    cases, events = read_log(file, batch_size=1)

    assert cases["case_id"].tolist() == ["A", "B"]
    assert cases["goods_receipt_required"].tolist() == [True, True]
    assert cases["gr_based_invoice_check"].tolist() == [False, False]
    assert events["case_id"].tolist() == ["A", "A", "B"]
    assert events["event_number"].tolist() == [1, 2, 1]
    assert events["activity"].tolist() == ["Create", "Clear", "Create"]
    assert events["value_eur"].tolist() == [10.0, 10.5, 7.0]
    assert str(events["event_time"].iloc[0]) == "2018-01-02 12:53:00+00:00"


def test_stops_on_unexpected_field(tmp_path):
    # A new field must cause an error, not disappear silently
    file = tmp_path / "strange.xes"
    extra = '<string key="Surprise" value="1"/>'
    file.write_text("<log>" + make_case("A", [("Create", 10)], extra) + "</log>")
    with pytest.raises(ValueError):
        read_log(file)
