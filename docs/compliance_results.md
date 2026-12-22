# Compliance results: flags for review

Created by `src/run_compliance.py`. Do not edit by hand.

## Matching rules

Every flag is for review, not proof of a problem. Percent uses only the items the rule can test. Order value is the value of the flagged items, not money lost.

| rule_id | strength | description | items_tested | items_flagged | percent | order_value_million_eur |
|---|---|---|---|---|---|---|
| A1 | Strong | Invoice after GR: invoice without a receipt | 11,128 | 0 | 0 | 0 |
| A2 | Strong | Invoice after GR: cleared without a receipt | 9,676 | 1 | 0.01 | 0 |
| B1 | Strong | Invoice before GR: cleared without a receipt | 173,698 | 741 | 0.43 | 2.2 |
| D1 | Strong | Consignment: invoice not expected | 14,498 | 0 | 0 | 0 |
| M2 | Strong | Cleared without an active invoice | 183,677 | 2,344 | 1.28 | 9.3 |
| M3 | Strong | Invoiced or cleared after deletion | 8,542 | 13 | 0.15 | 0.1 |
| A3 | Weak | Invoice after GR: more invoices than goods receipts | 11,128 | 285 | 2.56 | 10.3 |
| B2 | Weak | Invoice before GR: no block removal logged | 15,062 | 399 | 2.65 | 2 |
| C1 | Weak | 2-way match: receipt not expected | 1,044 | 0 | 0 | 0 |
| M1 | Weak | Vendor invoice dated before the order | 209,887 | 3,621 | 1.73 | 49.4 |
| M4 | Weak | Price changed after the invoice | 211,379 | 2,374 | 1.12 | 87.8 |

## Rules for all categories, split by category

M1 to M4 apply to every category.

| rule_id | item_category | items_tested | items_flagged | percent |
|---|---|---|---|---|
| M1 | 2-way match | 685 | 605 | 88.32 |
| M1 | 3-way match, invoice after GR | 10,709 | 347 | 3.24 |
| M1 | 3-way match, invoice before GR | 198,493 | 2,669 | 1.34 |
| M2 | 2-way match | 303 | 10 | 3.3 |
| M2 | 3-way match, invoice after GR | 9,676 | 133 | 1.37 |
| M2 | 3-way match, invoice before GR | 173,698 | 2,201 | 1.27 |
| M3 | 2-way match | 9 | 0 | 0 |
| M3 | 3-way match, invoice after GR | 321 | 0 | 0 |
| M3 | 3-way match, invoice before GR | 7,798 | 13 | 0.17 |
| M3 | Consignment | 414 | 0 | 0 |
| M4 | 2-way match | 687 | 1 | 0.15 |
| M4 | 3-way match, invoice after GR | 11,128 | 241 | 2.17 |
| M4 | 3-way match, invoice before GR | 199,564 | 2,132 | 1.07 |

## Items with at least one strong matching flag

An item with several strong flags is counted once. Percent uses all items in the category.

| item_category | items | items_with_strong_flag | percent |
|---|---|---|---|
| 2-way match | 1,044 | 10 | 0.96 |
| 3-way match, invoice after GR | 15,182 | 133 | 0.88 |
| 3-way match, invoice before GR | 221,010 | 2,394 | 1.08 |
| Consignment | 14,498 | 0 | 0 |

## Cleared without an active invoice, a closer look

If an invoice was recorded and then cancelled, clearing may only close the cancelled pair in the accounts. That is normal bookkeeping.

| situation | items |
|---|---|
| Every earlier invoice had been cancelled | 1,936 |
| No invoice was ever recorded | 384 |
| Invoice recorded only after the clearing | 24 |

## Cleared without a receipt, a closer look

Shows whether a receipt appears later, never appears, or was cancelled.

| rule_id | situation | items |
|---|---|---|
| A2 | No receipt in the log | 1 |
| B1 | No receipt in the log | 565 |
| B1 | Receipt recorded only after the clearing | 89 |
| B1 | Every earlier receipt had been cancelled | 87 |

## Cleared without a receipt, was a real invoice open

If no invoice was active either (rule M2), the clearing may only close a cancelled invoice. The most important cases to review are those with an active invoice.

| rule_id | situation | items | order_value_million_eur |
|---|---|---|---|
| A2 | No active invoice either | 1 | 0 |
| B1 | Active invoice, but no receipt | 189 | 0.92 |
| B1 | No active invoice either | 552 | 1.3 |

## Segregation of duties

Same person did both steps. Items that have both steps but no human user on one of them cannot be tested.

| rule_id | description | items_with_both_steps | cannot_be_tested | items_tested | items_flagged | percent | order_value_million_eur |
|---|---|---|---|---|---|---|---|
| S1 | Created order and recorded goods receipt | 234,479 | 50,123 | 184,356 | 5,149 | 2.79 | 84.9 |
| S2 | Created order and recorded invoice | 211,379 | 22,803 | 188,576 | 0 | 0 | 0 |
| S3 | Recorded goods receipt and invoice | 210,370 | 38,541 | 171,829 | 0 | 0 | 0 |
| S4 | Recorded invoice and removed payment block | 55,800 | 16,422 | 39,378 | 1,427 | 3.62 | 23.8 |
| S5 | Recorded and cleared invoice | 183,293 | 13,768 | 169,525 | 2,526 | 1.49 | 61.5 |

## How concentrated the same-person flags are

Users who appear in at least one flag, and the share of flagged items that involve the five most frequent users. Names are anonymous.

| rule_id | items_flagged | users_involved | top_5_users_percent |
|---|---|---|---|
| S1 | 5,149 | 47 | 73.6 |
| S4 | 1,427 | 2 | 100 |
| S5 | 2,526 | 15 | 81.8 |
