-- Title: How many invoices would be late under each limit
-- Note: Days from the vendor's invoice date to the first clearing. An item that is still open counts as late if it already passed the limit. Otherwise the answer is unknown.
WITH invoices AS (
    -- Items with a real invoice. Left out: consignment, deleted items, and
    -- items cleared without an active invoice (rule M2).
    SELECT
        fact_cases.case_id,
        first_clear_date IS NOT NULL AS is_cleared,
        -- For open items, count the days until the log ends
        date_diff('day', first_vendor_date, COALESCE(first_clear_date, DATE '2019-01-18')) AS days
    FROM fact_cases
    JOIN case_checks ON fact_cases.case_id = case_checks.case_id
    WHERE item_category <> 'Consignment' AND case_status <> 'Deleted'
      AND first_vendor_date IS NOT NULL AND fact_cases.invoice_count > 0
      AND fact_cases.case_id NOT IN (SELECT case_id FROM fact_rule_results WHERE rule_id = 'M2' AND flagged)
)
SELECT
    limit_days,
    COUNT(*)                                                       AS items,
    SUM(CASE WHEN days > limit_days THEN 1 ELSE 0 END)                AS late,
    SUM(CASE WHEN days <= limit_days AND is_cleared THEN 1 ELSE 0 END) AS on_time,
    SUM(CASE WHEN days <= limit_days AND NOT is_cleared THEN 1 ELSE 0 END) AS unknown,
    ROUND(100.0 * SUM(CASE WHEN days > limit_days THEN 1 ELSE 0 END)
        / SUM(CASE WHEN days > limit_days OR is_cleared THEN 1 ELSE 0 END), 1) AS percent_late_of_known
FROM invoices, (VALUES (30), (45), (60), (75), (90)) AS limits(limit_days)
GROUP BY limit_days
ORDER BY limit_days;

-- Title: The 60-day limit by month of order
-- Note: Shows how the unknown answers pile up in the last months. Those months cannot be used fairly.
WITH invoices AS (
    SELECT
        fact_cases.case_id, fact_cases.created_date,
        first_clear_date IS NOT NULL AS is_cleared,
        date_diff('day', first_vendor_date, COALESCE(first_clear_date, DATE '2019-01-18')) AS days
    FROM fact_cases
    JOIN case_checks ON fact_cases.case_id = case_checks.case_id
    WHERE item_category <> 'Consignment' AND case_status <> 'Deleted'
      AND first_vendor_date IS NOT NULL AND fact_cases.invoice_count > 0
      AND fact_cases.case_id NOT IN (SELECT case_id FROM fact_rule_results WHERE rule_id = 'M2' AND flagged)
)
SELECT
    strftime(created_date, '%Y-%m')                                        AS order_month,
    COUNT(*)                                                               AS items,
    SUM(CASE WHEN days <= 60 AND NOT is_cleared THEN 1 ELSE 0 END)         AS unknown,
    ROUND(100.0 * AVG(CASE WHEN days <= 60 AND NOT is_cleared THEN 1 ELSE 0 END), 1) AS percent_unknown,
    ROUND(100.0 * SUM(CASE WHEN days > 60 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN days > 60 OR is_cleared THEN 1 ELSE 0 END), 0), 1) AS percent_late_of_known
FROM invoices
GROUP BY order_month
ORDER BY order_month;

-- Title: Most common number of days to clearing
-- Note: Cleared items only. Peaks at certain numbers can be a sign of agreed payment terms or fixed payment days.
SELECT
    CONCAT(CAST(FLOOR(days / 10) * 10 AS INTEGER), ' to ', CAST(FLOOR(days / 10) * 10 + 9 AS INTEGER)) AS days_to_clear,
    COUNT(*)                                                         AS items,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS percent
FROM (
    SELECT date_diff('day', first_vendor_date, first_clear_date) AS days
    FROM fact_cases
    JOIN case_checks ON fact_cases.case_id = case_checks.case_id
    WHERE item_category <> 'Consignment' AND first_vendor_date IS NOT NULL AND first_clear_date IS NOT NULL
)
WHERE days BETWEEN 0 AND 149
GROUP BY FLOOR(days / 10)
ORDER BY FLOOR(days / 10);

-- Title: Do vendors have their own usual payment time
-- Note: Vendors with at least 20 cleared items, grouped by their median days to clearing. Big differences suggest different agreed terms per vendor.
SELECT
    CASE
        WHEN median_days <= 30 THEN '1. up to 30 days'
        WHEN median_days <= 45 THEN '2. 31 to 45 days'
        WHEN median_days <= 60 THEN '3. 46 to 60 days'
        WHEN median_days <= 75 THEN '4. 61 to 75 days'
        ELSE '5. over 75 days'
    END           AS usual_time,
    COUNT(*)      AS vendors,
    SUM(items)    AS cleared_items
FROM (
    SELECT vendor_id, COUNT(*) AS items,
           MEDIAN(date_diff('day', first_vendor_date, first_clear_date)) AS median_days
    FROM fact_cases
    JOIN case_checks ON fact_cases.case_id = case_checks.case_id
    WHERE item_category <> 'Consignment' AND first_vendor_date IS NOT NULL AND first_clear_date IS NOT NULL
    GROUP BY vendor_id
    HAVING COUNT(*) >= 20
)
GROUP BY usual_time
ORDER BY usual_time
