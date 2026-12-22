"""Phase 4, step 2: draw one process map for each item category.

Also checks our SQL counts against PM4Py, a well-known process mining library.

Run from the project folder:  python src/process_maps.py
"""
import os
import sys
from pathlib import Path

import duckdb
import graphviz
import pm4py

PROJECT = Path(__file__).parent.parent
MAP_FOLDER = PROJECT / "docs" / "process_maps"

# Arrows used by fewer cases than this are hidden, or the map is unreadable
SMALLEST_SHARE = 0.05

# An arrow is a bottleneck if it holds at least this part of all waiting days
BOTTLENECK_SHARE = 0.10

# Item category -> name of the picture file
CATEGORIES = {
    "3-way match, invoice after GR": "3way_invoice_after_gr",
    "3-way match, invoice before GR": "3way_invoice_before_gr",
    "2-way match": "2way_match",
    "Consignment": "consignment",
}

# Tell Python where Graphviz is, in case Windows does not know yet
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin"


def count_with_pm4py(db, category):
    """Let PM4Py count how often each step directly follows another step."""
    # Load the same cases that the SQL query uses
    events = db.execute("""
        SELECT fact_events.case_id, activity, event_time
        FROM fact_events
        JOIN fact_cases ON fact_events.case_id = fact_cases.case_id
        JOIN dim_item   ON fact_cases.item_key = dim_item.item_key
        WHERE item_category = ? AND created_date < DATE '2018-07-01'
        ORDER BY fact_events.case_id, event_number
    """, [category]).df()

    # The result also has the first and last steps, which we do not need here
    follows, _, _ = pm4py.discover_dfg(
        events, activity_key="activity", timestamp_key="event_time", case_id_key="case_id")
    return dict(follows)


def draw_map(arrows, total_cases, category, file_name):
    """Draw the map and save it as a PNG picture."""
    # Hide rare arrows
    shown = arrows[arrows["cases"] >= SMALLEST_SHARE * total_cases]

    # Find the waiting time that makes an arrow a bottleneck
    bottleneck_days = BOTTLENECK_SHARE * arrows["total_days"].sum()

    # Start an empty picture that reads from top to bottom
    title = (f"{category}\n{total_cases:,} items ordered January to June 2018\n"
             f"Arrows: share of items and median wait. Red: at least {BOTTLENECK_SHARE:.0%} of all waiting days. "
             f"\nPaths used by under {SMALLEST_SHARE:.0%} of items are hidden.\n ")
    picture = graphviz.Digraph(format="png")
    picture.attr(label=title, labelloc="t", fontname="Arial", fontsize="16", dpi="110")
    picture.attr("node", shape="box", style="rounded,filled", fillcolor="#E8F0FA", fontname="Arial")
    picture.attr("edge", fontname="Arial", fontsize="11")

    # Start and End look different from the real steps
    picture.node("Start", shape="circle", fillcolor="#D5EBD5")
    picture.node("End", shape="circle", fillcolor="#DDDDDD")

    # Add the arrows. Graphviz adds the step boxes by itself.
    for _, arrow in shown.iterrows():
        share = arrow["cases"] / total_cases
        label = f" {share:.0%}"

        # Arrows from Start and to End have no waiting time
        if arrow["median_days"] == arrow["median_days"]:  # false for an empty value
            label += f", {arrow['median_days']:.1f} days"

        # Thicker means more cases, red means bottleneck
        picture.edge(
            # Graphviz treats ":" as a special sign, so replace it
            arrow["from_step"].replace(":", " -"),
            arrow["to_step"].replace(":", " -"),
            label=label,
            penwidth=str(1 + 5 * share),
            color="#C0392B" if arrow["total_days"] >= bottleneck_days else "#7F8C9B",
        )

    # cleanup deletes the helper file that Graphviz creates
    picture.render(MAP_FOLDER / file_name, cleanup=True)


if __name__ == "__main__":
    MAP_FOLDER.mkdir(exist_ok=True)
    db = duckdb.connect(str(PROJECT / "data" / "processed" / "p2p.duckdb"), read_only=True)
    query = (PROJECT / "sql" / "11_process_map.sql").read_text(encoding="utf-8")

    for category, file_name in CATEGORIES.items():
        # Get the arrows. Every case leaves Start once, so those add up to all cases.
        arrows = db.execute(query, [category]).df()
        total_cases = arrows.loc[arrows["from_step"] == "Start", "cases"].sum()

        # Compare our counts with PM4Py and stop if they differ
        real_steps = arrows[(arrows["from_step"] != "Start") & (arrows["to_step"] != "End")]
        our_counts = {(row.from_step, row.to_step): row.times for row in real_steps.itertuples()}
        if our_counts != count_with_pm4py(db, category):
            sys.exit(f"STOP: SQL and PM4Py disagree for {category}")

        draw_map(arrows, total_cases, category, file_name)
        print(f"{category}: {total_cases:,} cases, {len(our_counts):,} arrows agree with PM4Py")
