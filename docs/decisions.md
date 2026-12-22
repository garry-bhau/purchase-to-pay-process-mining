# Decisions and assumptions

Each entry says what was decided, why, and what it affects.

## Phase 0: Setup

### D001: Python 3.14
All required libraries have ready-made builds for Python 3.14, so no second
Python version is needed.

### D002: Pinned library versions
`requirements.txt` fixes the exact version of each library used directly, so
the same code gives the same numbers later.

### D003: Data stays out of git
The raw log is about 729 MB and is publicly available. Files in `data/raw/` and
`data/processed/` are ignored by git and can be recreated by running the code.

### D004: No JupyterLab
VS Code opens notebooks directly and needs only `ipykernel`.

### D005: DuckDB 2.0 syntax
DuckDB 2.0 removed `fetchone()` on query results made with `duckdb.sql()`.
We use `fetchall()` instead. Older tutorials may show the previous syntax.

## Phase 1: Load and validate

### D006: Read the log one case at a time
The raw file is a single 729 MB line of text. Reading it one case at a time
with `lxml` keeps memory use low.

### D007: Two tables, cases and events
The log stores details such as vendor and company once per case. Keeping cases
and events separate avoids repeating those details on every event.

### D008: Keep the original event order
Several events in a case can have exactly the same time. `event_number` keeps
their position in the raw file. This is file order, not proof of true order.

### D009: NONE is not a user
The log uses the word NONE when no user was recorded. We do not count it as a
user. This gives 627 users, the same as the published total.

### D010: Times stay in UTC
The raw file stores times in UTC. We have not converted them to local time.

### D011: Nothing is removed in Phase 1
Strange dates and missing users are kept. Phase 2 will investigate them.

## Phase 2: Clean and explore

All counts are in `docs/data_quality.md`.

### D012: Remove events with impossible dates, keep their cases
We keep events from 1 January 2017 up to and including 18 January 2019 (UTC).
Every event outside this range is a vendor invoice or debit memo date. The
other steps of those cases are fine, so the cases stay.
Assumption: the 2017 start is our choice. Some dates in 2017 may also be
wrong, but we cannot prove it.

### D013: Vendor dates are days, not times
They are always 23:59 Dutch time. Never use them to measure hours, or to decide
which of two steps came first on the same day.

### D014: Unfinished cases are labelled, not removed
`case_status` shows how far each case got. Removing unfinished cases would
hide slow ones and make the process look faster than it is.
"Cleared" means at least one invoice was cleared, not necessarily all.
Limit: the status does not take cancelled invoices or receipts into account.

### D015: Order value is the value at order creation
The value repeats on the events of a case, so adding up events is wrong. We use
one value per case, taken from "Create Purchase Order Item".
Limit: in some cases the value changes later. For those, the value at creation
may be lower or higher than what was finally paid.

### D016: Missing users stay as "not recorded"
We do not guess who did a step. Segregation of duties cannot be tested for steps
without a user, especially "Record Service Entry Sheet".

### D017: Exact copies are kept
One order can have many real receipts in the same minute, and times have no
seconds. We cannot prove that the copies are mistakes.

### D018: Use vendor_id, not vendor_name
Some names are shared by several vendor IDs.

## Phase 3: SQL model

Results are in `docs/waiting_time.md`.

### D019: Star schema in one DuckDB file
Two fact tables (`fact_events`, `fact_cases`) and five dimensions (`dim_vendor`,
`dim_user`, `dim_activity`, `dim_item`, `dim_date`). The file
`data/processed/p2p.duckdb` can be rebuilt with `src/build_model.py`.

### D020: dim_item describes kinds of items
One row per different combination of category, type, company, document type and
spend details. One row per case would only repeat `fact_cases`.

### D021: Calendar days use Dutch time
The company operates from the Netherlands. Exact times stay in UTC, which does
not change durations.

### D022: What counts as rework
Rework is a correction: changing price, quantity, currency, payment term,
storage location or rejection indicator, cancelling a receipt or invoice, or
reactivating a deleted item. Repeated receipts are not rework, because partial
deliveries are normal. This list is our own judgement.

