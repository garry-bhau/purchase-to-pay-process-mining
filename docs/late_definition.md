# What could late mean

Created by `src/late_definition_report.py`. Do not edit by hand.

## How many invoices would be late under each limit

Days from the vendor's invoice date to the first clearing. An item that is still open counts as late if it already passed the limit. Otherwise the answer is unknown.

| limit_days | items | late | on_time | unknown | percent_late_of_known |
|---|---|---|---|---|---|
| 30 | 207,920 | 183,627 | 19,750 | 4,543 | 90.3 |
| 45 | 207,920 | 154,642 | 42,989 | 10,289 | 78.2 |
| 60 | 207,920 | 108,975 | 82,430 | 16,515 | 56.9 |
| 75 | 207,920 | 72,711 | 114,317 | 20,892 | 38.9 |
| 90 | 207,920 | 42,999 | 141,440 | 23,481 | 23.3 |

## The 60-day limit by month of order

Shows how the unknown answers pile up in the last months. Those months cannot be used fairly.

| order_month | items | unknown | percent_unknown | percent_late_of_known |
|---|---|---|---|---|
| 2018-01 | 18,162 | 0 | 0 | 57 |
| 2018-02 | 18,105 | 0 | 0 | 54.7 |
| 2018-03 | 21,161 | 3 | 0 | 55.6 |
| 2018-04 | 19,454 | 7 | 0 | 57.7 |
| 2018-05 | 19,925 | 1 | 0 | 57 |
| 2018-06 | 19,605 | 7 | 0 | 61.9 |
| 2018-07 | 18,273 | 54 | 0.3 | 60.1 |
| 2018-08 | 17,311 | 194 | 1.1 | 56.2 |
| 2018-09 | 14,446 | 240 | 1.7 | 61.6 |
| 2018-10 | 18,407 | 1,169 | 6.4 | 61.2 |
| 2018-11 | 15,978 | 8,466 | 53 | 31.5 |
| 2018-12 | 6,997 | 6,328 | 90.4 | 1.5 |
| 2019-01 | 96 | 46 | 47.9 | 4 |

## Most common number of days to clearing

Cleared items only. Peaks at certain numbers can be a sign of agreed payment terms or fixed payment days.

| days_to_clear | items | percent |
|---|---|---|
| 0 to 9 | 874 | 0.5 |
| 10 to 19 | 1,762 | 1 |
| 20 to 29 | 16,345 | 9 |
| 30 to 39 | 12,723 | 7 |
| 40 to 49 | 19,480 | 10.7 |
| 50 to 59 | 31,599 | 17.4 |
| 60 to 69 | 20,821 | 11.5 |
| 70 to 79 | 21,644 | 11.9 |
| 80 to 89 | 15,945 | 8.8 |
| 90 to 99 | 15,703 | 8.6 |
| 100 to 109 | 11,112 | 6.1 |
| 110 to 119 | 8,663 | 4.8 |
| 120 to 129 | 3,869 | 2.1 |
| 130 to 139 | 512 | 0.3 |
| 140 to 149 | 757 | 0.4 |

## Do vendors have their own usual payment time

Vendors with at least 20 cleared items, grouped by their median days to clearing. Big differences suggest different agreed terms per vendor.

| usual_time | vendors | cleared_items |
|---|---|---|
| 1. up to 30 days | 72 | 15,816 |
| 2. 31 to 45 days | 85 | 20,655 |
| 3. 46 to 60 days | 154 | 45,408 |
| 4. 61 to 75 days | 139 | 45,562 |
| 5. over 75 days | 125 | 50,342 |
