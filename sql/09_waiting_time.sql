-- Title: Days from order to first cleared invoice
-- Note: Orders from January to June 2018, which had at least six months to finish. The days describe cleared items only, so always read them together with percent_cleared. The median is the middle case. 90 percent of cleared cases are faster than p90.
SELECT
    item_category,
    COUNT(*)                                                   AS items,

    -- COUNT(column) skips empty values, so this counts only cleared items
    COUNT(days_order_to_first_clear)                           AS cleared_items,
    ROUND(100.0 * COUNT(days_order_to_first_clear) / COUNT(*), 1) AS percent_cleared,

    -- These also skip the items that were never cleared
    ROUND(MEDIAN(days_order_to_first_clear), 1)                AS median_days,
    ROUND(AVG(days_order_to_first_clear), 1)                   AS average_days,
    ROUND(quantile_cont(days_order_to_first_clear, 0.9), 1)    AS p90_days
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
WHERE item_category <> 'Consignment' AND created_date < DATE '2018-07-01'
GROUP BY item_category
ORDER BY item_category;

-- Title: Where the time goes in simple cases
-- Note: Same months, only cases with one goods receipt, one invoice and one clearing. A negative number means the invoice was recorded before the goods arrived.
SELECT
    item_category,
    COUNT(*)                                                AS cases,
    ROUND(MEDIAN(days_order_to_receipt), 1)                 AS median_order_to_receipt,
    ROUND(MEDIAN(days_receipt_to_invoice), 1)               AS median_receipt_to_invoice,
    ROUND(MEDIAN(days_invoice_to_clear), 1)                 AS median_invoice_to_clear,
    ROUND(quantile_cont(days_order_to_receipt, 0.9), 1)     AS p90_order_to_receipt,
    ROUND(quantile_cont(days_receipt_to_invoice, 0.9), 1)   AS p90_receipt_to_invoice,
    ROUND(quantile_cont(days_invoice_to_clear, 0.9), 1)     AS p90_invoice_to_clear
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
WHERE is_simple_case AND created_date < DATE '2018-07-01'
GROUP BY item_category
ORDER BY item_category;

-- Title: How many cases are simple
-- Note: Share of all cleared cases with one goods receipt, one invoice and one clearing.
SELECT
    item_category,
    COUNT(*)                                                          AS cleared_cases,
    SUM(CASE WHEN is_simple_case THEN 1 ELSE 0 END)                   AS simple_cases,
    ROUND(100.0 * AVG(CASE WHEN is_simple_case THEN 1 ELSE 0 END), 1) AS percent
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
WHERE case_status = 'Cleared'
GROUP BY item_category
ORDER BY item_category;

-- Title: Rework by item category
-- Note: Rework means a correction, such as a price change or a cancelled receipt. Shown for all cases.
SELECT
    item_category,
    COUNT(*)                                                      AS cases,
    SUM(CASE WHEN has_rework THEN 1 ELSE 0 END)                   AS cases_with_rework,
    ROUND(100.0 * AVG(CASE WHEN has_rework THEN 1 ELSE 0 END), 1) AS percent
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
GROUP BY item_category
ORDER BY item_category;

-- Title: Most common rework
-- Note: One case can have several kinds of rework.
SELECT
    fact_events.activity,
    COUNT(*)                AS events,
    COUNT(DISTINCT case_id) AS cases
FROM fact_events
JOIN dim_activity ON fact_events.activity = dim_activity.activity
WHERE is_rework
GROUP BY fact_events.activity
ORDER BY events DESC, 1;

-- Title: Cases with rework take longer
-- Note: Cleared cases ordered from January to June 2018. This shows a link, not proof that rework causes the delay.
SELECT
    item_category,
    CASE WHEN has_rework THEN 'with rework' ELSE 'no rework' END AS rework,
    COUNT(*)                                                     AS cases,
    ROUND(MEDIAN(days_order_to_first_clear), 1)                  AS median_days
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
WHERE case_status = 'Cleared' AND created_date < DATE '2018-07-01'
GROUP BY item_category, rework
ORDER BY item_category, rework;

-- Title: Throughput by month
-- Note: Items ordered and items first cleared in each month. Early months are low because the log starts with orders from January 2018. January 2019 is not a full month.
SELECT
    year_month,
    (SELECT COUNT(*) FROM fact_cases JOIN dim_date AS d ON created_date = d.date
     WHERE d.year_month = months.year_month) AS items_ordered,
    (SELECT COUNT(*) FROM fact_cases JOIN dim_date AS d ON first_clear_date = d.date
     WHERE d.year_month = months.year_month) AS items_first_cleared
FROM (SELECT DISTINCT year_month FROM dim_date WHERE year >= 2018) AS months
ORDER BY year_month
