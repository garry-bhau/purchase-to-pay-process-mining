"""Check the helper that turns results into the Markdown reports."""
import sys
from pathlib import Path

import duckdb
import pandas as pd

sys.path.append(str(Path(__file__).parent.parent / "src"))
from report import to_markdown, write_report


def test_numbers_text_and_empty_values():
    table = pd.DataFrame({"name": ["a", "b"], "count": [1234, 5], "share": [12.5, None]})
    assert to_markdown(table).splitlines() == [
        "| name | count | share |",
        "|---|---|---|",
        "| a | 1,234 | 12.5 |",
        "| b | 5 | - |",
    ]


def test_every_query_becomes_a_section(tmp_path):
    # Two small queries in one file, separated by a semicolon
    sql_file = tmp_path / "queries.sql"
    sql_file.write_text("-- Title: First\n-- Note: One\nSELECT 1 AS x;\n\n-- Title: Second\n-- Note: Two\nSELECT 2 AS y")
    output = tmp_path / "report.md"
    write_report(duckdb.connect(), sql_file, output, heading="Test", script_name="test")

    text = output.read_text()
    assert "## First\n\nOne\n\n| x |" in text
    assert "## Second\n\nTwo\n\n| y |" in text
