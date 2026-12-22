-- Remove events with impossible dates, and label who did each event.
SELECT
    *,

    -- Batch users are automatic programs. NONE means nobody was recorded.
    CASE
        WHEN user_name = 'NONE'       THEN 'not recorded'
        WHEN user_name LIKE 'batch_%' THEN 'batch'
        ELSE 'human'
    END AS user_type

FROM events

-- Keep only believable dates. The log covers orders created from January 2018,
-- so we allow one year earlier for older invoices. The last system event is on
-- 18 January 2019, so nothing can have happened after that day.
WHERE event_time >= TIMESTAMPTZ '2017-01-01 00:00:00+00'
  AND event_time <  TIMESTAMPTZ '2019-01-19 00:00:00+00'
