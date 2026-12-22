# Data dictionary

Created by `src/make_data_dictionary.py`. Do not edit by hand.

Source: van Dongen, B. (2019), BPI Challenge 2019, 4TU.ResearchData,
DOI 10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1 (CC BY 4.0).

Missing counts empty cells, empty text and the word NONE.

## cases (251,734 rows, one per purchase order item)

| Column | Type | Meaning | Different values | Missing | Most common values |
|---|---|---|---:|---:|---|
| case_id | str | Purchase document number + item number. Identifies one case. | 251,734 | 0 | 2000000000_00001; 2000000001_00001; 2000000002_00001 |
| purchase_document | str | The purchase order (or other purchase document) number. | 76,349 | 0 | 4508073932; 4507016120; 4508044035 |
| item | str | Line number of the item inside the purchase document. | 490 | 0 | 00010; 00020; 00030 |
| item_type | str | Type of item, such as Standard, Service or Consignment. | 6 | 0 | Standard; Consignment; Service |
| item_category | str | Which matching rule applies to the item (four categories). | 4 | 0 | 3-way match, invoice before GR; 3-way match, invoice after GR; Consignment |
| gr_based_invoice_check | bool | True if the invoice must be checked against the goods receipt. | 2 | 0 | False; True |
| goods_receipt_required | bool | True if a goods receipt is expected. | 2 | 0 | True; False |
| document_type | str | Type of purchase document. | 3 | 0 | Standard PO; Framework order; EC Purchase order |
| document_category | str | Category of the purchase document. | 1 | 0 | Purchase order |
| company | str | Subsidiary that made the purchase (anonymised). | 4 | 0 | companyID_0000; companyID_0003; companyID_0001 |
| source_system | str | Computer system the item came from (anonymised). | 1 | 0 | sourceSystemID_0000 |
| vendor_id | str | Vendor the order was sent to (anonymised). | 1,975 | 0 | vendorID_0136; vendorID_0120; vendorID_0104 |
| vendor_name | str | Name of the vendor (anonymised). | 1,899 | 0 | vendor_0135; vendor_0119; vendor_0104 |
| spend_classification | str | Class of purchase. | 4 | 3,289 | PR; NPR; (empty) |
| spend_area | str | Broad area of spending. | 21 | 3,289 | Packaging; Sales; Trading & End Products |
| sub_spend_area | str | More detailed area of spending. | 136 | 3,289 | Products for Resale; Labels; Trading products (old structure) |

## events (1,595,923 rows, one per step)

| Column | Type | Meaning | Different values | Missing | Most common values |
|---|---|---|---:|---:|---|
| case_id | str | Purchase document number + item number. Identifies one case. | 251,734 | 0 | 4507027474_00010; 4507000440_00010; 4507004396_00020 |
| event_number | int64 | Position of the event inside its case in the raw file. Added by us. | 990 | 0 | 1; 2; 3 |
| activity | str | What happened in this step. | 42 | 0 | Record Goods Receipt; Create Purchase Order Item; Record Invoice Receipt |
| event_time | datetime64[us, UTC] | When it happened, in UTC. | 167,432 | 0 | 2019-01-04 22:59:00+00:00; 2018-11-29 15:15:00+00:00; 2018-07-26 16:07:00+00:00 |
| user_name | str | Who did it. NONE means no user was recorded. | 628 | 399,090 | NONE; user_002; user_029 |
| resource | str | Standard XES field for who did it. | 628 | 399,090 | NONE; user_002; user_029 |
| value_eur | float64 | Cumulative net worth (EUR), changed by the publisher to hide real amounts. | 25,221 | 0 | 0.0; 42.0; 23.0 |

## Item categories

| Item category | Cases | Events |
|---|---:|---:|
| 2-way match | 1,044 | 5,898 |
| 3-way match, invoice after GR | 15,182 | 319,233 |
| 3-way match, invoice before GR | 221,010 | 1,234,708 |
| Consignment | 14,498 | 36,084 |

## Activities

| Activity | Events |
|---|---:|
| Record Goods Receipt | 314,097 |
| Create Purchase Order Item | 251,734 |
| Record Invoice Receipt | 228,760 |
| Vendor creates invoice | 219,919 |
| Clear Invoice | 194,393 |
| Record Service Entry Sheet | 164,975 |
| Remove Payment Block | 57,136 |
| Create Purchase Requisition Item | 46,592 |
| Receive Order Confirmation | 32,065 |
| Change Quantity | 21,449 |
| Change Price | 12,423 |
| Delete Purchase Order Item | 8,875 |
| Change Approval for Purchase Order | 7,541 |
| Cancel Invoice Receipt | 7,096 |
| Vendor creates debit memo | 6,255 |
| Change Delivery Indicator | 3,289 |
| Cancel Goods Receipt | 3,096 |
| SRM: In Transfer to Execution Syst. | 1,765 |
| SRM: Created | 1,628 |
| SRM: Complete | 1,628 |
| SRM: Awaiting Approval | 1,628 |
| SRM: Document Completed | 1,628 |
| SRM: Ordered | 1,628 |
| Release Purchase Order | 1,610 |
| SRM: Change was Transmitted | 1,440 |
| Reactivate Purchase Order Item | 543 |
| Block Purchase Order Item | 514 |
| Cancel Subsequent Invoice | 491 |
| Release Purchase Requisition | 467 |
| Change Storage Location | 415 |
| Update Order Confirmation | 244 |
| SRM: Deleted | 188 |
| Record Subsequent Invoice | 167 |
| Set Payment Block | 124 |
| SRM: Transfer Failed (E.Sys.) | 45 |
| Change Currency | 35 |
| Change Final Invoice Indicator | 11 |
| SRM: Transaction Completed | 8 |
| Change payment term | 7 |
| SRM: Incomplete | 6 |
| SRM: Held | 6 |
| Change Rejection Indicator | 2 |

## Things to know

- Rows where `user_name` and `resource` differ: 0
- Earliest event: 1948-01-26 22:59:00+00:00
- Latest event: 2020-04-09 21:59:00+00:00
- Cases without any event: 0
- Repeated case IDs: 0
