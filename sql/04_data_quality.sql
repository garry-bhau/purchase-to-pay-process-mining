-- Title: Rows removed by the date filter
-- Note: We removed events, not cases. Every case is still present.
SELECT
    (SELECT COUNT(*) FROM events)                                          AS events_before,
    (SELECT COUNT(*) FROM events_clean)                                    AS events_after,
    (SELECT COUNT(*) FROM events) - (SELECT COUNT(*) FROM events_clean)    AS events_removed,
    (SELECT COUNT(*) FROM cases) - (SELECT COUNT(*) FROM cases_clean)      AS cases_removed;

-- Title: Which events had impossible dates
-- Note: All of them are vendor document dates. No step recorded by the company's own system is affected.
SELECT
    activity,
    SUM(CASE WHEN event_time < TIMESTAMPTZ '2017-01-01 00:00:00+00' THEN 1 ELSE 0 END)  AS too_early,
    SUM(CASE WHEN event_time >= TIMESTAMPTZ '2019-01-19 00:00:00+00' THEN 1 ELSE 0 END) AS too_late,
    COUNT(DISTINCT case_id)                                                             AS cases_affected
FROM events
WHERE event_time < TIMESTAMPTZ '2017-01-01 00:00:00+00'
   OR event_time >= TIMESTAMPTZ '2019-01-19 00:00:00+00'
GROUP BY activity
ORDER BY activity;

-- Title: Vendor dates have no real time of day
-- Note: They are always 23:59 Dutch time, so use them for days, never for hours.
SELECT
    strftime(timezone('Europe/Amsterdam', event_time), '%H:%M') AS dutch_time,
    COUNT(*)                                                    AS vendor_events
FROM events
WHERE activity IN ('Vendor creates invoice', 'Vendor creates debit memo')
GROUP BY dutch_time;

-- Title: Vendor invoices dated before the order was created
-- Note: Kept. This can be a real order made after the invoice, or a wrong date. The log cannot tell us which.
SELECT
    COUNT(*)                                                                  AS vendor_invoices,
    SUM(CASE WHEN event_time < created_time THEN 1 ELSE 0 END)                AS dated_before_order,
    ROUND(100.0 * AVG(CASE WHEN event_time < created_time THEN 1 ELSE 0 END), 1) AS percent
FROM events_clean
JOIN cases_clean ON events_clean.case_id = cases_clean.case_id
WHERE activity = 'Vendor creates invoice';

-- Title: Who did the events
-- Note: Counted after cleaning.
SELECT
    user_type,
    COUNT(*)                                                        AS events,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM events_clean), 1) AS percent,
    COUNT(DISTINCT CASE WHEN user_name <> 'NONE' THEN user_name END) AS users
FROM events_clean
GROUP BY user_type
ORDER BY events DESC, 1;

-- Title: Where the user is missing
-- Note: Only four activities ever have a missing user.
SELECT
    activity,
    COUNT(*)                                                                    AS events,
    SUM(CASE WHEN user_type = 'not recorded' THEN 1 ELSE 0 END)                 AS no_user,
    ROUND(100.0 * AVG(CASE WHEN user_type = 'not recorded' THEN 1 ELSE 0 END), 1) AS percent
FROM events_clean
GROUP BY activity
HAVING no_user > 0
ORDER BY no_user DESC;

-- Title: Clear Invoice events by month, with and without a user
-- Note: Shows whether the missing users are spread out or belong to one period.
SELECT
    strftime(event_time, '%Y-%m')                               AS month,
    COUNT(*)                                                    AS clear_events,
    SUM(CASE WHEN user_type = 'not recorded' THEN 1 ELSE 0 END) AS no_user
FROM events_clean
WHERE activity = 'Clear Invoice'
GROUP BY month
ORDER BY month;

-- Title: When were invoices cleared without a user
-- Note: Shown in Dutch time. Compare with the month table above.
SELECT
    strftime(timezone('Europe/Amsterdam', event_time), '%Y-%m-%d %H:%M') AS dutch_time,
    COUNT(*)                                                             AS clear_events
FROM events_clean
WHERE activity = 'Clear Invoice' AND user_type = 'not recorded'
GROUP BY dutch_time
ORDER BY clear_events DESC
LIMIT 5;

