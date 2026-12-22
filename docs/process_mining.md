# Process variants and bottlenecks

Created by `src/process_mining_report.py`. Do not edit by hand.

## How many different paths exist

Orders from January to June 2018. A variant is one exact order of steps. Steps in the same minute have no certain order, so the number of variants is somewhat too high.

| item_category | cases | variants | variants_per_100_cases |
|---|---|---|---|
| 2-way match | 308 | 69 | 22.4 |
| 3-way match, invoice after GR | 8,345 | 2,501 | 30 |
| 3-way match, invoice before GR | 118,095 | 4,794 | 4.1 |
| Consignment | 7,885 | 162 | 2.1 |

## Top five variants in each category

Orders from January to June 2018. Percent is the share of cases in the same category.

| item_category | rank | cases | percent | variant |
|---|---|---|---|---|
| 2-way match | 1 | 162 | 52.6 | Vendor creates invoice > Create Purchase Order Item > Change Approval for Purchase Order > Record Invoice Receipt |
| 2-way match | 2 | 12 | 3.9 | Vendor creates invoice > Create Purchase Order Item > Change Approval for Purchase Order > Record Invoice Receipt > Change Approval for Purchase Order > Change Approval for Purchase Order |
| 2-way match | 3 | 11 | 3.6 | Create Purchase Order Item > Change Approval for Purchase Order > Vendor creates invoice > Record Invoice Receipt |
| 2-way match | 4 | 11 | 3.6 | Create Purchase Order Item > Change Approval for Purchase Order > Vendor creates invoice > Record Invoice Receipt > Clear Invoice |
| 2-way match | 5 | 9 | 2.9 | Vendor creates invoice > Create Purchase Order Item > Change Approval for Purchase Order > Record Invoice Receipt > Clear Invoice |
| 3-way match, invoice after GR | 1 | 1,807 | 21.7 | Create Purchase Order Item > Vendor creates invoice > Record Goods Receipt > Record Invoice Receipt > Clear Invoice |
| 3-way match, invoice after GR | 2 | 969 | 11.6 | Create Purchase Order Item > Record Goods Receipt > Vendor creates invoice > Record Invoice Receipt > Clear Invoice |
| 3-way match, invoice after GR | 3 | 357 | 4.3 | Create Purchase Order Item > Vendor creates invoice > Record Goods Receipt > Record Invoice Receipt > Remove Payment Block > Clear Invoice |
| 3-way match, invoice after GR | 4 | 325 | 3.9 | Create Purchase Order Item > Record Goods Receipt > Record Invoice Receipt |
| 3-way match, invoice after GR | 5 | 203 | 2.4 | Create Purchase Order Item > Record Goods Receipt > Vendor creates invoice > Record Invoice Receipt > Remove Payment Block > Clear Invoice |
| 3-way match, invoice before GR | 1 | 34,693 | 29.4 | Create Purchase Order Item > Vendor creates invoice > Record Goods Receipt > Record Invoice Receipt > Clear Invoice |
| 3-way match, invoice before GR | 2 | 19,976 | 16.9 | Create Purchase Order Item > Record Goods Receipt > Vendor creates invoice > Record Invoice Receipt > Clear Invoice |
| 3-way match, invoice before GR | 3 | 7,904 | 6.7 | Create Purchase Order Item > Vendor creates invoice > Record Goods Receipt > Record Invoice Receipt > Remove Payment Block > Clear Invoice |
| 3-way match, invoice before GR | 4 | 7,586 | 6.4 | Create Purchase Order Item > Receive Order Confirmation > Record Goods Receipt > Vendor creates invoice > Record Invoice Receipt > Clear Invoice |
| 3-way match, invoice before GR | 5 | 7,374 | 6.2 | Create Purchase Order Item > Vendor creates invoice > Record Invoice Receipt > Record Goods Receipt > Remove Payment Block > Clear Invoice |
| Consignment | 1 | 5,953 | 75.5 | Create Purchase Order Item > Record Goods Receipt |
| Consignment | 2 | 343 | 4.4 | Create Purchase Order Item > Record Goods Receipt > Record Goods Receipt |
| Consignment | 3 | 317 | 4 | Create Purchase Order Item > Receive Order Confirmation > Record Goods Receipt |
| Consignment | 4 | 315 | 4 | Create Purchase Order Item > Change Quantity > Record Goods Receipt |
| Consignment | 5 | 171 | 2.2 | Create Purchase Order Item > Delete Purchase Order Item |

