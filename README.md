# Where does the money wait? Process mining on a purchase-to-pay log

An analysis of 251,734 purchase order items from a multinational paint and
coatings company, from the order to the cleared invoice. It uses Python, SQL
(DuckDB), PM4Py and LightGBM on the public BPI Challenge 2019 event log.

![Process map for the largest item category](docs/process_maps/3way_invoice_before_gr.png)

*The largest category, "3-way match, invoice before goods receipt (GR)". Each arrow shows the
share of items and the median wait. Red arrows hold at least 10% of all waiting days.*

## Key findings

**1. Where is time lost?** The longest stage comes after the invoice is recorded.
Half of the cleared items took more than about 79 days from order to cleared invoice. In
the largest category, the median wait between recording and clearing the invoice was
47.0 days, against 9.8 days between ordering and receiving the goods.
([waiting times](docs/waiting_time.md), [bottlenecks](docs/process_mining.md))

**2. Where are rules broken?** Matching mostly works. 2,537 items have a strong flag,
about 1% of all items, and most of those look like bookkeeping after a cancelled invoice. The
clearest cases to review are 189 items that were cleared with an active invoice but no
goods receipt. The same person created the order and recorded the goods receipt for
5,149 items. All flags are **for review**, not proof of a mistake or fraud.
([rules](docs/compliance_rules.md), [results](docs/compliance_results.md))

**3. What could early-payment discounts be worth?** An **estimated** €1.01 million net
in the base case, with a range from €0.05 million to €3.45 million. The base case
**assumes** a 2% discount, that vendors accept for 25% of the value, payment within 15 days
and a 6% yearly cost of money. None of these are in the data.
([savings](docs/savings.md))

**4. Can late invoices be predicted when the order is created?** Yes, but a complex
model is hardly needed. LightGBM reached a PR-AUC of 0.948 on later orders, and a
simple baseline using only the vendor's past late rate reached 0.943. Random guessing
gives 0.586. "Late" means cleared more than 60 days after the vendor's invoice date,
which is our own definition. ([model](docs/late_model.md))

## Limitations

- **No payment terms or due dates in the log.** Part of the waiting may be agreed. We
  cannot say how much is avoidable, or whether an invoice was contractually late.
- **Amounts could not be matched.** The value field mostly repeats the order value, so we
  checked the order of steps, not whether the invoice and receipt amounts agree.
- **Missing users.** 25% of events have no user, including every service entry sheet, so
  some same-person checks were not possible.
- **Unfinished items.** The log ends in January 2019. Waiting times use orders from
  January to June 2018 and describe cleared items only. In 2-way match only 28.6% of
  those items were cleared, so its times describe a minority.
- **One company, one year.** The results should not be applied to other companies.

All choices and assumptions are listed in [docs/decisions.md](docs/decisions.md).

## Dashboard

| | |
|---|---|
| ![Overview page](docs/dashboard/1_overview.png) | ![Bottlenecks page](docs/dashboard/2_bottlenecks.png) |
| ![Compliance page](docs/dashboard/3_compliance.png) | ![Savings page](docs/dashboard/4_vendors_and_savings.png) |

These pages are drawn in Python. The tables, DAX measures and build guide for a Power BI
version are in [powerbi/](powerbi/), but that version has not been built yet.

## How it works

1. **Load:** read the 729 MB XES log one case at a time and save it as Parquet. Five
   totals are checked against the published ones, and the run stops if any differ.
2. **Clean:** remove 104 events with impossible dates. No items are removed.
3. **Model:** build a star schema in DuckDB, with window functions for waiting time.
4. **Analyse:** process maps, compliance rules, savings scenarios and the prediction model.
5. **Check:** 34 tests on small made-up cases. PM4Py must agree with the SQL counts, and
   pandas must agree with the SQL dashboard totals.

| Folder | Contents |
|---|---|
| [sql/](sql/) | All queries, numbered in the order they run |
| [src/](src/) | Python scripts |
| [tests/](tests/) | Tests |
| [docs/](docs/) | Results, rules, decisions and the [two-page memo](docs/memo.pdf) |
| [powerbi/](powerbi/) | Build guide, DAX measures and check totals |

## Run it yourself

You need Python 3.14, [Graphviz](https://graphviz.org/download/) and about 2 GB of free
disk space. The commands are for Windows.

1. Download `BPI_Challenge_2019.xes` from
   [4TU.ResearchData](https://doi.org/10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1)
   into `data/raw/`.
2. Install the libraries:
   ```
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Run everything, then the tests:
   ```
   .venv\Scripts\python.exe src\run_all.py
   .venv\Scripts\python.exe -m pytest tests
   ```

The tests also run on GitHub after every push. They use made-up cases, so they
check the calculations, not the results on the full log.

## Licence

The code and documents are under the [MIT licence](LICENSE). The dataset is not included and
has its own licence, shown below.

## Credits

- **Data:** van Dongen, B. (2019). *BPI Challenge 2019*. 4TU.ResearchData.
  [DOI 10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1](https://doi.org/10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1),
  licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The company, users and
  vendors are anonymous, and the amounts were changed by the publisher.
- **Earlier work:** Porter, A., Masse, D., Visatemongkolchai, N., Seneviratne, J., Deokule, T.
  and Hartman, N. (CKM Analytix, 2019).
  [*Balancing Efficiency and Risk in Procure to Pay: Safely Realizing Cost Savings Using Process Mining Techniques*](https://icpmconference.org/2019/wp-content/uploads/sites/6/2019/07/BPI-Challenge-Submission-8.pdf).
  Their report studied several of the same topics first, including payment timing,
  discounts and users who perform several checking steps. The code and numbers here were
  produced separately.
