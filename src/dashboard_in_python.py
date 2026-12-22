"""Calculate the Power BI dashboard in Python and draw its four pages.

A temporary stand-in until the Power BI file is built. It uses the same
exported files, and compares every result with the SQL totals.
Run src/export_powerbi.py first.

Run from the project folder:  python src/dashboard_in_python.py
"""
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

PROJECT = Path(__file__).parent.parent
FILES = PROJECT / "powerbi" / "data"
PICTURES = PROJECT / "docs" / "dashboard"

# The four sliders. Change these numbers to try other assumptions.
# They are assumptions, not data.
DISCOUNT_PERCENT = 2
ACCEPTANCE_PERCENT = 25
PAYMENT_WINDOW = 15
COST_OF_MONEY_PERCENT = 6

# The category shown on the Bottlenecks page
CATEGORY = "3-way match, invoice before GR"

# Colours, the same as in powerbi/theme.json
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#00b894"
DARK, GREY, LIGHT = "#191919", "#666666", "#e7e7e7"


# ---------- CALCULATIONS ----------

def overview(items):
    """The main numbers for any group of items."""
    # Days use only orders from January to June, which had time to finish
    first_half = items[items["is_first_half_2018"] == 1]
    days = first_half["days_order_to_first_clear"]
    cleared = items["case_status"] == "Cleared"
    return pd.Series({
        "Items": len(items),
        "Order Value (million)": items["order_value_eur"].sum() / 1e6,
        "Cleared Items": cleared.sum(),
        "Cleared %": 100 * cleared.mean(),
        "Median Days to Clear": days.median(),
        "P90 Days to Clear": days.quantile(0.9),
        "Rework %": 100 * items["has_rework"].mean(),
    })


def overview_by_category(items):
    """The same numbers for each item category."""
    table = pd.DataFrame({name: overview(group) for name, group in items.groupby("item_category")}).T
    table = table.drop(columns=["Cleared Items", "P90 Days to Clear"])
    return table.rename_axis("item_category").reset_index()


def items_by_month(items, dates):
    """Items ordered and items first cleared in each month."""
    ordered = pd.to_datetime(items["created_date"]).dt.strftime("%Y-%m").value_counts()
    cleared = pd.to_datetime(items["first_clear_date"]).dt.strftime("%Y-%m").value_counts()
    months = sorted(dates["year_month"].unique())
    return pd.DataFrame({
        "year_month": months,
        "Items": ordered.reindex(months, fill_value=0).to_numpy(),
        "Items First Cleared": cleared.reindex(months, fill_value=0).to_numpy(),
    })


def biggest_waits(items, waits, category):
    """The five paths with the most waiting days in one category."""
    chosen_items = items.loc[items["item_category"] == category, "item_id"]
    chosen = waits[waits["item_id"].isin(chosen_items)]
    table = chosen.groupby("waiting_between").agg(**{
        "Items on Path": ("item_id", "nunique"),
        "Median Wait": ("waiting_days", "median"),
        "P90 Wait": ("waiting_days", lambda days: days.quantile(0.9)),
        "total": ("waiting_days", "sum"),
    })
    table["Share of Waiting %"] = 100 * table["total"] / table["total"].sum()
    return table.nlargest(5, "total").drop(columns="total").reset_index()


def stages(items):
    """Median days for each stage. Only simple items ordered January to June."""
    simple = items[(items["is_simple_case"] == 1) & (items["is_first_half_2018"] == 1)]
    return simple.groupby("item_category").agg(**{
        "Simple Items": ("item_id", "size"),
        "Median Order to Receipt": ("days_order_to_receipt", "median"),
        "Median Receipt to Invoice": ("days_receipt_to_invoice", "median"),
        "Median Invoice to Clear": ("days_invoice_to_clear", "median"),
    }).reset_index()


def flags_by_rule(items, rules, results):
    """Items tested and flagged for each rule."""
    table = results.merge(rules, on="rule_id").merge(items[["item_id", "order_value_eur"]], on="item_id")
    table["flagged_value"] = table["order_value_eur"] * table["flagged"]
    result = table.groupby(["rule_name", "strength"]).agg(**{
        "Items Tested": ("flagged", "size"),
        "Items Flagged": ("flagged", "sum"),
        "Flagged %": ("flagged", "mean"),
        "Flagged Order Value (million)": ("flagged_value", "sum"),
    }).reset_index()
    result["Flagged %"] *= 100
    result["Flagged Order Value (million)"] /= 1e6
    return result


def flag_cards(rules, results):
    """Items with at least one flag. An item is counted once."""
    flagged = results[results["flagged"] == 1].merge(rules, on="rule_id")
    counts = flagged.groupby("strength")["item_id"].nunique()
    return pd.DataFrame([{"Items with Strong Flag": counts["Strong"],
                          "Items with Same Person Flag": counts["Same person"]}])


