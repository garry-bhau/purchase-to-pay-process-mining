-- One row per case, with its full path written as one piece of text.
-- Cases with exactly the same text followed exactly the same path.
CREATE OR REPLACE TABLE case_variants AS
SELECT
    case_id,

    -- string_agg joins the text of many rows into one, in the order we choose
    string_agg(activity, ' > ' ORDER BY event_number) AS variant
FROM fact_events
GROUP BY case_id;
