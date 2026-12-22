-- Check every rule in docs/compliance_rules.md.

-- The list of rules
CREATE OR REPLACE TABLE dim_rule (rule_id VARCHAR, rule_type VARCHAR, strength VARCHAR, description VARCHAR);
INSERT INTO dim_rule VALUES
    ('M1', 'Matching', 'Weak',   'Vendor invoice dated before the order'),
    ('M2', 'Matching', 'Strong', 'Cleared without an active invoice'),
    ('M3', 'Matching', 'Strong', 'Invoiced or cleared after deletion'),
    ('M4', 'Matching', 'Weak',   'Price changed after the invoice'),
    ('A1', 'Matching', 'Strong', 'Invoice after GR: invoice without a receipt'),
    ('A2', 'Matching', 'Strong', 'Invoice after GR: cleared without a receipt'),
    ('A3', 'Matching', 'Weak',   'Invoice after GR: more invoices than goods receipts'),
    ('B1', 'Matching', 'Strong', 'Invoice before GR: cleared without a receipt'),
    ('B2', 'Matching', 'Weak',   'Invoice before GR: no block removal logged'),
    ('C1', 'Matching', 'Weak',   '2-way match: receipt not expected'),
    ('D1', 'Matching', 'Strong', 'Consignment: invoice not expected'),
    ('S1', 'Same person', 'Same person', 'Created order and recorded goods receipt'),
    ('S2', 'Same person', 'Same person', 'Created order and recorded invoice'),
    ('S3', 'Same person', 'Same person', 'Recorded goods receipt and invoice'),
    ('S4', 'Same person', 'Same person', 'Recorded invoice and removed payment block'),
    ('S5', 'Same person', 'Same person', 'Recorded and cleared invoice');

-- The same-person rules compare these two steps
CREATE OR REPLACE TABLE duty_pairs (rule_id VARCHAR, first_step VARCHAR, second_step VARCHAR);
INSERT INTO duty_pairs VALUES
    ('S1', 'Create Purchase Order Item', 'Record Goods Receipt'),
    ('S2', 'Create Purchase Order Item', 'Record Invoice Receipt'),
    ('S3', 'Record Goods Receipt',       'Record Invoice Receipt'),
    ('S4', 'Record Invoice Receipt',     'Remove Payment Block'),
    ('S5', 'Record Invoice Receipt',     'Clear Invoice');

-- Facts about each case that several rules need
CREATE OR REPLACE TABLE case_checks AS
WITH deletions AS (
    SELECT
        case_id,
        MIN(event_date) FILTER (WHERE activity = 'Vendor creates invoice')        AS first_vendor_date,
        MAX(event_time) FILTER (WHERE activity = 'Change Price')                  AS last_price_change,
        MIN(event_time) FILTER (WHERE activity = 'Remove Payment Block')          AS first_block_removal,
        MAX(event_time) FILTER (WHERE activity = 'Delete Purchase Order Item')    AS delete_time,
        MAX(event_number) FILTER (WHERE activity = 'Delete Purchase Order Item')  AS delete_number,
        MAX(event_number) FILTER (WHERE activity = 'Reactivate Purchase Order Item') AS reactivate_number,
        MAX(event_time) FILTER (WHERE activity IN ('Record Invoice Receipt', 'Clear Invoice')) AS last_invoice_step
    FROM fact_events
    GROUP BY case_id
),
balances AS (
    -- The lowest balance found at any invoice or clearing. Checking every one
    -- of them means later problems in long cases are not missed.
    SELECT
        case_id,
        MIN(active_receipts) FILTER (WHERE activity = 'Record Invoice Receipt') AS receipts_at_invoice,
        MIN(active_receipts) FILTER (WHERE activity = 'Clear Invoice')          AS receipts_at_clear,
        MIN(active_invoices) FILTER (WHERE activity = 'Clear Invoice')          AS invoices_at_clear,
        MAX(active_invoices_lowest - active_goods_receipts)
            FILTER (WHERE activity = 'Record Invoice Receipt')                  AS most_extra_invoices
    FROM running_counts
    GROUP BY case_id
)
SELECT
    fact_cases.case_id, item_category, created_date,
    first_receipt_time, first_invoice_time, first_clear_time,
    goods_receipt_count, invoice_count, clear_count,
    goods_receipt_count + service_entry_count AS receipt_count,
    first_vendor_date, last_price_change, first_block_removal, delete_time, last_invoice_step,
    delete_number IS NOT NULL AND delete_number > COALESCE(reactivate_number, 0) AS is_deleted,
    receipts_at_invoice, receipts_at_clear, invoices_at_clear, most_extra_invoices
