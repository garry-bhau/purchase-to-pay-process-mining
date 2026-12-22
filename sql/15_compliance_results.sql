-- Title: Matching rules
-- Note: Every flag is for review, not proof of a problem. Percent uses only the items the rule can test. Order value is the value of the flagged items, not money lost.
SELECT
    dim_rule.rule_id,
    strength,
    description,
    COUNT(*)                                                           AS items_tested,
    SUM(CASE WHEN flagged THEN 1 ELSE 0 END)                           AS items_flagged,
    ROUND(100.0 * AVG(CASE WHEN flagged THEN 1 ELSE 0 END), 2)         AS percent,
    ROUND(SUM(CASE WHEN flagged THEN order_value_eur ELSE 0 END) / 1e6, 1) AS order_value_million_eur
FROM fact_rule_results
JOIN dim_rule   ON fact_rule_results.rule_id = dim_rule.rule_id
JOIN fact_cases ON fact_rule_results.case_id = fact_cases.case_id
WHERE rule_type = 'Matching'
GROUP BY dim_rule.rule_id, strength, description
ORDER BY strength, dim_rule.rule_id;

-- Title: Rules for all categories, split by category
-- Note: M1 to M4 apply to every category.
SELECT
    rule_id,
    item_category,
    COUNT(*)                                                   AS items_tested,
    SUM(CASE WHEN flagged THEN 1 ELSE 0 END)                   AS items_flagged,
    ROUND(100.0 * AVG(CASE WHEN flagged THEN 1 ELSE 0 END), 2) AS percent
FROM fact_rule_results
JOIN case_checks ON fact_rule_results.case_id = case_checks.case_id
WHERE rule_id LIKE 'M%'
GROUP BY rule_id, item_category
ORDER BY rule_id, item_category;

-- Title: Items with at least one strong matching flag
-- Note: An item with several strong flags is counted once. Percent uses all items in the category.
SELECT
    item_category,
    COUNT(*)                                                          AS items,
    SUM(CASE WHEN case_id IN (
        SELECT case_id FROM fact_rule_results JOIN dim_rule USING (rule_id)
        WHERE flagged AND strength = 'Strong') THEN 1 ELSE 0 END)     AS items_with_strong_flag,
    ROUND(100.0 * AVG(CASE WHEN case_id IN (
        SELECT case_id FROM fact_rule_results JOIN dim_rule USING (rule_id)
        WHERE flagged AND strength = 'Strong') THEN 1 ELSE 0 END), 2) AS percent
FROM case_checks
GROUP BY item_category
ORDER BY item_category;

-- Title: Cleared without an active invoice, a closer look
-- Note: If an invoice was recorded and then cancelled, clearing may only close the cancelled pair in the accounts. That is normal bookkeeping.
SELECT
    CASE
        WHEN invoice_count = 0 THEN 'No invoice was ever recorded'
        WHEN first_invoice_time > first_clear_time THEN 'Invoice recorded only after the clearing'
        ELSE 'Every earlier invoice had been cancelled'
    END      AS situation,
    COUNT(*) AS items
FROM fact_rule_results
JOIN case_checks ON fact_rule_results.case_id = case_checks.case_id
WHERE rule_id = 'M2' AND flagged
GROUP BY situation
ORDER BY items DESC, situation;

-- Title: Cleared without a receipt, a closer look
-- Note: Shows whether a receipt appears later, never appears, or was cancelled.
SELECT
    rule_id,
    CASE
        WHEN receipt_count = 0 THEN 'No receipt in the log'
        WHEN first_receipt_time > first_clear_time THEN 'Receipt recorded only after the clearing'
        ELSE 'Every earlier receipt had been cancelled'
    END      AS situation,
    COUNT(*) AS items
FROM fact_rule_results
JOIN case_checks ON fact_rule_results.case_id = case_checks.case_id
WHERE rule_id IN ('A2', 'B1') AND flagged
GROUP BY rule_id, situation
ORDER BY rule_id, items DESC, situation;