def add_savings(items, discount, acceptance, window, cost_of_money):
    """Keep the items that are ready in time and calculate the ESTIMATED saving."""
    ready = items[(items["in_savings_estimate"] == 1) & (items["days_to_ready"] <= window)].copy()

    # We pay on the last day of the window. Items cleared sooner cost nothing extra.
    days_earlier = (ready["days_to_clear"] - window).clip(lower=0)
    ready["net_saving"] = ready["order_value_eur"] * acceptance / 100 * (
        discount / 100 - cost_of_money / 100 * days_earlier / 365)
    return ready


def savings_scenarios(items):
    """The three slider settings from check_totals.md."""
    rows = []
    for discount, acceptance, window in [(1, 10, 10), (2, 25, 15), (3, 40, 20)]:
        ready = add_savings(items, discount, acceptance, window, 6)
        rows.append({"Discount percent": discount, "Acceptance percent": acceptance, "Payment window": window,
                     "Value Ready in Time (million)": ready["order_value_eur"].sum() / 1e6,
                     "Net Saving (million)": ready["net_saving"].sum() / 1e6})
    return pd.DataFrame(rows)


def top_vendors(items, ready, count):
    """The vendors with the most value ready in time."""
    table = ready.groupby("vendor_id").agg(value=("order_value_eur", "sum"), saving=("net_saving", "sum"))
    table = table.nlargest(count, "value") / 1e6
    vendors = items.groupby("vendor_id")
    return pd.DataFrame({
        "vendor_id": table.index,
        "Items": vendors.size()[table.index].to_numpy(),
        "Value Ready in Time (million)": table["value"].to_numpy(),
        "Net Saving (million)": table["saving"].to_numpy(),
        "Late %": 100 * vendors["is_late"].mean()[table.index].to_numpy(),
    })


# ---------- COMPARING WITH SQL ----------

def compare_with_sql(results):
    """Compare every table with the SQL totals. Return a list of differences."""
    db = duckdb.connect()
    for file in FILES.glob("*.parquet"):
        db.execute(f"CREATE VIEW {file.stem} AS SELECT * FROM '{file.as_posix()}'")
    queries = (PROJECT / "sql" / "21_powerbi_totals.sql").read_text(encoding="utf-8").split(";")

    differences = []
    for query, (page, ours) in zip(queries, results.items(), strict=True):
        theirs = db.execute(query).df()
        if list(theirs.columns) != list(ours.columns) or len(theirs) != len(ours):
            differences.append(f"{page}: different shape")
            continue
        for column in theirs.columns:
            if pd.api.types.is_numeric_dtype(theirs[column]):
                # SQL numbers are rounded, so allow a small rounding difference
                gap = (theirs[column].astype(float) - ours[column].astype(float)).abs().max()
                equal = not gap > 0.051 and (theirs[column].isna() == ours[column].isna()).all()
                # Small amounts in million EUR need a stricter check
                if "Net Saving" in column:
                    # The vendor table has 3 decimals, the scenario table has 2
                    equal = gap <= (0.00051 if page == "Top vendors" else 0.0051)
            else:
                equal = theirs[column].tolist() == ours[column].tolist()
            print(f"{'OK       ' if equal else 'DIFFERENT'} {page}: {column}")
            if not equal:
                differences.append(f"{page}: {column}")
    return differences


# ---------- DRAWING ----------

def new_page(title, note, cards):
    """Start a page with a title, a row of cards and a note at the bottom."""
    figure = plt.figure(figsize=(14, 8.5))
    figure.text(0.03, 0.95, title, fontsize=18, weight="bold", color=DARK)
    figure.text(0.03, 0.025, note, fontsize=9, color=GREY)
    for number, (name, value) in enumerate(cards.items()):
        left = 0.03 + number * 0.16
        figure.text(left, 0.885, name, fontsize=10, color=GREY)
        figure.text(left, 0.835, value, fontsize=19, color=DARK)
    return figure


def quiet_axes(axes, title):
    """Give every chart the same simple look."""
    axes.set_title(title, loc="left", fontsize=11, color=DARK)
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color("#c2c2c2")
    axes.tick_params(colors=GREY, length=0, labelsize=9)
    axes.set_axisbelow(True)


def bar_chart(axes, names, values, title, number_format, colors=BLUE):
    """Draw horizontal bars, largest on top, with the number at the end."""
    quiet_axes(axes, title)
    bars = axes.barh(list(names), list(values), color=colors, height=0.6)
    axes.bar_label(bars, labels=[number_format.format(v) for v in values], padding=4, fontsize=9, color=DARK)
    axes.invert_yaxis()
    axes.set_xticks([])
    axes.spines["bottom"].set_visible(False)
    axes.margins(x=0.12)