### D023: Durations use the first receipt, invoice and clearing
In cases with several receipts or invoices we cannot be sure which ones belong
together. Step-by-step durations are therefore reported only for simple cases:
one goods receipt, one invoice, one clearing.

### D024: Duration results use orders from January to June 2018
Later orders had less time to finish. Including them would favour fast cases.
Only cleared cases have a duration, so cases that never finished are not in it.

### D025: Waiting is not always delay
The time from invoice to clearing includes agreed payment terms. The log does
not contain those terms, so we cannot say how much of the time is avoidable.

## Phase 4: Process mining

Results are in `docs/process_mining.md` and `docs/process_maps/`.

### D026: One process map per item category
Each category has its own matching rules. A single map would mix them and show
a process that no item really follows.

### D027: Same period as Phase 3
Variants, bottlenecks and maps use items ordered from January to June 2018.
Unfinished items are included, so the maps also show where items stop.

### D028: Bottlenecks are ranked by total waiting days
This needs a wait to be both long and common. The median and p90 are shown next
to it. On the maps, red means at least 10% of all waiting days in the category.

### D029: Rare paths are hidden on the maps
Paths used by under 5% of items are not drawn, only to keep the maps readable.
They are still included in all counts.

### D030: Two tools must agree
`src/process_maps.py` compares our SQL counts with PM4Py and stops if any differ.

### D031: "End" is the last step in the log
It does not prove that the item was finished in real life.

## Phase 5: Compliance

Rules are in `docs/compliance_rules.md`, results in `docs/compliance_results.md`.

### D032: Rules were agreed before they were run
This cannot be checked in git, because the rules and results are in the same
commit. In later work, the plan is committed before the results.
The 11 matching rules and 5 same-person rules were not changed after seeing the
results. Extra tables were added to explain the flags, not to reduce them.

### D033: Clearing a cancelled invoice is probably bookkeeping
Most M2 flags are items whose invoice had been cancelled before the clearing.
Such a clearing may only close the cancelled pair in the accounts. The flags
stay in the M2 count, but this must be said next to the number. Most B1 flags
are explained in the same way.

### D034: Zero results were checked separately
A1, S2 and S3 gave zero flags. A separate pandas calculation gave the same
result. No person recorded both an order and an invoice, or both a goods receipt
and an invoice, anywhere in the log. This fits with strict user rights, but
the log alone cannot prove how the system was set up.

### D035: Waiting times are shown with the share of cleared items
Durations exist only for cleared items. In 2-way match that is a small minority,
so the median must not be read without the share.

## Phase 6: Early-payment discounts

Written before the results were calculated. Results are in `docs/savings.md`.

### D036: The assumptions (none of these are in the data)
| Input | Low | Base | High |
|---|---:|---:|---:|
| Discount rate | 1% | 2% | 3% |
| Share of value where the vendor accepts | 10% | 25% | 40% |
| Days to pay after the vendor's invoice date | 10 | 15 | 20 |
| Yearly cost of money | 6% | 6% | 6% |

"2% if paid within 10 days" is a well-known discount term. The other values are
our own judgement. A finance team should replace them with real figures.

### D037: Which items are included
Items first cleared in 2018, with a vendor invoice date and an order value above
zero. Items cleared without an active invoice (rule M2) are left out, because
that clearing is probably not a payment. Orders from before 2018 are not in the
log, so payments in early 2018 are too low and nothing is scaled up.

### D038: When an item is ready to pay
When the invoice is recorded, the goods have arrived (if there is a receipt), and
the payment block is removed (if there was one). An item can only earn the
discount if it is ready within the payment window.

### D039: Net saving
Net saving = discount - cost of paying earlier.
We assume payment on the last day of the window. Cost = value x yearly cost of
money x days earlier / 365. Items already cleared within the window cost nothing.

### D040: Several invoices in one item
The whole order value follows the dates of the first invoice. The log does not
show the amount of each invoice.

### D041: The clearing date is used as the payment date
The log has no payment event. "Clear Invoice" is the closest step, but the money
may have left the company on another day.

### D042: Weak offers are not filtered out
The estimate accepts every offer, even where paying early costs more than the
discount. With money at 6% a year, a 1% discount pays for about 61 days
(1% / 6% x 365). A real team would refuse the bad offers. The scenarios and
assumptions were not changed after seeing the results.