-- Title: Cleared without a receipt, was a real invoice open
-- Note: If no invoice was active either (rule M2), the clearing may only close a cancelled invoice. The most important cases to review are those with an active invoice.
SELECT
    b1.rule_id,
    CASE WHEN m2.flagged THEN 'No active invoice either' ELSE 'Active invoice, but no receipt' END AS situation,
    COUNT(*)                                AS items,
    ROUND(SUM(order_value_eur) / 1e6, 2)    AS order_value_million_eur
FROM fact_rule_results AS b1
JOIN fact_rule_results AS m2 ON b1.case_id = m2.case_id AND m2.rule_id = 'M2'
JOIN fact_cases ON b1.case_id = fact_cases.case_id
WHERE b1.rule_id IN ('A2', 'B1') AND b1.flagged
GROUP BY b1.rule_id, situation
ORDER BY b1.rule_id, situation;

-- Title: Segregation of duties
-- Note: Same person did both steps. Items that have both steps but no human user on one of them cannot be tested.
WITH both_steps AS (
    -- Count the items where both steps happened, whoever did them
    SELECT rule_id, COUNT(*) AS items_with_both_steps
    FROM duty_pairs, fact_cases
    WHERE case_id IN (SELECT case_id FROM fact_events WHERE activity = first_step)
      AND case_id IN (SELECT case_id FROM fact_events WHERE activity = second_step)
    GROUP BY rule_id
)
SELECT
    dim_rule.rule_id,
    description,
    ANY_VALUE(items_with_both_steps)                                   AS items_with_both_steps,
    ANY_VALUE(items_with_both_steps) - COUNT(*)                        AS cannot_be_tested,
    COUNT(*)                                                           AS items_tested,
    SUM(CASE WHEN flagged THEN 1 ELSE 0 END)                           AS items_flagged,
    ROUND(100.0 * AVG(CASE WHEN flagged THEN 1 ELSE 0 END), 2)         AS percent,
    ROUND(SUM(CASE WHEN flagged THEN order_value_eur ELSE 0 END) / 1e6, 1) AS order_value_million_eur
FROM fact_rule_results
JOIN dim_rule   ON fact_rule_results.rule_id = dim_rule.rule_id
JOIN both_steps ON fact_rule_results.rule_id = both_steps.rule_id
JOIN fact_cases ON fact_rule_results.case_id = fact_cases.case_id
GROUP BY dim_rule.rule_id, description
ORDER BY dim_rule.rule_id;

-- Title: How concentrated the same-person flags are
-- Note: Users who appear in at least one flag, and the share of flagged items that involve the five most frequent users. Names are anonymous.
WITH flagged_users AS (
    -- For each flag, find the person who did both steps
    SELECT DISTINCT duty_pairs.rule_id, first_people.case_id, first_people.user_name
    FROM duty_pairs
    JOIN human_steps AS first_people  ON first_people.activity = first_step
    JOIN human_steps AS second_people ON second_people.activity = second_step
                                     AND second_people.case_id = first_people.case_id
                                     AND second_people.user_name = first_people.user_name
),
ranked_users AS (
    SELECT rule_id, user_name,
           ROW_NUMBER() OVER (PARTITION BY rule_id ORDER BY COUNT(*) DESC, user_name) AS rank
    FROM flagged_users
    GROUP BY rule_id, user_name
)
SELECT
    flagged_users.rule_id,
    COUNT(DISTINCT case_id)                                    AS items_flagged,
    COUNT(DISTINCT flagged_users.user_name)                    AS users_involved,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN rank <= 5 THEN case_id END)
        / COUNT(DISTINCT case_id), 1)                          AS top_5_users_percent
FROM flagged_users
JOIN ranked_users ON flagged_users.rule_id = ranked_users.rule_id
                 AND flagged_users.user_name = ranked_users.user_name
GROUP BY flagged_users.rule_id
ORDER BY flagged_users.rule_id
