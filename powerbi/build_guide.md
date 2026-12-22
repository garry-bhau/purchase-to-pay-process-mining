# How to build the dashboard

You need Power BI Desktop and the files in `powerbi/data/`. If that folder is
empty, run `.venv\Scripts\python.exe src\export_powerbi.py` first.

Button names can differ slightly between Power BI versions. Save often with
Ctrl+S, as `powerbi/p2p_dashboard.pbix`.

## Step 1: Prepare a new file

1. Open Power BI Desktop and choose **Blank report**.
2. **File > Options and settings > Options**. Under **Current file > Data Load**:
   - Turn off **Auto date/time**. We have our own calendar table.
   - Turn off **Autodetect new relationships after data is loaded**. We draw them ourselves.
3. **View > Themes** (small arrow) **> Browse for themes** and choose `powerbi/theme.json`.

## Step 2: Load the seven tables

1. **Home > Get data > More...**, search for **Parquet**, then **Connect**.
2. Paste the full path of `powerbi\data\items.parquet` on your computer, then **OK > Load**.
   To get it, right-click the file in File Explorer, choose **Copy as path**, and
   remove the quotation marks after pasting.
3. Repeat for `waits`, `rule_results`, `vendors`, `item_kinds`, `rules` and `dates`.
4. Check that the tables on the right have exactly these names. If not,
   double-click a name to change it. The measures depend on them.

## Step 3: Draw the relationships

Open **Model view** (third icon on the left). Drag the first column onto the second.

| Drag from | Drop on | Type | Active |
|---|---|---|---|
| `vendors[vendor_id]` | `items[vendor_id]` | One to many | Yes |
| `item_kinds[item_key]` | `items[item_key]` | One to many | Yes |
| `dates[date]` | `items[created_date]` | One to many | Yes |
| `dates[date]` | `items[first_clear_date]` | One to many | **No** (dotted line) |
| `items[item_id]` | `waits[item_id]` | One to many | Yes |
| `items[item_id]` | `rule_results[item_id]` | One to many | Yes |
| `rules[rule_id]` | `rule_results[rule_id]` | One to many | Yes |

- **Cross filter direction** must be **Single** for all of them. Double-click a line to check.
- Create the `created_date` line before the `first_clear_date` line. Only one line
  between two tables can be active, and it should be the order date.

## Step 4: Mark the calendar

Right-click the `dates` table > **Mark as date table** > choose `date` > **Save**.

## Step 5: Create the four sliders

In **Report view**: **Modeling > New parameter > Numeric range**. Leave **Add
slicer to this page** on. Type the names exactly.

| Name | Data type | Minimum | Maximum | Increment | Default |
|---|---|---:|---:|---:|---:|
| Discount percent | Decimal number | 0 | 5 | 0.5 | 2 |
| Acceptance percent | Whole number | 0 | 100 | 5 | 25 |
| Payment window | Whole number | 5 | 30 | 5 | 15 |
| Cost of money percent | Whole number | 0 | 12 | 1 | 6 |

Power BI makes a small table and a measure for each, such as
`Discount percent Value`. You will move the four slicers to page 4 later.

## Step 6: Add the measures

**Fast way**
1. Open **DAX query view** (icon on the left).
2. Copy everything from `powerbi/measures.dax` into it and click **Run**.
3. Compare the result with the first table in `check_totals.md`.
4. Click **Update model with changes** to save the measures.

**Slow way, if the fast way does not work**
Right-click the `items` table > **New measure**. Paste one measure at a time,
without the words `MEASURE items` and the square brackets around the name:
`Items = COUNTROWS(items)`.

**Then set the formats.** Click a measure and use **Measure tools > Format**.

| Measures | Format |
|---|---|
| All with % in the name | Percentage, 1 decimal (Flagged %: 2 decimals) |
| Order Value, Flagged Order Value, Value Ready in Time, Net Saving | Currency, EUR |
| All with Days, Wait, or Median in the name | Decimal number, 1 decimal |
| The others | Whole number with thousands separator |

## Step 7: Page 1, Overview

Double-click the page tab and name it `Overview`.

1. **Title:** **Insert > Text box**: `Purchase-to-pay: overview`.
2. **Slicers** (a row at the top): `item_kinds[item_category]`, `item_kinds[company]`
   and `dates[year_month]`. Set each to **Dropdown** in the format pane.
