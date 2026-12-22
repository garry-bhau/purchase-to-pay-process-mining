-- Title: From all orders to the value we can use
-- Note: Every row is a smaller part of the row above. Values are order values at creation.
SELECT step, items, ROUND(value / 1e6, 1) AS value_million_eur
FROM (
    SELECT 1 AS number, 'All items' AS step, COUNT(*) AS items, SUM(order_value_eur) AS value FROM fact_cases
    UNION ALL
    SELECT 2, 'First cleared in 2018', COUNT(*), SUM(order_value_eur) FROM fact_cases WHERE YEAR(first_clear_date) = 2018
    UNION ALL
    SELECT 3, 'Used in the estimate', COUNT(*), SUM(order_value_eur) FROM fact_savings_items
)
ORDER BY number;

-- Title: Estimated savings by scenario, today's process
-- Note: ESTIMATE. The discount rate, acceptance rate, window and 6% cost of money are assumptions, not data. Only items that were ready to pay within the window count.
SELECT
    scenario,
    ROUND(100 * ANY_VALUE(discount_rate), 1)   AS discount_percent,
    ROUND(100 * ANY_VALUE(acceptance_rate), 1) AS acceptance_percent,
    ANY_VALUE(window_days)                     AS window_days,
    ROUND(SUM(order_value_eur) / 1e6, 1)       AS value_ready_in_time_million,
    ROUND(SUM(order_value_eur * acceptance_rate * discount_rate) / 1e6, 2) AS discount_million,
    ROUND(SUM(order_value_eur * acceptance_rate * cost_of_money
              * GREATEST(days_to_clear - window_days, 0) / 365) / 1e6, 2)  AS cost_of_paying_early_million,
    ROUND(SUM(order_value_eur * acceptance_rate * (discount_rate
              - cost_of_money * GREATEST(days_to_clear - window_days, 0) / 365)) / 1e6, 2) AS net_saving_million
FROM fact_savings_items
JOIN dim_scenario ON days_to_ready <= window_days
GROUP BY scenario
ORDER BY scenario;

-- Title: Estimated savings if every item were ready in time
-- Note: ESTIMATE. Same assumptions, but without the "ready in time" limit. The gap to the table above is what a faster process could add.
SELECT
    scenario,
    ROUND(SUM(order_value_eur) / 1e6, 1)                                       AS value_million,
    ROUND(100.0 * SUM(CASE WHEN days_to_ready <= window_days THEN order_value_eur ELSE 0 END)
        / SUM(order_value_eur), 1)                                             AS percent_of_value_ready_today,
    ROUND(SUM(order_value_eur * acceptance_rate * (discount_rate
              - cost_of_money * GREATEST(days_to_clear - window_days, 0) / 365)) / 1e6, 2) AS net_saving_million
FROM fact_savings_items, dim_scenario
GROUP BY scenario
ORDER BY scenario;

-- Title: Net saving in million EUR for each discount and acceptance rate
-- Note: ESTIMATE. Today's process, 15-day window, 6% cost of money. Shows how much the answer depends on the assumptions.
WITH facts AS (
    -- Value ready in time, and the cost of paying all of it early
    SELECT
        SUM(order_value_eur) / 1e6                                                    AS value,
        SUM(order_value_eur * 0.06 * GREATEST(days_to_clear - 15, 0) / 365) / 1e6     AS cost
    FROM fact_savings_items
    WHERE days_to_ready <= 15
)
SELECT
    discount_percent,
    ROUND(0.10 * (value * discount_percent / 100 - cost), 2) AS acceptance_10_percent,
    ROUND(0.25 * (value * discount_percent / 100 - cost), 2) AS acceptance_25_percent,
    ROUND(0.40 * (value * discount_percent / 100 - cost), 2) AS acceptance_40_percent
FROM facts, (VALUES (0.5), (1.0), (2.0), (3.0)) AS rates(discount_percent)
ORDER BY discount_percent;

-- Title: Effect of the payment window
-- Note: ESTIMATE. Base case of 2% discount, 25% acceptance and 6% cost of money. Only the window changes.
SELECT
    window_days,
    ROUND(SUM(order_value_eur) / 1e6, 1) AS value_ready_in_time_million,
    ROUND(SUM(order_value_eur * 0.25 * (0.02 - 0.06 * GREATEST(days_to_clear - window_days, 0) / 365)) / 1e6, 2) AS net_saving_million