## Biggest bottlenecks in each category

Orders from January to June 2018. Ranked by total waiting days, so a wait must be long and also common to rank high. Share is the part of all waiting days in that category.

| item_category | rank | waiting_between | cases | median_days | p90_days | share_percent |
|---|---|---|---|---|---|---|
| 2-way match | 1 | Change Approval for Purchase Order > Change Approval for Purchase Order | 93 | 0.3 | 60 | 32 |
| 2-way match | 2 | Change Approval for Purchase Order > Vendor creates invoice | 61 | 52.6 | 195.4 | 20 |
| 2-way match | 3 | Vendor creates invoice > Create Purchase Order Item | 222 | 17.5 | 33.6 | 18.1 |
| 2-way match | 4 | Clear Invoice > Change Approval for Purchase Order | 46 | 47.3 | 90.7 | 8.9 |
| 2-way match | 5 | Record Invoice Receipt > Change Approval for Purchase Order | 31 | 23.1 | 98.9 | 5.2 |
| 3-way match, invoice after GR | 1 | Record Invoice Receipt > Clear Invoice | 5,363 | 19.9 | 62.3 | 22.5 |
| 3-way match, invoice after GR | 2 | Record Goods Receipt > Record Invoice Receipt | 3,562 | 16.9 | 108.3 | 19.2 |
| 3-way match, invoice after GR | 3 | Vendor creates invoice > Record Invoice Receipt | 2,948 | 13.7 | 69.5 | 12.6 |
| 3-way match, invoice after GR | 4 | Create Purchase Order Item > Vendor creates invoice | 2,895 | 9.4 | 31.5 | 5.5 |
| 3-way match, invoice after GR | 5 | Remove Payment Block > Clear Invoice | 1,267 | 9.9 | 56.8 | 3.4 |
| 3-way match, invoice before GR | 1 | Record Invoice Receipt > Clear Invoice | 79,615 | 42 | 94.3 | 37.2 |
| 3-way match, invoice before GR | 2 | Record Goods Receipt > Record Invoice Receipt | 59,735 | 9.2 | 55 | 13.3 |
| 3-way match, invoice before GR | 3 | Remove Payment Block > Clear Invoice | 30,126 | 30.9 | 98.8 | 12.2 |
| 3-way match, invoice before GR | 4 | Create Purchase Order Item > Vendor creates invoice | 57,101 | 6.7 | 30.3 | 7.3 |
| 3-way match, invoice before GR | 5 | Vendor creates invoice > Record Invoice Receipt | 50,041 | 3.5 | 35.6 | 5.8 |
| Consignment | 1 | Create Purchase Order Item > Record Goods Receipt | 6,842 | 19.6 | 45.9 | 80.1 |
| Consignment | 2 | Receive Order Confirmation > Record Goods Receipt | 334 | 14.7 | 48.9 | 3.8 |
| Consignment | 3 | Change Quantity > Record Goods Receipt | 495 | 3.9 | 34.3 | 2.8 |
| Consignment | 4 | Create Purchase Order Item > Change Quantity | 470 | 8 | 29.2 | 2.8 |
| Consignment | 5 | Record Goods Receipt > Record Goods Receipt | 605 | 2 | 10.9 | 2.3 |

## Days from invoice to clearing, with and without a payment block

Simple cases ordered from January to June 2018. A block is counted when someone removed it. This shows a link, not proof that the block causes the wait.

| item_category | payment_block | cases | median_days | p90_days |
|---|---|---|---|---|
| 3-way match, invoice after GR | block removed | 830 | 30.1 | 75.7 |
| 3-way match, invoice after GR | no block removed | 3,510 | 27.2 | 69.9 |
| 3-way match, invoice before GR | block removed | 27,170 | 55.2 | 108.1 |
| 3-way match, invoice before GR | no block removed | 75,650 | 43 | 96.8 |

## Orders created after the vendor's invoice date

Orders from January to June 2018 with a vendor invoice. Compares calendar days, because vendor dates have no time. A flag for review, since a wrong date is also possible.

| item_category | cases_with_vendor_invoice | order_created_later | percent |
|---|---|---|---|
| 2-way match | 299 | 264 | 88.3 |
| 3-way match, invoice after GR | 6,603 | 206 | 3.1 |
| 3-way match, invoice before GR | 110,806 | 1,560 | 1.4 |