def draw_table(axes, table, formats, widths, title):
    """Draw a table. formats says how to write each number column."""
    axes.axis("off")
    axes.set_title(title, loc="left", fontsize=11, color=DARK)
    text = table.copy().astype(object)
    for column, number_format in formats.items():
        text[column] = ["-" if pd.isna(v) else number_format.format(v) for v in table[column]]
    drawing = axes.table(cellText=text.to_numpy(), colLabels=[c.replace(" (million)", "\n(million)") for c in table.columns],
                         colWidths=widths, bbox=[0, 0, 1, 1])
    drawing.auto_set_font_size(False)
    drawing.set_fontsize(8.5)

    # Only thin horizontal lines, text to the left and numbers to the right
    for (row, column), cell in drawing.get_celld().items():
        cell.visible_edges = "B"
        cell.set_edgecolor(LIGHT)
        cell.get_text().set_color(GREY if row == 0 else DARK)
        cell.get_text().set_horizontalalignment("right" if table.columns[column] in formats else "left")


def save_page(figure, name):
    """Save the page as a picture."""
    figure.savefig(PICTURES / f"{name}.png", dpi=110)
    plt.close(figure)


def draw_overview(items, results):
    main = results["Overview"].iloc[0]
    figure = new_page("Purchase-to-pay: overview",
                      "Days use orders from January to June 2018 and cleared items only. Consignment items have no order value in the log. "
                      "Data: BPI Challenge 2019, 4TU.ResearchData.",
                      {"Items": f"{main['Items']:,.0f}", "Order Value": f"€{main['Order Value (million)']:,.1f}M",
                       "Cleared": f"{main['Cleared %']:.1f}%", "Median Days to Clear": f"{main['Median Days to Clear']:.1f}",
                       "P90 Days to Clear": f"{main['P90 Days to Clear']:.1f}", "Rework": f"{main['Rework %']:.1f}%"})

    # Line chart: orders and clearings per month
    months = results["Items by month"]
    axes = figure.add_axes([0.06, 0.42, 0.42, 0.33])
    quiet_axes(axes, "Items ordered and first cleared per month")
    axes.grid(axis="y", color=LIGHT, linewidth=0.8)
    axes.plot(months["year_month"], months["Items"], color=BLUE, linewidth=2, label="Ordered")
    axes.plot(months["year_month"], months["Items First Cleared"], color=ORANGE, linewidth=2, label="First cleared")
    axes.set_ylim(bottom=0)
    axes.yaxis.set_major_formatter("{x:,.0f}")
    axes.set_xticks(range(0, len(months), 2), months["year_month"][::2])
    axes.legend(frameon=False, fontsize=9, labelcolor=GREY, loc="lower center")

    # Bar chart: status of all items
    status = items["case_status"].value_counts()
    bar_chart(figure.add_axes([0.66, 0.42, 0.31, 0.33]), status.index, status, "Status at the end of the log", "{:,.0f}")

    draw_table(figure.add_axes([0.03, 0.08, 0.94, 0.25]), results["Overview by category"],
               {"Items": "{:,.0f}", "Order Value (million)": "{:,.1f}", "Cleared %": "{:.1f}",
                "Median Days to Clear": "{:.1f}", "Rework %": "{:.1f}"},
               [0.3, 0.12, 0.16, 0.12, 0.18, 0.12], "By item category")
    save_page(figure, "1_overview")


def draw_bottlenecks(results):
    waits = results["Biggest waits"]
    figure = new_page("Where does the time go?",
                      "Orders from January to June 2018. Waiting is not always delay: it can include agreed payment terms, which the log does not contain.",
                      {"Item category": CATEGORY})
    # Break the long names into two lines so they fit
    names = waits["waiting_between"].str.replace(" > ", " >\n")
    bar_chart(figure.add_axes([0.19, 0.42, 0.26, 0.35]), names, waits["Share of Waiting %"],
              "Five biggest waits, percent of all waiting days", "{:.1f}")
    draw_table(figure.add_axes([0.49, 0.42, 0.48, 0.35]), waits.assign(waiting_between=names),
               {"Items on Path": "{:,.0f}", "Median Wait": "{:.1f}", "P90 Wait": "{:.1f}", "Share of Waiting %": "{:.1f}"},
               [0.38, 0.15, 0.14, 0.12, 0.21], "The same waits in days")
    draw_table(figure.add_axes([0.03, 0.12, 0.94, 0.18]), results["Stages"],
               {"Simple Items": "{:,.0f}", "Median Order to Receipt": "{:.1f}", "Median Receipt to Invoice": "{:.1f}",
                "Median Invoice to Clear": "{:.1f}"},
               [0.3, 0.13, 0.19, 0.19, 0.19], "Days per stage, items with one receipt, one invoice and one clearing (all categories)")
    save_page(figure, "2_bottlenecks")


