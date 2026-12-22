"""Step 3: write docs/data_dictionary.md from the columns actually present.

The meanings are written by hand, based on the 4TU dataset description.
All counts and examples are calculated from the data.

Run from the project folder:  python src/make_data_dictionary.py
"""
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"

# What each column means, in plain words
MEANINGS = {
    "case_id": "Purchase document number + item number. Identifies one case.",
    "purchase_document": "The purchase order (or other purchase document) number.",
    "item": "Line number of the item inside the purchase document.",
    "item_type": "Type of item, such as Standard, Service or Consignment.",
    "item_category": "Which matching rule applies to the item (four categories).",
    "gr_based_invoice_check": "True if the invoice must be checked against the goods receipt.",
    "goods_receipt_required": "True if a goods receipt is expected.",
    "document_type": "Type of purchase document.",
    "document_category": "Category of the purchase document.",
    "company": "Subsidiary that made the purchase (anonymised).",
    "source_system": "Computer system the item came from (anonymised).",
    "vendor_id": "Vendor the order was sent to (anonymised).",
    "vendor_name": "Name of the vendor (anonymised).",
    "spend_classification": "Class of purchase.",
    "spend_area": "Broad area of spending.",
    "sub_spend_area": "More detailed area of spending.",
    "event_number": "Position of the event inside its case in the raw file. Added by us.",
    "activity": "What happened in this step.",
    "event_time": "When it happened, in UTC.",
    "user_name": "Who did it. NONE means no user was recorded.",
    "resource": "Standard XES field for who did it.",
    "value_eur": "Cumulative net worth (EUR), changed by the publisher to hide real amounts.",
}


def describe_table(table):
    """Return the Markdown lines that describe every column of one table."""
    lines = [
        "| Column | Type | Meaning | Different values | Missing | Most common values |",
        "|---|---|---|---:|---:|---|",
    ]
    for column in table.columns:
        values = table[column]

        # Missing can appear as an empty cell, empty text, or the word NONE
        missing = (values.isna() | values.isin(["", "NONE"])).sum()

        # Show the three most common values as examples
        examples = "; ".join(str(v) if v != "" else "(empty)" for v in values.value_counts().index[:3])

        lines.append(
            f"| {column} | {values.dtype} | {MEANINGS[column]} "
            f"| {values.nunique():,} | {missing:,} | {examples} |"
        )
    return lines


# Load both tables
cases = pd.read_parquet(DATA / "cases.parquet")
events = pd.read_parquet(DATA / "events.parquet")

# Put the page together: title, then one section per table
page = ["# Data dictionary", ""]
page += ["Created by `src/make_data_dictionary.py`. Do not edit by hand.", ""]
page += ["Source: van Dongen, B. (2019), BPI Challenge 2019, 4TU.ResearchData,",
         "DOI 10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1 (CC BY 4.0).", ""]
page += ["Missing counts empty cells, empty text and the word NONE.", ""]
page += [f"## cases ({len(cases):,} rows, one per purchase order item)", ""]
page += describe_table(cases)
page += ["", f"## events ({len(events):,} rows, one per step)", ""]
page += describe_table(events)

# Count the cases and events in each item category
events_per_case = events.groupby("case_id").size()
cases["events"] = cases["case_id"].map(events_per_case)
page += ["", "## Item categories", "", "| Item category | Cases | Events |", "|---|---:|---:|"]
for name, group in cases.groupby("item_category"):
    page.append(f"| {name} | {len(group):,} | {group['events'].sum():,} |")

# List every activity and how often it happens
page += ["", "## Activities", "", "| Activity | Events |", "|---|---:|"]
for name, count in events["activity"].value_counts().items():
    page.append(f"| {name} | {count:,} |")

# Record simple facts that later phases need to know about
different_users = (events["user_name"] != events["resource"]).sum()
page += ["", "## Things to know", ""]
page.append(f"- Rows where `user_name` and `resource` differ: {different_users:,}")
page.append(f"- Earliest event: {events['event_time'].min()}")
page.append(f"- Latest event: {events['event_time'].max()}")
page.append(f"- Cases without any event: {cases['events'].isna().sum():,}")
page.append(f"- Repeated case IDs: {cases['case_id'].duplicated().sum():,}")

# Save the page
(PROJECT / "docs" / "data_dictionary.md").write_text("\n".join(page) + "\n", encoding="utf-8")
print("Saved docs/data_dictionary.md")