FROM fact_cases
JOIN dim_item  ON fact_cases.item_key = dim_item.item_key
JOIN deletions ON fact_cases.case_id = deletions.case_id
JOIN balances  ON fact_cases.case_id = balances.case_id;

-- One row for each case and rule that can be tested.
-- WHERE chooses the testable cases. "flagged" says whether the rule is broken.
CREATE OR REPLACE TABLE fact_rule_results AS

SELECT case_id, 'M1' AS rule_id, first_vendor_date < created_date AS flagged
FROM case_checks WHERE first_vendor_date IS NOT NULL
UNION ALL
SELECT case_id, 'M2', invoices_at_clear <= 0
FROM case_checks WHERE clear_count > 0
UNION ALL
-- COALESCE turns "no invoice step at all" into false
SELECT case_id, 'M3', COALESCE(last_invoice_step > delete_time, FALSE)
FROM case_checks WHERE is_deleted
UNION ALL
SELECT case_id, 'M4', COALESCE(last_price_change > first_invoice_time, FALSE)
FROM case_checks WHERE invoice_count > 0
UNION ALL
SELECT case_id, 'A1', receipts_at_invoice <= 0
FROM case_checks WHERE item_category = '3-way match, invoice after GR' AND invoice_count > 0
UNION ALL
SELECT case_id, 'A2', receipts_at_clear <= 0
FROM case_checks WHERE item_category = '3-way match, invoice after GR' AND clear_count > 0
UNION ALL
SELECT case_id, 'A3', most_extra_invoices > 0
FROM case_checks
WHERE item_category = '3-way match, invoice after GR' AND invoice_count > 0 AND goods_receipt_count > 0
UNION ALL
SELECT case_id, 'B1', receipts_at_clear <= 0
FROM case_checks WHERE item_category = '3-way match, invoice before GR' AND clear_count > 0
UNION ALL
SELECT case_id, 'B2', first_block_removal IS NULL OR first_block_removal > first_clear_time
FROM case_checks
WHERE item_category = '3-way match, invoice before GR' AND clear_count > 0
  AND first_invoice_time < first_receipt_time
UNION ALL
SELECT case_id, 'C1', receipt_count > 0
FROM case_checks WHERE item_category = '2-way match'
UNION ALL
SELECT case_id, 'D1', invoice_count > 0 OR clear_count > 0
FROM case_checks WHERE item_category = 'Consignment';

-- Same-person rules. First list which people did which step in each case.
CREATE OR REPLACE TABLE human_steps AS
SELECT DISTINCT case_id, activity, fact_events.user_name
FROM fact_events
JOIN dim_user ON fact_events.user_name = dim_user.user_name
WHERE user_type = 'human';

-- Put the people of the first step next to the people of the second step.
-- If any pair is the same person, BOOL_OR gives true.
INSERT INTO fact_rule_results
SELECT
    first_people.case_id,
    duty_pairs.rule_id,
    BOOL_OR(first_people.user_name = second_people.user_name)
FROM duty_pairs
JOIN human_steps AS first_people  ON first_people.activity = duty_pairs.first_step
JOIN human_steps AS second_people ON second_people.activity = duty_pairs.second_step
                                 AND second_people.case_id = first_people.case_id
GROUP BY first_people.case_id, duty_pairs.rule_id;
