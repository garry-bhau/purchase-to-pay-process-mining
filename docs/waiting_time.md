# Waiting time, rework and throughput

Created by `src/waiting_time_report.py`. Do not edit by hand.

## Days from order to first cleared invoice

Orders from January to June 2018, which had at least six months to finish. The days describe cleared items only, so always read them together with percent_cleared. The median is the middle case. 90 percent of cleared cases are faster than p90.

| item_category | items | cleared_items | percent_cleared | median_days | average_days | p90_days |
|---|---|---|---|---|---|---|
| 2-way match | 308 | 88 | 28.6 | 9.1 | 42.4 | 119.9 |
| 3-way match, invoice after GR | 8,345 | 6,551 | 78.5 | 78.9 | 80.4 | 120.2 |
| 3-way match, invoice before GR | 118,095 | 111,008 | 94 | 79.1 | 83.6 | 129.2 |

## Where the time goes in simple cases

Same months, only cases with one goods receipt, one invoice and one clearing. A negative number means the invoice was recorded before the goods arrived.

| item_category | cases | median_order_to_receipt | median_receipt_to_invoice | median_invoice_to_clear | p90_order_to_receipt | p90_receipt_to_invoice | p90_invoice_to_clear |
|---|---|---|---|---|---|---|---|
| 3-way match, invoice after GR | 4,340 | 11.8 | 22.3 | 28.1 | 33 | 68.7 | 70.9 |
| 3-way match, invoice before GR | 102,820 | 9.8 | 7.1 | 47 | 33 | 46.9 | 100 |

## How many cases are simple

Share of all cleared cases with one goods receipt, one invoice and one clearing.

| item_category | cleared_cases | simple_cases | percent |
|---|---|---|---|
| 2-way match | 303 | 0 | 0 |
| 3-way match, invoice after GR | 9,676 | 6,378 | 65.9 |
| 3-way match, invoice before GR | 173,698 | 161,647 | 93.1 |

## Rework by item category

Rework means a correction, such as a price change or a cancelled receipt. Shown for all cases.

| item_category | cases | cases_with_rework | percent |
|---|---|---|---|
| 2-way match | 1,044 | 19 | 1.8 |
| 3-way match, invoice after GR | 15,182 | 2,656 | 17.5 |
| 3-way match, invoice before GR | 221,010 | 29,679 | 13.4 |
| Consignment | 14,498 | 1,359 | 9.4 |

## Most common rework

One case can have several kinds of rework.

| activity | events | cases |
|---|---|---|
| Change Quantity | 21,449 | 17,590 |
| Change Price | 12,423 | 11,224 |
| Cancel Invoice Receipt | 7,096 | 6,471 |
| Cancel Goods Receipt | 3,096 | 2,470 |
| Reactivate Purchase Order Item | 543 | 529 |
| Cancel Subsequent Invoice | 491 | 476 |
| Change Storage Location | 415 | 364 |
| Change Currency | 35 | 35 |
| Change payment term | 7 | 7 |
| Change Rejection Indicator | 2 | 1 |

## Cases with rework take longer

Cleared cases ordered from January to June 2018. This shows a link, not proof that rework causes the delay.

| item_category | rework | cases | median_days |
|---|---|---|---|
| 2-way match | no rework | 79 | 8.2 |
| 2-way match | with rework | 9 | 20.1 |
| 3-way match, invoice after GR | no rework | 4,996 | 78 |
| 3-way match, invoice after GR | with rework | 1,555 | 85.6 |
| 3-way match, invoice before GR | no rework | 94,691 | 77.3 |
| 3-way match, invoice before GR | with rework | 16,317 | 93.1 |

## Throughput by month

Items ordered and items first cleared in each month. Early months are low because the log starts with orders from January 2018. January 2019 is not a full month.

| year_month | items_ordered | items_first_cleared |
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

## Do vendors have a usual payment time

Simple cases ordered from January to June 2018, from vendors with at least 20 such cases in the category. Days are counted from the vendor's invoice date to clearing. A vendor's usual time is its median. A regular pattern fits agreed payment terms, but it could also be habit or fixed payment days. The log cannot tell which.

| item_category | cases | vendors | percent_near_own_vendor | percent_near_category | cases_over_10_days_later | percent_over_10_days_later | percent_of_days_above_usual |
|---|---|---|---|---|---|---|---|
| 3-way match, invoice after GR | 3,893 | 32 | 65.9 | 37.9 | 822 | 21.1 | 9 |
| 3-way match, invoice before GR | 98,487 | 411 | 68.6 | 26.2 | 15,955 | 16.2 | 7.9 |

## Does the usual time hold for later orders

A stricter check. The usual time comes from orders of January to March 2018 and is tested on orders of April to June 2018. Same kind of cases, from vendors with at least 20 of them in the first period.

| item_category | later_cases | vendors | percent_near_own_vendor | percent_near_category |
|---|---|---|---|---|
| 3-way match, invoice after GR | 1,819 | 24 | 57.2 | 36.1 |
| 3-way match, invoice before GR | 47,469 | 273 | 65.5 | 26 |
