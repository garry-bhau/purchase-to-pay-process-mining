# Estimated value of early-payment discounts

Created by `src/run_savings.py`. Do not edit by hand.

## From all orders to the value we can use

Every row is a smaller part of the row above. Values are order values at creation.

| step | items | value_million_eur |
|---|---|---|
| All items | 251,734 | 996.8 |
| First cleared in 2018 | 166,983 | 671.6 |
| Used in the estimate | 164,696 | 662.9 |

## Estimated savings by scenario, today's process

ESTIMATE. The discount rate, acceptance rate, window and 6% cost of money are assumptions, not data. Only items that were ready to pay within the window count.

| scenario | discount_percent | acceptance_percent | window_days | value_ready_in_time_million | discount_million | cost_of_paying_early_million | net_saving_million |
|---|---|---|---|---|---|---|---|
| 1 Low | 1 | 10 | 10 | 246.5 | 0.25 | 0.2 | 0.05 |
| 2 Base | 2 | 25 | 15 | 318 | 1.59 | 0.58 | 1.01 |
| 3 High | 3 | 40 | 20 | 366.4 | 4.4 | 0.95 | 3.45 |

## Estimated savings if every item were ready in time

ESTIMATE. Same assumptions, but without the "ready in time" limit. The gap to the table above is what a faster process could add.

| scenario | value_million | percent_of_value_ready_today | net_saving_million |
|---|---|---|---|
| 1 Low | 662.9 | 37.2 | 0 |
| 2 Base | 662.9 | 48 | 1.78 |
| 3 High | 662.9 | 55.3 | 5.72 |

## Net saving in million EUR for each discount and acceptance rate

ESTIMATE. Today's process, 15-day window, 6% cost of money. Shows how much the answer depends on the assumptions.

| discount_percent | acceptance_10_percent | acceptance_25_percent | acceptance_40_percent |
|---|---|---|---|
| 0.5 | -0.07 | -0.18 | -0.29 |
| 1 | 0.09 | 0.22 | 0.35 |
| 2 | 0.4 | 1.01 | 1.62 |
| 3 | 0.72 | 1.81 | 2.89 |

## Effect of the payment window

ESTIMATE. Base case of 2% discount, 25% acceptance and 6% cost of money. Only the window changes.

| window_days | value_ready_in_time_million | net_saving_million |
|---|---|---|
| 5 | 132.7 | 0.37 |
| 10 | 246.5 | 0.74 |
| 15 | 318 | 1.01 |
| 20 | 366.4 | 1.24 |
| 30 | 453 | 1.68 |

## What the data says about timing

From the data. Days are counted from the vendor's invoice date.

| item_category | items | median_days_to_ready | median_days_to_clear | percent_ready_in_15_days | percent_cleared_in_15_days |
|---|---|---|---|---|---|
| 2-way match | 225 | 11 | 19 | 65.8 | 43.6 |
| 3-way match, invoice after GR | 8,731 | 26 | 64 | 35.6 | 0.8 |
| 3-way match, invoice before GR | 155,740 | 12 | 63 | 56.4 | 0.9 |

## How sure are we about the value

Simple items have one goods receipt, one invoice and one clearing. For the others we assume that the whole value follows the first invoice, which is less certain.

| kind | items | value_million | base_net_saving_million |
|---|---|---|---|
| Simple items | 152,493 | 463.6 | 0.74 |
| Several receipts, invoices or clearings | 12,203 | 199.3 | 0.27 |

## Ten vendors to talk to first

From the data. Vendors with the most value ready within 15 days. Whether they would give a discount is not known.

| vendor_id | items | value_million | percent_of_value |
|---|---|---|---|
| vendorID_0106 | 4,022 | 14.2 | 4.5 |
| vendorID_0166 | 657 | 13.7 | 4.3 |
| vendorID_0277 | 921 | 13.7 | 4.3 |
| vendorID_0104 | 4,120 | 13.5 | 4.3 |
| vendorID_0184 | 355 | 12.7 | 4 |
| vendorID_0396 | 3 | 8.9 | 2.8 |
| vendorID_0159 | 184 | 7.2 | 2.3 |
| vendorID_0147 | 446 | 6.6 | 2.1 |
| vendorID_0479 | 56 | 6 | 1.9 |
| vendorID_0040 | 16 | 4.6 | 1.5 |

## How many days earlier can we pay before a discount loses money

Simple arithmetic, with no guess about how many vendors accept. Days = discount / yearly cost of money x 365. The cost of money is still an assumption.

| discount_percent | days_if_money_costs_4_percent | days_if_money_costs_6_percent | days_if_money_costs_8_percent |
|---|---|---|---|
| 0.5 | 46 | 30 | 23 |
| 1 | 91 | 61 | 46 |
| 2 | 183 | 122 | 91 |
| 3 | 274 | 183 | 137 |

## How many days earlier would we pay

From the data, except the assumed 15-day window. Average for value ready within 15 days, where large orders count more. Compare it with the table above.

| average_days_earlier |
|---|
| 44.2 |

## What the five largest vendors are worth

ESTIMATE. 2% discount, 15-day window and 6% cost of money. The first saving assumes that vendors accept for 25% of the value, the second that all five accept for everything.

| vendors | value_million | net_saving_25_percent_accept_million | net_saving_all_accept_million |
|---|---|---|---|
| 5 | 67.9 | 0.21 | 0.86 |