-- Title: Main activities done by batch users
-- Note: The ten activities with the most batch events.
SELECT
    activity,
    COUNT(*)                                                             AS events,
    SUM(CASE WHEN user_type = 'batch' THEN 1 ELSE 0 END)                 AS batch_events,
    ROUND(100.0 * AVG(CASE WHEN user_type = 'batch' THEN 1 ELSE 0 END), 1) AS percent
FROM events_clean
GROUP BY activity
ORDER BY batch_events DESC, activity
LIMIT 10;

-- Title: Status of every case at the end of the log
-- Note: Cleared means at least one invoice was cleared. A case with many invoices may still have some open.
SELECT
    case_status,
    COUNT(*)                                                        AS cases,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM cases_clean), 1) AS percent
FROM cases_clean
GROUP BY case_status
ORDER BY cases DESC;

-- Title: Status by item category
-- Note: Consignment items are invoiced in a separate process, so they never show a cleared invoice.
SELECT item_category, case_status, COUNT(*) AS cases
FROM cases_clean
GROUP BY item_category, case_status
ORDER BY item_category, cases DESC;

-- Title: Share of cases cleared, by month of order
-- Note: Consignment is left out. Newer orders had less time to finish before the log ended, so a low share does not prove slower work.
SELECT
    strftime(created_time, '%Y-%m')                                          AS order_month,
    COUNT(*)                                                                 AS cases,
    ROUND(100.0 * AVG(CASE WHEN case_status = 'Cleared' THEN 1 ELSE 0 END), 1) AS percent_cleared
FROM cases_clean
WHERE item_category <> 'Consignment'
GROUP BY order_month
ORDER BY order_month;

-- Title: Does the value change inside a case
-- Note: In most cases the same value is repeated on every event.
SELECT
    item_category,
    COUNT(*)                                               AS cases,
    SUM(CASE WHEN different_values > 1 THEN 1 ELSE 0 END)  AS cases_where_value_changes
FROM (
    SELECT case_id, COUNT(DISTINCT value_eur) AS different_values
    FROM events_clean
    GROUP BY case_id
) AS value_counts
JOIN cases_clean ON value_counts.case_id = cases_clean.case_id
GROUP BY item_category
ORDER BY item_category;

-- Title: Three ways to total the value, in million EUR
-- Note: Adding every event counts the same order again and again. We use the value at order creation.
SELECT
    ROUND((SELECT SUM(value_eur) FROM events_clean) / 1e6, 1)          AS adding_every_event,
    ROUND((SELECT SUM(order_value_eur) FROM cases_clean) / 1e6, 1)     AS value_at_creation,
    ROUND((SELECT SUM(highest) FROM (
        SELECT MAX(value_eur) AS highest FROM events_clean GROUP BY case_id
    )) / 1e6, 1)                                                       AS highest_value_per_case;

-- Title: Orders with zero value
-- Note: Kept. They matter for counts, but add nothing to savings.
SELECT
    COUNT(*)                                              AS cases,
    SUM(CASE WHEN order_value_eur = 0 THEN 1 ELSE 0 END)  AS zero_value_cases
FROM cases_clean;

-- Title: Events that look like exact copies
-- Note: Same case, activity, time, user and value. Kept, because one order can have many real receipts in the same minute.
SELECT activity, SUM(copies - 1) AS extra_copies
FROM (
    SELECT activity, COUNT(*) AS copies
    FROM events_clean
    GROUP BY case_id, activity, event_time, user_name, value_eur
) AS grouped
GROUP BY activity
HAVING extra_copies > 0
ORDER BY extra_copies DESC
LIMIT 5;

-- Title: Vendor names shared by several vendor IDs
-- Note: vendor_id is the safe key. Each ID has only one name.
SELECT
    SUM(CASE WHEN ids > 1 THEN 1 ELSE 0 END) AS names_with_several_ids,
    MAX(ids)                                 AS most_ids_for_one_name
FROM (SELECT vendor_name, COUNT(DISTINCT vendor_id) AS ids FROM cases_clean GROUP BY vendor_name) AS names
