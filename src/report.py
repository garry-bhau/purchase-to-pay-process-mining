"""Shared helper: run the queries in a SQL file and save the answers as Markdown.

Each query in the file must start with two comment lines:
    -- Title: ...
    -- Note: ...
and end with a semicolon (except the last one).
"""
import pandas as pd


def to_markdown(table):
    """Turn a result table into Markdown text."""
    lines = ["| " + " | ".join(table.columns) + " |", "|" + "---|" * len(table.columns)]
    for row in table.itertuples(index=False):
        # Numbers get thousands separators. Text stays as it is.
        cells = []
        for value in row:
            if pd.isna(value):
                cells.append("-")
            elif isinstance(value, str):
                cells.append(value)
            elif value == int(value):
                cells.append(f"{int(value):,}")
            else:
                cells.append(f"{value:,}")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_report(db, sql_file, output_file, heading, script_name):
    """Run every query in sql_file and write one section for each."""
    # A semicolon marks the end of each query
    queries = sql_file.read_text(encoding="utf-8").split(";")

    page = [f"# {heading}", "", f"Created by `{script_name}`. Do not edit by hand.", ""]
    for query in queries:
        # The first two lines hold the title and a note
        title_line, note_line = query.strip().splitlines()[:2]
        result = db.execute(query).df()

        page += ["## " + title_line.replace("-- Title: ", ""), ""]
        page += [note_line.replace("-- Note: ", ""), "", to_markdown(result), ""]

    output_file.write_text("\n".join(page), encoding="utf-8")
    print(f"Saved {output_file.name} with {len(queries)} sections")
