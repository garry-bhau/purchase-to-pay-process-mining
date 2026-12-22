-- The arrows of the process map for one item category.
-- The question mark is filled in by Python with the category name.

-- Choose the cases first: one category, ordered from January to June 2018
WITH chosen_events AS (
    SELECT fact_events.*
    FROM fact_events
    JOIN fact_cases ON fact_events.case_id = fact_cases.case_id
    JOIN dim_item   ON fact_cases.item_key = dim_item.item_key
    WHERE item_category = ? AND created_date < DATE '2018-07-01'
)

-- One arrow for each pair "previous step -> this step".
-- The first step of a case has no previous step, so its arrow comes from Start.
SELECT
    COALESCE(previous_activity, 'Start') AS from_step,
    activity                             AS to_step,
    COUNT(*)                             AS times,
    COUNT(DISTINCT case_id)              AS cases,
    MEDIAN(waiting_days)                 AS median_days,
    SUM(waiting_days)                    AS total_days
FROM chosen_events
GROUP BY from_step, to_step

-- UNION ALL puts a second result below the first one
UNION ALL

-- The last step of a case gets an arrow to End
SELECT activity, 'End', COUNT(*), COUNT(DISTINCT case_id), NULL, NULL
FROM chosen_events
WHERE next_activity IS NULL
GROUP BY activity

ORDER BY cases DESC, from_step, to_step
