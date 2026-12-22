-- One row per event, with what came before and after it in the same case.
CREATE OR REPLACE TABLE fact_events AS
SELECT
    case_id,
    event_number,
    activity,
    user_name,
    event_time,
    value_eur,

    -- The company is Dutch, so we use the Dutch calendar day
    CAST(timezone('Europe/Amsterdam', event_time) AS DATE) AS event_date,

    -- LAG looks one row back, LEAD looks one row ahead
    LAG(activity)  OVER case_steps AS previous_activity,
    LEAD(activity) OVER case_steps AS next_activity,

    -- Days since the previous step. A day has 86,400 seconds.
    -- The first step of a case has no previous step, so this is empty.
    date_diff('second', LAG(event_time) OVER case_steps, event_time) / 86400.0 AS waiting_days,

    -- 1 for the first time this activity happens in the case, 2 for the second...
    ROW_NUMBER() OVER (PARTITION BY case_id, activity ORDER BY event_number) AS occurrence_number

FROM events_clean

-- "case_steps" is a short name for: stay inside one case, in the original order
WINDOW case_steps AS (PARTITION BY case_id ORDER BY event_number);
