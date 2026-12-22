-- Every number below counts problems, so every number must be 0.
SELECT
    -- No rows lost or added while building the fact tables
    ABS((SELECT COUNT(*) FROM fact_events) - (SELECT COUNT(*) FROM events_clean)) AS event_rows_differ,
    ABS((SELECT COUNT(*) FROM fact_cases) - (SELECT COUNT(*) FROM cases_clean))   AS case_rows_differ,

    -- The total order value is unchanged
    ABS((SELECT SUM(order_value_eur) FROM fact_cases)
      - (SELECT SUM(order_value_eur) FROM cases_clean))                           AS order_value_differs,

    -- Each dimension key appears only once
    (SELECT COUNT(*) - COUNT(DISTINCT vendor_id) FROM dim_vendor)  AS repeated_vendors,
    (SELECT COUNT(*) - COUNT(DISTINCT user_name) FROM dim_user)    AS repeated_users,
    (SELECT COUNT(*) - COUNT(DISTINCT activity) FROM dim_activity) AS repeated_activities,
    (SELECT COUNT(*) - COUNT(DISTINCT case_id) FROM fact_cases)    AS repeated_cases,

    -- Every fact row finds its match in the dimensions
    (SELECT COUNT(*) FROM fact_cases WHERE vendor_id NOT IN (SELECT vendor_id FROM dim_vendor))    AS missing_vendors,
    (SELECT COUNT(*) FROM fact_events WHERE user_name NOT IN (SELECT user_name FROM dim_user))     AS missing_users,
    (SELECT COUNT(*) FROM fact_events WHERE activity NOT IN (SELECT activity FROM dim_activity))   AS missing_activities,
    (SELECT COUNT(*) FROM fact_events WHERE event_date NOT IN (SELECT date FROM dim_date))         AS missing_event_dates,
    (SELECT COUNT(*) FROM fact_cases WHERE created_date NOT IN (SELECT date FROM dim_date))        AS missing_order_dates,

    -- Time never runs backwards inside a case
    (SELECT COUNT(*) FROM fact_events WHERE waiting_days < 0) AS negative_waiting_times
