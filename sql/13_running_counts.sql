-- How many receipts and invoices were active at the moment of each event?
-- Works like a bank balance: recording adds one, cancelling takes one away.

CREATE OR REPLACE TABLE running_counts AS

-- Step 1: mark each event with 1 or 0 for the things we want to count
WITH marks AS (
    SELECT
        case_id, activity, event_time,
        CASE WHEN activity = 'Record Goods Receipt'       THEN 1 ELSE 0 END AS goods,
        CASE WHEN activity = 'Record Service Entry Sheet' THEN 1 ELSE 0 END AS service,
        CASE WHEN activity = 'Cancel Goods Receipt'       THEN 1 ELSE 0 END AS goods_cancel,
        CASE WHEN activity = 'Record Invoice Receipt'     THEN 1 ELSE 0 END AS invoice,
        CASE WHEN activity = 'Cancel Invoice Receipt'     THEN 1 ELSE 0 END AS invoice_cancel
    FROM fact_events
),

-- Step 2: add the marks up from the start of the case until each event.
-- "so_far" includes everything in the same minute as the event.
-- "same_minute" is only that minute. We need it because the log has no
-- seconds, so we cannot know the order inside one minute.
totals AS (
    SELECT
        case_id, activity, event_time,
        SUM(goods)          OVER so_far      AS goods_so_far,
        SUM(service)        OVER so_far      AS service_so_far,
        SUM(goods_cancel)   OVER so_far      AS goods_cancel_so_far,
        SUM(goods_cancel)   OVER same_minute AS goods_cancel_now,
        SUM(invoice)        OVER so_far      AS invoices_so_far,
        SUM(invoice_cancel) OVER so_far      AS invoice_cancel_so_far,
        SUM(invoice_cancel) OVER same_minute AS invoice_cancel_now
    FROM marks
    WINDOW
        so_far      AS (PARTITION BY case_id ORDER BY event_time),
        same_minute AS (PARTITION BY case_id, event_time)
)

-- Step 3: calculate the balances. To give the benefit of the doubt, a
-- cancellation in the same minute is treated as happening just after.
SELECT
    case_id, activity, event_time,
    goods_so_far - (goods_cancel_so_far - goods_cancel_now)                  AS active_goods_receipts,
    goods_so_far + service_so_far - (goods_cancel_so_far - goods_cancel_now) AS active_receipts,
    invoices_so_far - (invoice_cancel_so_far - invoice_cancel_now)           AS active_invoices,

    -- For rule A3, the benefit of the doubt means counting fewer invoices
    invoices_so_far - invoice_cancel_so_far                                  AS active_invoices_lowest
FROM totals;
