# Data quality report

Created by `src/data_quality_report.py`. Do not edit by hand.

## Rows removed by the date filter

We removed events, not cases. Every case is still present.

| events_before | events_after | events_removed | cases_removed |
|---|---|---|---|
| 1,595,923 | 1,595,819 | 104 | 0 |

## Which events had impossible dates

All of them are vendor document dates. No step recorded by the company's own system is affected.

| activity | too_early | too_late | cases_affected |
|---|---|---|---|
| Vendor creates debit memo | 18 | 1 | 19 |
| Vendor creates invoice | 77 | 8 | 80 |

## Vendor dates have no real time of day

They are always 23:59 Dutch time, so use them for days, never for hours.

| dutch_time | vendor_events |
|---|---|
| 23:59 | 226,174 |

## Vendor invoices dated before the order was created

Kept. This can be a real order made after the invoice, or a wrong date. The log cannot tell us which.

| vendor_invoices | dated_before_order | percent |
|---|---|---|
| 219,834 | 3,738 | 1.7 |

## Who did the events

Counted after cleaning.

| user_type | events | percent | users |
|---|---|---|---|
| human | 1,040,646 | 65.2 | 607 |
| not recorded | 398,986 | 25 | 0 |
| batch | 156,187 | 9.8 | 20 |

## Where the user is missing

Only four activities ever have a missing user.

| activity | events | no_user | percent |
|---|---|---|---|
| Vendor creates invoice | 219,834 | 219,834 | 100 |
| Record Service Entry Sheet | 164,975 | 164,975 | 100 |
| Clear Invoice | 194,393 | 7,941 | 4.1 |
| Vendor creates debit memo | 6,236 | 6,236 | 100 |

## Clear Invoice events by month, with and without a user

Shows whether the missing users are spread out or belong to one period.

| month | clear_events | no_user |
|---|---|---|
| 2018-01 | 258 | 0 |
| 2018-02 | 2,864 | 0 |
| 2018-03 | 9,991 | 0 |
| 2018-04 | 15,244 | 0 |
| 2018-05 | 19,196 | 0 |
| 2018-06 | 19,914 | 0 |
| 2018-07 | 20,253 | 0 |
| 2018-08 | 21,878 | 0 |
| 2018-09 | 19,231 | 0 |
| 2018-10 | 19,408 | 0 |
| 2018-11 | 19,273 | 0 |
| 2018-12 | 9,245 | 0 |
| 2019-01 | 17,638 | 7,941 |

## When were invoices cleared without a user

Shown in Dutch time. Compare with the month table above.

| dutch_time | clear_events |
|---|---|
| 2019-01-04 23:59 | 7,561 |
| 2019-01-06 23:59 | 185 |
| 2019-01-05 23:59 | 61 |
| 2019-01-01 23:59 | 53 |
| 2019-01-02 23:59 | 41 |

## Main activities done by batch users

The ten activities with the most batch events.

| activity | events | batch_events | percent |
|---|---|---|---|
| Record Goods Receipt | 314,097 | 85,034 | 27.1 |
| Create Purchase Order Item | 251,734 | 19,223 | 7.6 |
| Remove Payment Block | 57,136 | 15,442 | 27 |
| Create Purchase Requisition Item | 46,592 | 10,237 | 22 |
| Record Invoice Receipt | 228,760 | 9,472 | 4.1 |
| Receive Order Confirmation | 32,065 | 4,696 | 14.6 |
| SRM: In Transfer to Execution Syst. | 1,765 | 1,647 | 93.3 |
| SRM: Ordered | 1,628 | 1,628 | 100 |
| SRM: Change was Transmitted | 1,440 | 1,440 | 100 |
| SRM: Created | 1,628 | 1,440 | 88.5 |

## Status of every case at the end of the log

Cleared means at least one invoice was cleared. A case with many invoices may still have some open.

| case_status | cases | percent |
|---|---|---|
| Cleared | 183,677 | 73 |
| Invoiced, not cleared | 28,083 | 11.2 |
| No invoice expected | 14,084 | 5.6 |
| Received, not invoiced | 10,575 | 4.2 |
| Deleted | 8,498 | 3.4 |
| Ordered only | 6,817 | 2.7 |

## Status by item category

Consignment items are invoiced in a separate process, so they never show a cleared invoice.

| item_category | case_status | cases |
|---|---|---|
| 2-way match | Invoiced, not cleared | 383 |
| 2-way match | Ordered only | 351 |
| 2-way match | Cleared | 303 |
| 2-way match | Deleted | 7 |
| 3-way match, invoice after GR | Cleared | 9,676 |
| 3-way match, invoice after GR | Received, not invoiced | 3,401 |
| 3-way match, invoice after GR | Invoiced, not cleared | 1,454 |
| 3-way match, invoice after GR | Ordered only | 331 |
| 3-way match, invoice after GR | Deleted | 320 |
| 3-way match, invoice before GR | Cleared | 173,698 |
| 3-way match, invoice before GR | Invoiced, not cleared | 26,246 |
| 3-way match, invoice before GR | Deleted | 7,757 |
| 3-way match, invoice before GR | Received, not invoiced | 7,174 |
| 3-way match, invoice before GR | Ordered only | 6,135 |
| Consignment | No invoice expected | 14,084 |
| Consignment | Deleted | 414 |

## Share of cases cleared, by month of order

Consignment is left out. Newer orders had less time to finish before the log ended, so a low share does not prove slower work.

| order_month | cases | percent_cleared |
|---|---|---|
| 2018-01 | 19,926 | 92.1 |
| 2018-02 | 19,645 | 93.2 |
| 2018-03 | 23,353 | 91.8 |
| 2018-04 | 21,104 | 93 |
| 2018-05 | 21,518 | 93.4 |
| 2018-06 | 21,202 | 93.5 |
| 2018-07 | 19,918 | 91.3 |
| 2018-08 | 19,099 | 88.7 |
| 2018-09 | 16,925 | 76 |
| 2018-10 | 20,939 | 54.6 |
| 2018-11 | 20,012 | 29.3 |
| 2018-12 | 13,216 | 5.1 |
| 2019-01 | 379 | 13.2 |

## Does the value change inside a case

In most cases the same value is repeated on every event.

| item_category | cases | cases_where_value_changes |
|---|---|---|
| 2-way match | 1,044 | 0 |
| 3-way match, invoice after GR | 15,182 | 3,977 |
| 3-way match, invoice before GR | 221,010 | 655 |
| Consignment | 14,498 | 0 |

## Three ways to total the value, in million EUR

Adding every event counts the same order again and again. We use the value at order creation.

| adding_every_event | value_at_creation | highest_value_per_case |
|---|---|---|
| 28,532.2 | 996.8 | 1,560.2 |

## Orders with zero value

Kept. They matter for counts, but add nothing to savings.

| cases | zero_value_cases |
|---|---|
| 251,734 | 16,385 |

## Events that look like exact copies

Same case, activity, time, user and value. Kept, because one order can have many real receipts in the same minute.

| activity | extra_copies |
|---|---|
| Record Service Entry Sheet | 120,846 |
| Record Goods Receipt | 10,981 |
| Clear Invoice | 584 |
| Change Quantity | 179 |
| Record Invoice Receipt | 51 |

## Vendor names shared by several vendor IDs

vendor_id is the safe key. Each ID has only one name.

| names_with_several_ids | most_ids_for_one_name |
|---|---|
| 50 | 11 |
