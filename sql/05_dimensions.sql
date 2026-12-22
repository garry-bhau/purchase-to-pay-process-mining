-- Build the five dimension tables. Each one describes one thing:
-- vendors, users, activities, items and dates.

-- One row per vendor
CREATE OR REPLACE TABLE dim_vendor AS
SELECT DISTINCT vendor_id, vendor_name
FROM cases_clean;

-- One row per user, including NONE for "not recorded"
CREATE OR REPLACE TABLE dim_user AS
SELECT DISTINCT user_name, user_type
FROM events_clean;

-- One row per activity, with the part of the process it belongs to.
-- The groups and the rework list are our own choice (see docs/decisions.md).
CREATE OR REPLACE TABLE dim_activity AS
SELECT DISTINCT
    activity,
    CASE
        WHEN activity LIKE 'SRM:%'                    THEN 'Shopping system (SRM)'
        WHEN activity LIKE '%Purchase Requisition%'   THEN 'Requisition'
        WHEN activity LIKE '%Goods Receipt'           THEN 'Receipt'
        WHEN activity = 'Record Service Entry Sheet'  THEN 'Receipt'
        WHEN activity LIKE 'Vendor creates%'          THEN 'Vendor document'
        WHEN activity LIKE '%Payment Block'           THEN 'Payment block'
        WHEN activity = 'Clear Invoice'               THEN 'Payment'
        WHEN activity LIKE '%Invoice Receipt'         THEN 'Invoice'
        WHEN activity LIKE '%Subsequent Invoice'      THEN 'Invoice'
        ELSE 'Order'
    END AS activity_group,

    -- Rework means correcting or undoing something that was already done
    activity IN (
        'Change Price', 'Change Quantity', 'Change Currency', 'Change payment term',
        'Change Storage Location', 'Change Rejection Indicator',
        'Cancel Goods Receipt', 'Cancel Invoice Receipt', 'Cancel Subsequent Invoice',
        'Reactivate Purchase Order Item'
    ) AS is_rework
FROM events_clean;

-- One row per kind of item. Many cases share the same description, so we
-- store each different description once and give it a number (item_key).
CREATE OR REPLACE TABLE dim_item AS
SELECT
    ROW_NUMBER() OVER (ORDER BY item_category, item_type, company, document_type,
                                spend_classification, spend_area, sub_spend_area) AS item_key,
    *
FROM (
    SELECT DISTINCT
        item_category, item_type, company, document_type,
        spend_classification, spend_area, sub_spend_area
    FROM cases_clean
) AS different_items;

-- One row per calendar day, so charts also show days when nothing happened
CREATE OR REPLACE TABLE dim_date AS
SELECT
    CAST(day AS DATE)        AS date,
    YEAR(day)                AS year,
    MONTH(day)               AS month_number,
    strftime(day, '%Y-%m')   AS year_month,
    strftime(day, '%A')      AS weekday,
    ISODOW(day) >= 6         AS is_weekend
FROM generate_series(TIMESTAMP '2017-01-01', TIMESTAMP '2019-01-31', INTERVAL 1 DAY) AS calendar(day);
