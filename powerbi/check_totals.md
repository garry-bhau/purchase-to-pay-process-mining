# Totals to check the dashboard against

Created by `src/export_powerbi.py`. Do not edit by hand.

## Overview page

No slicer selected.

| Items | Order Value (million) | Cleared Items | Cleared % | Median Days to Clear | P90 Days to Clear | Rework % |
|---|---|---|---|---|---|---|
| 251,734 | 996.8 | 183,677 | 73 | 79.1 | 129 | 13.4 |

## Overview page by item category

Select one category in the slicer, or compare with the table visual.

| item_category | Items | Order Value (million) | Cleared % | Median Days to Clear | Rework % |
|---|---|---|---|---|---|
| 2-way match | 1,044 | 13.2 | 29 | 9.1 | 1.8 |
| 3-way match, invoice after GR | 15,182 | 199.9 | 63.7 | 78.9 | 17.5 |
| 3-way match, invoice before GR | 221,010 | 783.7 | 78.6 | 79.1 | 13.4 |
| Consignment | 14,498 | 0 | 0 | - | 9.4 |

## Overview page, items ordered and cleared by month

Compare a few points of the line chart.

| year_month | Items | Items First Cleared |
|---|---|---|
| 2018-01 | 21,251 | 257 |
| 2018-02 | 20,815 | 2,792 |
| 2018-03 | 24,707 | 9,607 |
| 2018-04 | 22,389 | 14,670 |
| 2018-05 | 23,023 | 18,478 |
| 2018-06 | 22,448 | 19,054 |
| 2018-07 | 21,128 | 19,183 |
| 2018-08 | 20,227 | 20,401 |
| 2018-09 | 17,916 | 18,061 |
| 2018-10 | 22,047 | 18,069 |
| 2018-11 | 21,221 | 17,868 |
| 2018-12 | 14,180 | 8,543 |
| 2019-01 | 382 | 16,694 |

## Bottlenecks page, top five waits

Select "3-way match, invoice before GR" in the slicer.

| waiting_between | Items on Path | Median Wait | P90 Wait | Share of Waiting % |
|---|---|---|---|---|
| Record Invoice Receipt > Clear Invoice | 79,615 | 42 | 94.3 | 37.2 |
| Record Goods Receipt > Record Invoice Receipt | 59,735 | 9.2 | 55 | 13.3 |
| Remove Payment Block > Clear Invoice | 30,126 | 30.9 | 98.8 | 12.2 |
| Create Purchase Order Item > Vendor creates invoice | 57,101 | 6.7 | 30.3 | 7.3 |
| Vendor creates invoice > Record Invoice Receipt | 50,041 | 3.5 | 35.6 | 5.8 |

## Bottlenecks page, stages of simple items

No slicer selected in the table visual.

| item_category | Simple Items | Median Order to Receipt | Median Receipt to Invoice | Median Invoice to Clear |
|---|---|---|---|---|
| 3-way match, invoice after GR | 4,340 | 11.8 | 22.3 | 28.1 |
| 3-way match, invoice before GR | 102,820 | 9.8 | 7.1 | 47 |

## Compliance page by rule

No slicer selected.

| rule_name | strength | Items Tested | Items Flagged | Flagged % | Flagged Order Value (million) |
|---|---|---|---|---|---|
| A1 Invoice after GR: invoice without a receipt | Strong | 11,128 | 0 | 0 | 0 |
| A2 Invoice after GR: cleared without a receipt | Strong | 9,676 | 1 | 0.01 | 0 |
| A3 Invoice after GR: more invoices than goods receipts | Weak | 11,128 | 285 | 2.56 | 10.3 |
| B1 Invoice before GR: cleared without a receipt | Strong | 173,698 | 741 | 0.43 | 2.2 |
| B2 Invoice before GR: no block removal logged | Weak | 15,062 | 399 | 2.65 | 2 |
| C1 2-way match: receipt not expected | Weak | 1,044 | 0 | 0 | 0 |
| D1 Consignment: invoice not expected | Strong | 14,498 | 0 | 0 | 0 |
| M1 Vendor invoice dated before the order | Weak | 209,887 | 3,621 | 1.73 | 49.4 |
| M2 Cleared without an active invoice | Strong | 183,677 | 2,344 | 1.28 | 9.3 |
| M3 Invoiced or cleared after deletion | Strong | 8,542 | 13 | 0.15 | 0.1 |
| M4 Price changed after the invoice | Weak | 211,379 | 2,374 | 1.12 | 87.8 |
| S1 Created order and recorded goods receipt | Same person | 184,356 | 5,149 | 2.79 | 84.9 |
| S2 Created order and recorded invoice | Same person | 188,576 | 0 | 0 | 0 |
| S3 Recorded goods receipt and invoice | Same person | 171,829 | 0 | 0 | 0 |
| S4 Recorded invoice and removed payment block | Same person | 39,378 | 1,427 | 3.62 | 23.8 |
| S5 Recorded and cleared invoice | Same person | 169,525 | 2,526 | 1.49 | 61.5 |

## Compliance page, cards

An item with several flags is counted once.

| Items with Strong Flag | Items with Same Person Flag |
|---|---|
| 2,537 | 8,556 |

## Vendors and Savings page, three slider settings

ESTIMATE. Set the four sliders to the values in each row. Cost of money is 6 in all rows.

| Discount percent | Acceptance percent | Payment window | Value Ready in Time (million) | Net Saving (million) |
|---|---|---|---|---|
| 1 | 10 | 10 | 246.5 | 0.05 |
| 2 | 25 | 15 | 318 | 1.01 |
| 3 | 40 | 20 | 366.4 | 3.45 |

## Vendors and Savings page, top five vendors

Sliders at 2, 25, 15 and 6. Sorted by Value Ready in Time.

| vendor_id | Items | Value Ready in Time (million) | Net Saving (million) | Late % |
|---|---|---|---|---|
| vendorID_0106 | 7,231 | 14.2 | 0.042 | 62 |
| vendorID_0166 | 1,105 | 13.7 | 0.037 | 86.8 |
| vendorID_0277 | 1,036 | 13.7 | 0.066 | 0 |
| vendorID_0104 | 9,817 | 13.5 | 0.037 | 89.8 |
| vendorID_0184 | 668 | 12.7 | 0.033 | 88 |
