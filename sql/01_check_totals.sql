-- Count the five totals we compare with the numbers published by 4TU.
-- Each small query in brackets is a subquery that returns one number.
SELECT
    (SELECT COUNT(*) FROM events)                          AS events,
    (SELECT COUNT(DISTINCT case_id) FROM cases)            AS cases,
    (SELECT COUNT(DISTINCT purchase_document) FROM cases)  AS purchase_documents,
    (SELECT COUNT(DISTINCT activity) FROM events)          AS activities,
    -- 'NONE' means no user was recorded, so it is not a real user
    (SELECT COUNT(DISTINCT user_name) FROM events
     WHERE user_name <> 'NONE' AND user_name <> '')        AS users
