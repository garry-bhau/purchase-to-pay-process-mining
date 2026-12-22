-- Title: Overview page
-- Note: No slicer selected.
SELECT
    COUNT(*)                                                         AS "Items",
    ROUND(SUM(order_value_eur) / 1e6, 1)                             AS "Order Value (million)",
    SUM(CASE WHEN case_status = 'Cleared' THEN 1 ELSE 0 END)         AS "Cleared Items",
    ROUND(100.0 * AVG(CASE WHEN case_status = 'Cleared' THEN 1 ELSE 0 END), 1) AS "Cleared %",
    ROUND(MEDIAN(days_order_to_first_clear) FILTER (WHERE is_first_half_2018 = 1), 1) AS "Median Days to Clear",
    ROUND(quantile_cont(days_order_to_first_clear, 0.9) FILTER (WHERE is_first_half_2018 = 1), 1) AS "P90 Days to Clear",
    ROUND(100.0 * AVG(has_rework), 1)                                AS "Rework %"
FROM items;

-- Title: Overview page by item category
-- Note: Select one category in the slicer, or compare with the table visual.
SELECT
    item_category,
    COUNT(*)                                                         AS "Items",
    ROUND(SUM(order_value_eur) / 1e6, 1)                             AS "Order Value (million)",
    ROUND(100.0 * AVG(CASE WHEN case_status = 'Cleared' THEN 1 ELSE 0 END), 1) AS "Cleared %",
    ROUND(MEDIAN(days_order_to_first_clear) FILTER (WHERE is_first_half_2018 = 1), 1) AS "Median Days to Clear",
    ROUND(100.0 * AVG(has_rework), 1)                                AS "Rework %"
FROM items JOIN item_kinds USING (item_key)
GROUP BY item_category
ORDER BY item_category;

-- Title: Overview page, items ordered and cleared by month
-- Note: Compare a few points of the line chart.
SELECT
    year_month,
    (SELECT COUNT(*) FROM items WHERE strftime(created_date, '%Y-%m') = year_month)     AS "Items",
    (SELECT COUNT(*) FROM items WHERE strftime(first_clear_date, '%Y-%m') = year_month) AS "Items First Cleared"
FROM (SELECT DISTINCT year_month FROM dates) AS months
ORDER BY year_month;

-- Title: Bottlenecks page, top five waits
-- Note: Select "3-way match, invoice before GR" in the slicer.
SELECT
    waiting_between,
    COUNT(DISTINCT item_id)                        AS "Items on Path",
    ROUND(MEDIAN(waiting_days), 1)                 AS "Median Wait",
    ROUND(quantile_cont(waiting_days, 0.9), 1)     AS "P90 Wait",
    ROUND(100.0 * SUM(waiting_days) / SUM(SUM(waiting_days)) OVER (), 1) AS "Share of Waiting %"
FROM waits JOIN items USING (item_id) JOIN item_kinds USING (item_key)
WHERE item_category = '3-way match, invoice before GR'
GROUP BY waiting_between
ORDER BY SUM(waiting_days) DESC
LIMIT 5;

-- Title: Bottlenecks page, stages of simple items
-- Note: No slicer selected in the table visual.
SELECT
    item_category,
    COUNT(*)                                  AS "Simple Items",
    ROUND(MEDIAN(days_order_to_receipt), 1)   AS "Median Order to Receipt",
    ROUND(MEDIAN(days_receipt_to_invoice), 1) AS "Median Receipt to Invoice",
    ROUND(MEDIAN(days_invoice_to_clear), 1)   AS "Median Invoice to Clear"
FROM items JOIN item_kinds USING (item_key)
WHERE is_simple_case = 1 AND is_first_half_2018 = 1
GROUP BY item_category
ORDER BY item_category;

-- Title: Compliance page by rule
-- Note: No slicer selected.
SELECT
    rule_name,
    strength,
    COUNT(*)                         AS "Items Tested",
    SUM(flagged)                     AS "Items Flagged",
    ROUND(100.0 * AVG(flagged), 2)   AS "Flagged %",
    ROUND(SUM(CASE WHEN flagged = 1 THEN order_value_eur ELSE 0 END) / 1e6, 1) AS "Flagged Order Value (million)"
FROM rule_results JOIN rules USING (rule_id) JOIN items USING (item_id)
GROUP BY rule_name, strength
ORDER BY rule_name;

-- Title: Compliance page, cards
-- Note: An item with several flags is counted once.
SELECT
    COUNT(DISTINCT CASE WHEN strength = 'Strong' THEN item_id END)      AS "Items with Strong Flag",
    COUNT(DISTINCT CASE WHEN strength = 'Same person' THEN item_id END) AS "Items with Same Person Flag"
FROM rule_results JOIN rules USING (rule_id)
WHERE flagged = 1;

-- Title: Vendors and Savings page, three slider settings
-- Note: ESTIMATE. Set the four sliders to the values in each row. Cost of money is 6 in all rows.
SELECT
    discount                             AS "Discount percent",
    acceptance                           AS "Acceptance percent",
    window_days                          AS "Payment window",
    ROUND(SUM(order_value_eur) / 1e6, 1) AS "Value Ready in Time (million)",
    ROUND(SUM(order_value_eur * acceptance / 100
        * (discount / 100 - 0.06 * GREATEST(days_to_clear - window_days, 0) / 365)) / 1e6, 2) AS "Net Saving (million)"
FROM items
JOIN (VALUES (1.0, 10.0, 10), (2.0, 25.0, 15), (3.0, 40.0, 20)) AS sliders(discount, acceptance, window_days)
  ON in_savings_estimate = 1 AND days_to_ready <= window_days
GROUP BY discount, acceptance, window_days
ORDER BY discount;

-- Title: Vendors and Savings page, top five vendors
-- Note: Sliders at 2, 25, 15 and 6. Sorted by Value Ready in Time.
SELECT
    vendor_id,
    (SELECT COUNT(*) FROM items AS i WHERE i.vendor_id = items.vendor_id)          AS "Items",
    ROUND(SUM(order_value_eur) / 1e6, 1)                                           AS "Value Ready in Time (million)",
    ROUND(SUM(order_value_eur * 0.25 * (0.02 - 0.06 * GREATEST(days_to_clear - 15, 0) / 365)) / 1e6, 3) AS "Net Saving (million)",
    (SELECT ROUND(100.0 * AVG(is_late), 1) FROM items AS i WHERE i.vendor_id = items.vendor_id) AS "Late %"
FROM items
WHERE in_savings_estimate = 1 AND days_to_ready <= 15
GROUP BY vendor_id
ORDER BY SUM(order_value_eur) DESC
LIMIT 5
