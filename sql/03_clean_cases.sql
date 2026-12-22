-- Add the creation time, order value and current status to every case.

-- WITH gives a subquery a name, so we can use it like a table below.
-- case_facts has one row per case and says which steps happened.
WITH case_facts AS (
    SELECT
        case_id,

        -- Every case has exactly one "Create Purchase Order Item" event
        MIN(CASE WHEN activity = 'Create Purchase Order Item' THEN event_time END) AS created_time,
        MIN(CASE WHEN activity = 'Create Purchase Order Item' THEN value_eur END)  AS order_value_eur,

        -- MAX of 1s and 0s gives 1 if the step happened at least once
        MAX(CASE WHEN activity = 'Clear Invoice' THEN 1 ELSE 0 END)          AS has_clear,
        MAX(CASE WHEN activity = 'Record Invoice Receipt' THEN 1 ELSE 0 END) AS has_invoice,
        MAX(CASE WHEN activity IN ('Record Goods Receipt', 'Record Service Entry Sheet')
                 THEN 1 ELSE 0 END)                                          AS has_receipt,

        -- An item can be deleted and later reactivated, so we compare positions.
        -- The later of the two steps decides. 0 means it never happened.
        MAX(CASE WHEN activity = 'Delete Purchase Order Item' THEN event_number ELSE 0 END)     AS last_delete,
        MAX(CASE WHEN activity = 'Reactivate Purchase Order Item' THEN event_number ELSE 0 END) AS last_reactivate
    FROM events_clean
    GROUP BY case_id
)

SELECT
    cases.*,
    case_facts.created_time,
    case_facts.order_value_eur,

    -- CASE checks the rules from top to bottom and uses the first that is true
    CASE
        WHEN has_clear = 1                         THEN 'Cleared'
        WHEN last_delete > last_reactivate         THEN 'Deleted'
        WHEN item_category = 'Consignment'         THEN 'No invoice expected'
        WHEN has_invoice = 1                       THEN 'Invoiced, not cleared'
        WHEN has_receipt = 1                       THEN 'Received, not invoiced'
        ELSE 'Ordered only'
    END AS case_status

FROM cases
JOIN case_facts ON cases.case_id = case_facts.case_id
