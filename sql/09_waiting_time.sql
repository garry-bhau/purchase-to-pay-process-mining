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
;

-- Title: Do vendors have a usual payment time
-- Note: Simple cases ordered from January to June 2018, from vendors with at least 20 such cases in the category. Days are counted from the vendor's invoice date to clearing. A vendor's usual time is its median. A regular pattern fits agreed payment terms, but it could also be habit or fixed payment days. The log cannot tell which.
WITH cases AS (
    SELECT
        item_category,
        vendor_id,
        date_diff('day', first_vendor_date, first_clear_date) AS days
    FROM fact_cases
    JOIN dim_item ON fact_cases.item_key = dim_item.item_key
    JOIN (
        -- The first invoice date that the vendor wrote on an invoice
        SELECT case_id, MIN(event_date) AS first_vendor_date
        FROM fact_events
        WHERE activity = 'Vendor creates invoice'
        GROUP BY case_id
    ) AS vendor_dates ON fact_cases.case_id = vendor_dates.case_id
    WHERE is_simple_case AND created_date < DATE '2018-07-01'
),
with_usual AS (
    -- Window functions put the vendor's median and its number of cases on every row
    SELECT
        *,
        MEDIAN(days) OVER (PARTITION BY item_category, vendor_id) AS vendor_usual,
        COUNT(*)     OVER (PARTITION BY item_category, vendor_id) AS vendor_cases
    FROM cases
),
big_vendors AS (
    -- Also add one usual time for the whole category, to compare with
    SELECT *, MEDIAN(days) OVER (PARTITION BY item_category) AS category_usual
    FROM with_usual
    WHERE vendor_cases >= 20
)
SELECT
    item_category,
    COUNT(*)                  AS cases,
    COUNT(DISTINCT vendor_id) AS vendors,

    -- Share of cases within 10 days of the usual time
    ROUND(100.0 * AVG(CASE WHEN ABS(days - vendor_usual)   <= 10 THEN 1 ELSE 0 END), 1) AS percent_near_own_vendor,
    ROUND(100.0 * AVG(CASE WHEN ABS(days - category_usual) <= 10 THEN 1 ELSE 0 END), 1) AS percent_near_category,

    -- Cases that took clearly longer than usual for that vendor
    SUM(CASE WHEN days > vendor_usual + 10 THEN 1 ELSE 0 END)                           AS cases_over_10_days_later,
    ROUND(100.0 * AVG(CASE WHEN days > vendor_usual + 10 THEN 1 ELSE 0 END), 1)         AS percent_over_10_days_later,

    -- Share of all days that lies above the vendor's usual time
    ROUND(100.0 * SUM(GREATEST(days - vendor_usual, 0)) / SUM(days), 1)                 AS percent_of_days_above_usual
FROM big_vendors
GROUP BY item_category
ORDER BY item_category;

-- Title: Does the usual time hold for later orders
-- Note: A stricter check. The usual time comes from orders of January to March 2018 and is tested on orders of April to June 2018. Same kind of cases, from vendors with at least 20 of them in the first period.
WITH cases AS (
    SELECT
        item_category,
        vendor_id,
        created_date,
        date_diff('day', first_vendor_date, first_clear_date) AS days
    FROM fact_cases
    JOIN dim_item ON fact_cases.item_key = dim_item.item_key
    JOIN (
        SELECT case_id, MIN(event_date) AS first_vendor_date
        FROM fact_events
        WHERE activity = 'Vendor creates invoice'
        GROUP BY case_id
    ) AS vendor_dates ON fact_cases.case_id = vendor_dates.case_id
    WHERE is_simple_case AND created_date < DATE '2018-07-01'
),
vendor_usual AS (
    -- Usual time per vendor, from the first three months only
    SELECT item_category, vendor_id, MEDIAN(days) AS usual_days
    FROM cases
    WHERE created_date < DATE '2018-04-01'
    GROUP BY item_category, vendor_id
    HAVING COUNT(*) >= 20
),
category_usual AS (
    -- One usual time per category, from the same months
    SELECT item_category, MEDIAN(days) AS usual_days
    FROM cases
    WHERE created_date < DATE '2018-04-01'
    GROUP BY item_category
)
SELECT
    cases.item_category,
    COUNT(*)                        AS later_cases,
    COUNT(DISTINCT cases.vendor_id) AS vendors,
    ROUND(100.0 * AVG(CASE WHEN ABS(days - vendor_usual.usual_days)   <= 10 THEN 1 ELSE 0 END), 1) AS percent_near_own_vendor,
    ROUND(100.0 * AVG(CASE WHEN ABS(days - category_usual.usual_days) <= 10 THEN 1 ELSE 0 END), 1) AS percent_near_category
FROM cases
JOIN vendor_usual   ON cases.item_category = vendor_usual.item_category AND cases.vendor_id = vendor_usual.vendor_id
JOIN category_usual ON cases.item_category = category_usual.item_category
WHERE created_date >= DATE '2018-04-01'
GROUP BY cases.item_category
ORDER BY cases.item_category