## Phase 7: Late-invoice model

Decided before any model was trained.

### D043: "Late" means cleared more than 60 days after the vendor's invoice date
The log has no due dates. EU Directive 2011/7/EU generally uses 60 days as the
limit between businesses unless both sides clearly agree on longer. This is our
definition. It does not show that a law or a contract was broken.

### D044: Unfinished items
An item still open after more than 60 days is late. An item still open with 60
days or fewer is unknown. It is left out and counted, never called on time.

### D045: Split by time
Train: orders from January to April 2018. Tune: May. Gap: June and July.
Test: August and September. Later orders have too many unknown answers.
The test months are used once, after all choices are made.

### D046: Only facts known when the order is created
Vendor history counts only invoices cleared before the order day. The vendor's
invoice date is not used as an input, even if it is before the order, because
the company may not have seen that invoice yet.

### D047: Limit of the time split
The test starts on 1 August. By then the answer was still unknown for some items
in Train and for a larger part of Tune (see `docs/late_model.md`). Tune is used
only to choose the version and the number of trees, so the effect should be
small, but the split is slightly kinder than real life.

### D048: The version without vendor history was chosen
The choice was made on May only. The log starts in January, so most training
orders have no history, while nearly all test orders do. The model still knows
the vendor through `vendor_id`.

### D049: LightGBM is only slightly better than the vendor baseline
We did not tune it further. For daily use the baseline is easier to explain and
nearly as good. The result says that late clearing here depends mostly on the
vendor, which fits with different payment terms per vendor. The log cannot
confirm this.

## Phase 8: Power BI

### D050: Short numbers instead of long IDs in the big tables
`item_id` replaces `case_id` in `waits` and `rule_results`, to keep the file small.

### D051: Totals come from the exported files
`powerbi/check_totals.md` is calculated from the same files that Power BI reads.

### D052: Consignment items have no order value
All consignment items have an order value of zero in the log, so total order
value describes the other three categories only.

### D053: Late share uses orders until September 2018
Later orders have too many unknown answers.

### D054: Dashboard in Python as a temporary stand-in
`src/dashboard_in_python.py` calculates the four pages in pandas and compares
every number with the SQL totals. It has no slicers. The Power BI file is still
to be built, and its DAX measures have not been tested in Power BI yet.

## Phase 9: Delivery

### D055: Numbers in the documents
Every result in the README and the memo appears in
a report that is created by the code.

### D056: The Power BI dashboard is not claimed
The README says that only the preparation is done. This must be updated after the
dashboard is built and checked against `powerbi/check_totals.md`.

## After Phase 9: Repository clean-up

### D057: No notebooks
The analysis is in scripts and SQL files, so the empty `notebooks/` folder and
`ipykernel` were removed. This replaces D004.

### D058: No separate SHAP library
LightGBM calculates SHAP values itself (`pred_contrib=True`), and the code uses
that. The `shap` library was never imported, so it was removed.

### D059: MIT licence
It covers the code and documents. The dataset keeps its own licence, CC BY 4.0.

### D060: Tests run on GitHub
The tests need no raw data, so GitHub can run them after every push. The full
analysis still runs only on a computer that has the log.

## Corrections after a review of the finished project

### D061: The long wait is not called a delay
The first version led with the 47-day wait as the place where time is lost. A
check per vendor showed that most of it follows each vendor's usual time. The
README and memo now say this first. The usual time was also calculated on
January to March orders and tested on April to June orders, and the pattern held.

### D062: How a vendor's usual time is measured
It is the median number of days from the vendor's invoice date to clearing, for
simple cases of vendors with at least 20 such cases. "Near" means within 10
days. Both limits are our own choice. A vendor that is always paid late would
also look regular, so this does not prove that the waiting was agreed.

### D063: The savings estimate is not a headline
The base case of EUR 1.01 million depends on an acceptance rate without a source.
The README and memo now show a table of assumptions and the break-even days.
The scenarios and their results were not changed.

### D064: Discount talks with five vendors are optional advice
At 25% acceptance they are worth about EUR 0.21 million together, so the payment
terms and the review of flagged items come first.
