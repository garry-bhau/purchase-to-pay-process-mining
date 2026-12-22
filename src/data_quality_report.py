"""Phase 2, step 2: run every check in sql/04_data_quality.sql and save the
answers in docs/data_quality.md.

Run from the project folder:  python src/data_quality_report.py
"""
from pathlib import Path

import duckdb

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"


def to_markdown(table):
    """Turn a result table into Markdown text."""
    lines = ["| " + " | ".join(table.columns) + " |", "|" + "---|" * len(table.columns)]
    for row in table.itertuples(index=False):
        # Numbers get thousands separators. Text stays as it is.
        cells = []
        for value in row:
            if isinstance(value, str):
                cells.append(value)
            elif value == int(value):
                cells.append(f"{int(value):,}")
            else:
                cells.append(f"{value:,}")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


# Let SQL use the four Parquet files as tables
db = duckdb.connect()
db.execute("SET TimeZone = 'UTC'")
for name in ["cases", "events", "cases_clean", "events_clean"]:
    db.execute(f"CREATE VIEW {name} AS SELECT * FROM '{(DATA / (name + '.parquet')).as_posix()}'")

# The SQL file holds many queries. A semicolon marks the end of each one.
queries = (PROJECT / "sql" / "04_data_quality.sql").read_text(encoding="utf-8").split(";")

page = ["# Data quality report", "", "Created by `src/data_quality_report.py`. Do not edit by hand.", ""]
for query in queries:
    # The first two lines of each query hold its title and a note
    title_line, note_line = query.strip().splitlines()[:2]
    result = db.execute(query).df()

    # Add one section to the page
    page += ["## " + title_line.replace("-- Title: ", ""), ""]
    page += [note_line.replace("-- Note: ", ""), "", to_markdown(result), ""]

(PROJECT / "docs" / "data_quality.md").write_text("\n".join(page), encoding="utf-8")
print(f"Saved docs/data_quality.md with {len(queries)} checks")