def draw_compliance(results):
    rules, cards = results["Flags by rule"], results["Flag cards"].iloc[0]
    figure = new_page("Flags for review",
                      "A flag is a reason to look, not proof of a mistake or fraud. Order value is not money lost. "
                      "Most M2 flags are invoices that were cancelled before clearing.",
                      {"Items with Strong Flag": f"{cards['Items with Strong Flag']:,}",
                       "Items with Same Person Flag": f"{cards['Items with Same Person Flag']:,}"})

    # One colour for each kind of flag
    colors = {"Strong": BLUE, "Weak": ORANGE, "Same person": GREEN}
    axes = figure.add_axes([0.06, 0.08, 0.22, 0.68])
    bar_chart(axes, rules["rule_name"].str[:2], rules["Items Flagged"], "Items flagged per rule", "{:,.0f}",
              rules["strength"].map(colors))
    axes.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()], colors.keys(),
                frameon=False, fontsize=9, labelcolor=GREY, loc="upper right")
    draw_table(figure.add_axes([0.32, 0.08, 0.65, 0.68]), rules,
               {"Items Tested": "{:,.0f}", "Items Flagged": "{:,.0f}", "Flagged %": "{:.2f}", "Flagged Order Value (million)": "{:,.1f}"},
               [0.44, 0.12, 0.11, 0.11, 0.09, 0.15], "All rules")
    save_page(figure, "3_compliance")


def draw_savings(items):
    ready = add_savings(items, DISCOUNT_PERCENT, ACCEPTANCE_PERCENT, PAYMENT_WINDOW, COST_OF_MONEY_PERCENT)
    vendors = top_vendors(items, ready, 10)
    figure = new_page("Vendors and estimated early-payment savings",
                      f"Estimate for items cleared in 2018. ASSUMPTIONS, not data: {DISCOUNT_PERCENT}% discount, {ACCEPTANCE_PERCENT}% acceptance, "
                      f"{PAYMENT_WINDOW}-day window, {COST_OF_MONEY_PERCENT}% cost of money. "
                      "Late = cleared more than 60 days after the vendor's invoice date (our definition).",
                      {"Estimated Net Saving": f"€{ready['net_saving'].sum() / 1e6:,.2f}M",
                       "Value Ready in Time": f"€{ready['order_value_eur'].sum() / 1e6:,.1f}M"})
    bar_chart(figure.add_axes([0.11, 0.09, 0.3, 0.66]), vendors["vendor_id"], vendors["Value Ready in Time (million)"],
              "Ten vendors with the most value ready in time, million EUR", "{:.1f}")
    draw_table(figure.add_axes([0.47, 0.09, 0.5, 0.66]), vendors,
               {"Items": "{:,.0f}", "Value Ready in Time (million)": "{:.1f}", "Net Saving (million)": "{:.3f}", "Late %": "{:.1f}"},
               [0.26, 0.14, 0.26, 0.2, 0.14], "The same vendors")
    save_page(figure, "4_vendors_and_savings")


if __name__ == "__main__":
    # Load the exported files
    items, waits, results, rules, kinds, dates = [
        pd.read_parquet(FILES / f"{name}.parquet")
        for name in ["items", "waits", "rule_results", "rules", "item_kinds", "dates"]]

    # Add the category to each item, like the relationship in Power BI does
    items = items.merge(kinds[["item_key", "item_category"]], on="item_key")

    # Calculate everything, in the same order as the queries in the SQL file
    tables = {
        "Overview": overview(items).to_frame().T,
        "Overview by category": overview_by_category(items),
        "Items by month": items_by_month(items, dates),
        "Biggest waits": biggest_waits(items, waits, "3-way match, invoice before GR"),
        "Stages": stages(items),
        "Flags by rule": flags_by_rule(items, rules, results),
        "Flag cards": flag_cards(rules, results),
        "Savings": savings_scenarios(items),
        "Top vendors": top_vendors(items, add_savings(items, 2, 25, 15, 6), 5),
    }

    # Stop if Python and SQL do not agree
    differences = compare_with_sql(tables)
    if differences:
        sys.exit(f"STOP: Python and SQL differ: {differences}")
    print("Python and SQL agree on every number.")

    # Draw the pages. The chosen category can differ from the one we checked.
    tables["Biggest waits"] = biggest_waits(items, waits, CATEGORY)
    PICTURES.mkdir(exist_ok=True)
    draw_overview(items, tables)
    draw_bottlenecks(tables)
    draw_compliance(tables)
    draw_savings(items)
    print("Saved four pages in docs/dashboard/")
