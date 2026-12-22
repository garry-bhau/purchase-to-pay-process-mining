-- One row per case, with its key dates, durations and counts.

CREATE OR REPLACE TABLE fact_cases AS

-- Step 1: find the key dates and counts of each case.
-- FILTER means "only use the rows where this is true".
WITH milestones AS (
    SELECT
        case_id,
        COUNT(*) AS event_count,

        -- Who created the order
        MIN(user_name) FILTER (WHERE activity = 'Create Purchase Order Item') AS created_by,

        -- First time each important step happened. A service entry sheet is
        -- the "receipt" of a service, so it counts as a receipt here.
        MIN(event_time) FILTER (WHERE activity IN ('Record Goods Receipt', 'Record Service Entry Sheet')) AS first_receipt_time,
        MIN(event_time) FILTER (WHERE activity = 'Record Invoice Receipt') AS first_invoice_time,
        MIN(event_time) FILTER (WHERE activity = 'Clear Invoice')          AS first_clear_time,
        MAX(event_time) FILTER (WHERE activity = 'Clear Invoice')          AS last_clear_time,

        -- How often each step happened
        COUNT(*) FILTER (WHERE activity = 'Record Goods Receipt')       AS goods_receipt_count,
        COUNT(*) FILTER (WHERE activity = 'Record Service Entry Sheet') AS service_entry_count,
        COUNT(*) FILTER (WHERE activity = 'Record Invoice Receipt')     AS invoice_count,
        COUNT(*) FILTER (WHERE activity = 'Clear Invoice')              AS clear_count,

        -- How many corrections were made
        COUNT(*) FILTER (WHERE activity IN (SELECT activity FROM dim_activity WHERE is_rework)) AS rework_count
    FROM events_clean
    GROUP BY case_id
)

-- Step 2: join everything and calculate the durations in days
SELECT
    cases_clean.case_id,
    cases_clean.purchase_document,
    cases_clean.vendor_id,
    dim_item.item_key,
    milestones.created_by,
    CAST(timezone('Europe/Amsterdam', cases_clean.created_time) AS DATE) AS created_date,
    CAST(timezone('Europe/Amsterdam', first_clear_time) AS DATE)         AS first_clear_date,
    cases_clean.order_value_eur,
    cases_clean.case_status,

    cases_clean.created_time,
    first_receipt_time,
    first_invoice_time,
    first_clear_time,
    last_clear_time,

    -- Durations. Empty if one of the two steps never happened.
    -- Negative receipt_to_invoice means the invoice came before the goods.
    date_diff('second', cases_clean.created_time, first_receipt_time) / 86400.0 AS days_order_to_receipt,
    date_diff('second', first_receipt_time, first_invoice_time) / 86400.0       AS days_receipt_to_invoice,
    date_diff('second', first_invoice_time, first_clear_time) / 86400.0         AS days_invoice_to_clear,
    date_diff('second', cases_clean.created_time, first_clear_time) / 86400.0   AS days_order_to_first_clear,
    date_diff('second', cases_clean.created_time, last_clear_time) / 86400.0    AS days_order_to_last_clear,

    event_count,
    goods_receipt_count,
    service_entry_count,
    invoice_count,
    clear_count,
    rework_count,
    rework_count > 0 AS has_rework,

    -- A simple case has one goods receipt, one invoice and one clearing.
    -- Only here can we be sure that the three steps belong together.
    goods_receipt_count = 1 AND service_entry_count = 0
        AND invoice_count = 1 AND clear_count = 1 AS is_simple_case

FROM cases_clean
JOIN milestones ON cases_clean.case_id = milestones.case_id

-- Find the number of this item description. All seven details must be equal.
JOIN dim_item
    ON  cases_clean.item_category = dim_item.item_category
    AND cases_clean.item_type = dim_item.item_type
    AND cases_clean.company = dim_item.company
    AND cases_clean.document_type = dim_item.document_type
    AND cases_clean.spend_classification = dim_item.spend_classification
    AND cases_clean.spend_area = dim_item.spend_area
    AND cases_clean.sub_spend_area = dim_item.sub_spend_area;
