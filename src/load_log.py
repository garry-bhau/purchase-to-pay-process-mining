"""Step 1: convert the raw XES log into two Parquet tables.

cases.parquet  - one row per case (purchase order item)
events.parquet - one row per event (one step in the life of a case)

Run from the project folder:  python src/load_log.py
"""
from pathlib import Path

import pandas as pd
from lxml import etree

# Folder and file locations, worked out from where this script is saved
PROJECT = Path(__file__).parent.parent
RAW_FILE = PROJECT / "data" / "raw" / "BPI_Challenge_2019.xes"
OUTPUT_FOLDER = PROJECT / "data" / "processed"

# Original field name in the log -> simple column name we will use in SQL
CASE_COLUMNS = {
    "concept:name": "case_id",
    "Purchasing Document": "purchase_document",
    "Item": "item",
    "Item Type": "item_type",
    "Item Category": "item_category",
    "GR-Based Inv. Verif.": "gr_based_invoice_check",
    "Goods Receipt": "goods_receipt_required",
    "Document Type": "document_type",
    "Purch. Doc. Category name": "document_category",
    "Company": "company",
    "Source": "source_system",
    "Vendor": "vendor_id",
    "Name": "vendor_name",
    "Spend classification text": "spend_classification",
    "Spend area text": "spend_area",
    "Sub spend area text": "sub_spend_area",
}

EVENT_COLUMNS = {
    "case_id": "case_id",
    "event_number": "event_number",
    "concept:name": "activity",
    "time:timestamp": "event_time",
    "User": "user_name",
    "org:resource": "resource",
    "Cumulative net worth (EUR)": "value_eur",
}


def read_fields(element):
    """Return the fields stored directly inside a case or an event."""
    fields = {}
    for child in element:
        # A case also contains its events. We read those separately.
        if child.tag != "event":
            fields[child.get("key")] = child.get("value")
    return fields


def make_event_table(event_rows):
    """Turn a list of events into a table with correct data types."""
    # A field we do not expect raises an error here instead of being lost
    table = pd.DataFrame(event_rows)
    unknown = set(table.columns) - set(EVENT_COLUMNS)
    if unknown:
        raise ValueError(f"Unexpected event fields: {unknown}")

    # Keep our column order and use the simple names
    table = table[list(EVENT_COLUMNS)].rename(columns=EVENT_COLUMNS)

    # Everything in the file is text, so convert times and numbers
    table["event_time"] = pd.to_datetime(table["event_time"], format="ISO8601", utc=True)
    table["value_eur"] = table["value_eur"].astype(float)
    return table


def make_case_table(case_rows):
    """Turn a list of cases into a table with correct data types."""
    table = pd.DataFrame(case_rows)
    unknown = set(table.columns) - set(CASE_COLUMNS)
    if unknown:
        raise ValueError(f"Unexpected case fields: {unknown}")

    table = table[list(CASE_COLUMNS)].rename(columns=CASE_COLUMNS)

    # Convert the text "true"/"false" into real True/False values
    for column in ["gr_based_invoice_check", "goods_receipt_required"]:
        table[column] = table[column].map({"true": True, "false": False})
    return table


def read_log(xes_file, batch_size=200_000):
    """Read the log one case at a time and return (cases, events)."""
    case_rows = []
    event_rows = []
    event_tables = []

    # iterparse gives us one case ("trace") at a time, so the whole
    # file never has to fit in memory
    for _, trace in etree.iterparse(str(xes_file), tag="trace"):

        # Save the details of the case, such as vendor and company
        case = read_fields(trace)
        case_rows.append(case)

        # Save each event, and remember which case it belongs to.
        # event_number keeps the original order, because several events
        # can have exactly the same time.
        for number, event in enumerate(trace.iterfind("event"), start=1):
            row = read_fields(event)
            row["case_id"] = case["concept:name"]
            row["event_number"] = number
            event_rows.append(row)

        # Forget the finished case to free memory
        trace.clear()
        while trace.getprevious() is not None:
            del trace.getparent()[0]

        # Pack events into a compact table from time to time,
        # because long Python lists use a lot of memory
        if len(event_rows) >= batch_size:
            event_tables.append(make_event_table(event_rows))
            event_rows = []

    # Pack the last events that did not fill a whole batch
    if event_rows:
        event_tables.append(make_event_table(event_rows))

    # Join the event tables into one
    events = pd.concat(event_tables, ignore_index=True)
    cases = make_case_table(case_rows)
    return cases, events


# This part runs only when we start the script directly, not when tests import it
if __name__ == "__main__":
    cases, events = read_log(RAW_FILE)
    cases.to_parquet(OUTPUT_FOLDER / "cases.parquet", index=False)
    events.to_parquet(OUTPUT_FOLDER / "events.parquet", index=False)
    print(f"Saved {len(cases):,} cases and {len(events):,} events")