FROM fact_savings_items
JOIN (VALUES (5), (10), (15), (20), (30)) AS windows(window_days) ON days_to_ready <= window_days
GROUP BY window_days
ORDER BY window_days;

-- Title: What the data says about timing
-- Note: From the data. Days are counted from the vendor's invoice date.
SELECT
    item_category,
    COUNT(*)                                AS items,
    MEDIAN(days_to_ready)                   AS median_days_to_ready,
    MEDIAN(days_to_clear)                   AS median_days_to_clear,
    ROUND(100.0 * AVG(CASE WHEN days_to_ready <= 15 THEN 1 ELSE 0 END), 1) AS percent_ready_in_15_days,
    ROUND(100.0 * AVG(CASE WHEN days_to_clear <= 15 THEN 1 ELSE 0 END), 1) AS percent_cleared_in_15_days
FROM fact_savings_items
GROUP BY item_category
ORDER BY item_category;

-- Title: How sure are we about the value
-- Note: Simple items have one goods receipt, one invoice and one clearing. For the others we assume that the whole value follows the first invoice, which is less certain.
SELECT
    CASE WHEN is_simple_case THEN 'Simple items' ELSE 'Several receipts, invoices or clearings' END AS kind,
    COUNT(*)                             AS items,
    ROUND(SUM(order_value_eur) / 1e6, 1) AS value_million,
    ROUND(SUM(CASE WHEN days_to_ready <= 15 THEN order_value_eur * 0.25
              * (0.02 - 0.06 * GREATEST(days_to_clear - 15, 0) / 365) ELSE 0 END) / 1e6, 2) AS base_net_saving_million
FROM fact_savings_items
GROUP BY kind
ORDER BY kind DESC;

-- Title: Ten vendors to talk to first
-- Note: From the data. Vendors with the most value ready within 15 days. Whether they would give a discount is not known.
SELECT
    vendor_id,
    COUNT(*)                             AS items,
    ROUND(SUM(order_value_eur) / 1e6, 1) AS value_million,
    ROUND(100.0 * SUM(order_value_eur)
        / (SELECT SUM(order_value_eur) FROM fact_savings_items WHERE days_to_ready <= 15), 1) AS percent_of_value
FROM fact_savings_items
WHERE days_to_ready <= 15
GROUP BY vendor_id
ORDER BY SUM(order_value_eur) DESC, vendor_id
LIMIT 10
;

-- Title: How many days earlier can we pay before a discount loses money
-- Note: Simple arithmetic, with no guess about how many vendors accept. Days = discount / yearly cost of money x 365. The cost of money is still an assumption.
SELECT
    discount_percent,
    ROUND(discount_percent / 4 * 365, 0) AS days_if_money_costs_4_percent,
    ROUND(discount_percent / 6 * 365, 0) AS days_if_money_costs_6_percent,
    ROUND(discount_percent / 8 * 365, 0) AS days_if_money_costs_8_percent
FROM (VALUES (0.5), (1.0), (2.0), (3.0)) AS rates(discount_percent)
ORDER BY discount_percent;

-- Title: How many days earlier would we pay
-- Note: From the data, except the assumed 15-day window. Average for value ready within 15 days, where large orders count more. Compare it with the table above.
SELECT
    ROUND(SUM(order_value_eur * GREATEST(days_to_clear - 15, 0)) / SUM(order_value_eur), 1) AS average_days_earlier
FROM fact_savings_items
WHERE days_to_ready <= 15;

-- Title: What the five largest vendors are worth
-- Note: ESTIMATE. 2% discount, 15-day window and 6% cost of money. The first saving assumes that vendors accept for 25% of the value, the second that all five accept for everything.
WITH vendors AS (
    SELECT
        vendor_id,
        SUM(order_value_eur) AS value,
        SUM(order_value_eur * (0.02 - 0.06 * GREATEST(days_to_clear - 15, 0) / 365)) AS net_if_all_accept
    FROM fact_savings_items
    WHERE days_to_ready <= 15
    GROUP BY vendor_id
    ORDER BY value DESC, vendor_id
    LIMIT 5
)
SELECT
    COUNT(*)                                     AS vendors,
    ROUND(SUM(value) / 1e6, 1)                   AS value_million,
    ROUND(0.25 * SUM(net_if_all_accept) / 1e6, 2) AS net_saving_25_percent_accept_million,
    ROUND(SUM(net_if_all_accept) / 1e6, 2)       AS net_saving_all_accept_million
FROM vendors
