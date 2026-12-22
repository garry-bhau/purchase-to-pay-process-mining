-- One row per invoiced item, with the answer (is_late) and the facts that
-- were known on the day the order was created.
CREATE OR REPLACE TABLE model_data AS

-- Step 1: items with a real invoice, and the number of days to clearing.
-- Left out: consignment, deleted items, and cleared without an invoice (M2).
WITH items AS (
    SELECT
        fact_cases.*,
        case_checks.first_vendor_date,
        first_clear_date IS NOT NULL AS is_cleared,
        -- For open items, count the days until the log ends
        date_diff('day', first_vendor_date, COALESCE(first_clear_date, DATE '2019-01-18')) AS days
    FROM fact_cases
    JOIN case_checks ON fact_cases.case_id = case_checks.case_id
    WHERE item_category <> 'Consignment' AND case_status <> 'Deleted'
      AND first_vendor_date IS NOT NULL AND fact_cases.invoice_count > 0
      AND fact_cases.case_id NOT IN (SELECT case_id FROM fact_rule_results WHERE rule_id = 'M2' AND flagged)
),

-- Step 2: for each vendor and day, how many items were cleared that day
vendor_days AS (
    SELECT
        vendor_id,
        first_clear_date                           AS clear_date,
        COUNT(*)                                   AS cleared,
        SUM(CASE WHEN days > 60 THEN 1 ELSE 0 END) AS late,
        SUM(days)                                  AS total_days
    FROM items
    WHERE is_cleared
    GROUP BY vendor_id, first_clear_date
),

-- Step 3: add these up over time, so each row holds the vendor's record so far
vendor_history AS (
    SELECT
        vendor_id,
        clear_date,
        SUM(cleared)    OVER so_far AS cleared_so_far,
        SUM(late)       OVER so_far AS late_so_far,
        SUM(total_days) OVER so_far AS days_so_far
    FROM vendor_days
    WINDOW so_far AS (PARTITION BY vendor_id ORDER BY clear_date)
)

-- Step 4: put everything together
SELECT
    items.case_id,
    items.created_date,

    -- The answer. Empty means unknown: still open, but not yet past 60 days.
    CASE WHEN days > 60 THEN 1 WHEN is_cleared THEN 0 END AS is_late,

    -- The first day on which we could know the answer
    LEAST(first_clear_date, first_vendor_date + 61) AS answer_known_date,

    -- Facts about the order itself
    items.vendor_id, items.created_by, user_type AS creator_type,
    item_category, item_type, company, document_type,
    spend_classification, spend_area, sub_spend_area,
    order_value_eur,
    ISODOW(items.created_date) AS weekday,
    DAY(items.created_date)    AS day_of_month,

    -- The vendor's record before the order day. Empty if there is none.
    COALESCE(cleared_so_far, 0)     AS vendor_cleared_before,
    late_so_far / cleared_so_far    AS vendor_late_share_before,
    days_so_far / cleared_so_far    AS vendor_average_days_before

FROM items
JOIN dim_item ON items.item_key = dim_item.item_key
JOIN dim_user ON items.created_by = dim_user.user_name

-- ASOF JOIN finds the latest vendor row that is still before the order day
ASOF LEFT JOIN vendor_history
    ON items.vendor_id = vendor_history.vendor_id
   AND items.created_date > vendor_history.clear_date;