3. **Six cards** (below the slicers), one each: `Items`, `Order Value`, `Cleared %`,
   `Median Days to Clear`, `P90 Days to Clear`, `Rework %`.
4. **Line chart** (left): X-axis `dates[year_month]`, Y-axis `Items` and `Items First Cleared`.
   Title: `Items ordered and first cleared per month`.
5. **Bar chart** (right): Y-axis `items[case_status]`, X-axis `Items`.
   Title: `Status at the end of the log`.
6. **Table** (bottom): `item_kinds[item_category]`, `Items`, `Order Value`, `Cleared %`,
   `Median Days to Clear`, `Rework %`.
7. **Note** (text box): `Days use orders from January to June 2018 and cleared items only.
   Consignment items have no order value in the log. Data: BPI Challenge 2019, 4TU.ResearchData.`

## Step 8: Page 2, Bottlenecks

1. **Title:** `Where does the time go?`
2. **Slicer:** `item_kinds[item_category]`. In the format pane, turn on **Single select**
   and choose `3-way match, invoice before GR`. The categories have different
   rules and should not be mixed.
3. **Bar chart** (left): Y-axis `waits[waiting_between]`, X-axis `Share of Waiting %`.
   In the **Filters** pane, open `waiting_between` > **Top N** > Top `5` > By value: `Waiting Days` > **Apply filter**.
   Title: `Five biggest waits, share of all waiting days`.
4. **Table** (right): `waits[waiting_between]`, `Items on Path`, `Median Wait`, `P90 Wait`,
   `Share of Waiting %`. Use the same Top N filter.
5. **Table** (bottom): `item_kinds[item_category]`, `Simple Items`, `Median Order to Receipt`,
   `Median Receipt to Invoice`, `Median Invoice to Clear`. To show all categories here:
   select the slicer, **Format > Edit interactions**, then click the **None** icon on this table.
6. **Note:** `Orders from January to June 2018. Waiting is not always delay: it can include
   agreed payment terms, which the log does not contain.`

## Step 9: Page 3, Compliance

1. **Title:** `Flags for review`
2. **Slicers:** `item_kinds[item_category]`, `item_kinds[company]`, `rules[strength]`.
3. **Two cards:** `Items with Strong Flag`, `Items with Same Person Flag`.
4. **Bar chart** (left): Y-axis `rules[rule_name]`, X-axis `Items Flagged`,
   Legend `rules[strength]`.
5. **Table** (right): `rules[rule_name]`, `rules[strength]`, `Items Tested`, `Items Flagged`,
   `Flagged %`, `Flagged Order Value`. In the format pane, turn **Totals** off: one
   item can be tested by many rules, so a total would count it many times.
6. **Note:** `A flag is a reason to look, not proof of a mistake or fraud. Order value is not
   money lost. Most M2 flags are invoices that were cancelled before clearing.`

## Step 10: Page 4, Vendors and Savings

1. **Title:** `Vendors and estimated early-payment savings`
2. **Move the four sliders here:** cut them from the first page (Ctrl+X) and paste them
   here (Ctrl+V). Put them together under a text box `Assumptions, not data`.
3. **Two cards:** `Value Ready in Time` and `Net Saving`. Rename the second one on this
   visual to `Estimated Net Saving`.
4. **Bar chart** (left): Y-axis `vendors[vendor_id]`, X-axis `Value Ready in Time`,
   **Top N** filter: Top `10` by `Value Ready in Time`.
5. **Table** (right): `vendors[vendor_id]`, `Items`, `Value Ready in Time`, `Net Saving`,
   `Median Days to Clear`, `Late %`.
6. **Note:** `Estimate for items cleared in 2018. The log has no discount terms. The four
   sliders are assumptions. Late means cleared more than 60 days after the vendor's
   invoice date, which is our own definition.`

## Step 11: Check your numbers

Compare each page with [check_totals.md](check_totals.md). Clear all slicers first.

| If this happens | Check this |
|---|---|
| Every row shows the same number | A relationship is missing (step 3) |
| `Items First Cleared` equals `Items` | The second date line is missing or active |
| `Net Saving` is empty or zero | Slider names must match step 5 exactly |
| Net Saving does not match | The four sliders must be at 2, 25, 15 and 6 |
| A measure shows an error | A table name is different (step 2) |
