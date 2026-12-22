-- Title: How many different paths exist
-- Note: Orders from January to June 2018. A variant is one exact order of steps. Steps in the same minute have no certain order, so the number of variants is somewhat too high.
SELECT
    item_category,
    COUNT(*)                                                  AS cases,
    COUNT(DISTINCT variant)                                   AS variants,
    ROUND(100.0 * COUNT(DISTINCT variant) / COUNT(*), 1)      AS variants_per_100_cases
FROM case_variants
JOIN fact_cases ON case_variants.case_id = fact_cases.case_id
JOIN dim_item   ON fact_cases.item_key = dim_item.item_key
WHERE created_date < DATE '2018-07-01'
GROUP BY item_category
ORDER BY item_category;

-- Title: Top five variants in each category
-- Note: Orders from January to June 2018. Percent is the share of cases in the same category.
WITH variant_counts AS (
    SELECT item_category, variant, COUNT(*) AS cases
    FROM case_variants
    JOIN fact_cases ON case_variants.case_id = fact_cases.case_id
    JOIN dim_item   ON fact_cases.item_key = dim_item.item_key
    WHERE created_date < DATE '2018-07-01'
    GROUP BY item_category, variant
),
ranked AS (
    SELECT
        *,
        -- Number the variants from most to least common inside each category
        ROW_NUMBER() OVER (PARTITION BY item_category ORDER BY cases DESC, variant) AS rank,
        -- SUM as a window function gives the category total on every row
        100.0 * cases / SUM(cases) OVER (PARTITION BY item_category) AS percent
    FROM variant_counts
)
SELECT item_category, rank, cases, ROUND(percent, 1) AS percent, variant
FROM ranked
WHERE rank <= 5
ORDER BY item_category, rank;

-- Title: Biggest bottlenecks in each category
-- Note: Orders from January to June 2018. Ranked by total waiting days, so a wait must be long and also common to rank high. Share is the part of all waiting days in that category.
WITH steps AS (
    SELECT
        item_category,
        previous_activity,
        fact_events.activity,
        COUNT(DISTINCT fact_events.case_id) AS cases,
        MEDIAN(waiting_days)                AS median_days,
        quantile_cont(waiting_days, 0.9)    AS p90_days,
        SUM(waiting_days)                   AS total_days
    FROM fact_events
    JOIN fact_cases ON fact_events.case_id = fact_cases.case_id
    JOIN dim_item   ON fact_cases.item_key = dim_item.item_key
    WHERE created_date < DATE '2018-07-01' AND previous_activity IS NOT NULL
    GROUP BY item_category, previous_activity, fact_events.activity
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY item_category ORDER BY total_days DESC, previous_activity, activity) AS rank,
        100.0 * total_days / SUM(total_days) OVER (PARTITION BY item_category) AS share
    FROM steps
)
SELECT
    item_category,
    rank,
    previous_activity || ' > ' || activity AS waiting_between,
    cases,
    ROUND(median_days, 1)                  AS median_days,
    ROUND(p90_days, 1)                     AS p90_days,
    ROUND(share, 1)                        AS share_percent
FROM ranked
WHERE rank <= 5
ORDER BY item_category, rank;

-- Title: Days from invoice to clearing, with and without a payment block
-- Note: Simple cases ordered from January to June 2018. A block is counted when someone removed it. This shows a link, not proof that the block causes the wait.
SELECT
    item_category,
    CASE WHEN case_id IN (SELECT case_id FROM fact_events WHERE activity = 'Remove Payment Block')
         THEN 'block removed' ELSE 'no block removed' END AS payment_block,
    COUNT(*)                                              AS cases,
    ROUND(MEDIAN(days_invoice_to_clear), 1)               AS median_days,
    ROUND(quantile_cont(days_invoice_to_clear, 0.9), 1)   AS p90_days
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
WHERE is_simple_case AND created_date < DATE '2018-07-01'
GROUP BY item_category, payment_block
ORDER BY item_category, payment_block;

-- Title: Orders created after the vendor's invoice date
-- Note: Orders from January to June 2018 with a vendor invoice. Compares calendar days, because vendor dates have no time. A flag for review, since a wrong date is also possible.
SELECT
    item_category,
    COUNT(*)                                                                       AS cases_with_vendor_invoice,
    SUM(CASE WHEN first_vendor_date < created_date THEN 1 ELSE 0 END)              AS order_created_later,
    ROUND(100.0 * AVG(CASE WHEN first_vendor_date < created_date THEN 1 ELSE 0 END), 1) AS percent
FROM fact_cases
JOIN dim_item ON fact_cases.item_key = dim_item.item_key
JOIN (
    SELECT case_id, MIN(event_date) AS first_vendor_date
    FROM fact_events
    WHERE activity = 'Vendor creates invoice'
    GROUP BY case_id
) AS vendor_dates ON fact_cases.case_id = vendor_dates.case_id
WHERE created_date < DATE '2018-07-01'
GROUP BY item_category
ORDER BY item_category
