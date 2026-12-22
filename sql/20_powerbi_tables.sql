-- Prepare simple tables for Power BI. Names start with "pbi_".

-- One row per order item. item_id is a short number that replaces the long
-- case_id in the bigger tables, which keeps the Power BI file small.
CREATE OR REPLACE TABLE pbi_items AS
SELECT
    CAST(ROW_NUMBER() OVER (ORDER BY fact_cases.case_id) AS INTEGER) AS item_id,
    fact_cases.case_id,
    fact_cases.vendor_id,
    CAST(fact_cases.item_key AS INTEGER)          AS item_key,
    fact_cases.created_date,
    fact_cases.first_clear_date,
    fact_cases.order_value_eur,
    fact_cases.case_status,
    fact_cases.days_order_to_receipt,
    fact_cases.days_receipt_to_invoice,
    fact_cases.days_invoice_to_clear,
    fact_cases.days_order_to_first_clear,

    -- 1 and 0 are easier than true and false in Power BI
    CAST(fact_cases.has_rework AS INTEGER)        AS has_rework,
    CAST(fact_cases.is_simple_case AS INTEGER)    AS is_simple_case,

    -- 1 for orders from January to June 2018, which had time to finish
    CAST(fact_cases.created_date < DATE '2018-07-01' AS INTEGER) AS is_first_half_2018,

    -- For the savings page. Empty if the item is not in the estimate.
    CAST(savings.case_id IS NOT NULL AS INTEGER)  AS in_savings_estimate,
    CAST(savings.days_to_ready AS INTEGER)        AS days_to_ready,
    CAST(savings.days_to_clear AS INTEGER)        AS days_to_clear,

    -- 1 = cleared after 60 days, 0 = not. Only orders until September 2018,
    -- because later ones have too many unknown answers.
    CASE WHEN fact_cases.created_date < DATE '2018-10-01' THEN model_data.is_late END AS is_late
FROM fact_cases
LEFT JOIN fact_savings_items AS savings ON fact_cases.case_id = savings.case_id
LEFT JOIN model_data ON fact_cases.case_id = model_data.case_id;

-- One row per wait between two steps, for orders from January to June 2018
CREATE OR REPLACE TABLE pbi_waits AS
SELECT
    item_id,
    previous_activity || ' > ' || activity AS waiting_between,
    waiting_days
FROM fact_events
JOIN pbi_items ON fact_events.case_id = pbi_items.case_id
WHERE is_first_half_2018 = 1 AND previous_activity IS NOT NULL;

-- One row per item and rule that could be tested
CREATE OR REPLACE TABLE pbi_rule_results AS
SELECT item_id, rule_id, CAST(flagged AS INTEGER) AS flagged
FROM fact_rule_results
JOIN pbi_items ON fact_rule_results.case_id = pbi_items.case_id;

-- The describing tables
CREATE OR REPLACE TABLE pbi_vendors AS SELECT vendor_id, vendor_name FROM dim_vendor;
CREATE OR REPLACE TABLE pbi_item_kinds AS SELECT * REPLACE (CAST(item_key AS INTEGER) AS item_key) FROM dim_item;
CREATE OR REPLACE TABLE pbi_rules AS
SELECT rule_id, rule_type, strength, rule_id || ' ' || description AS rule_name FROM dim_rule;
CREATE OR REPLACE TABLE pbi_dates AS
SELECT date, CAST(year AS INTEGER) AS year, year_month FROM dim_date WHERE date >= DATE '2018-01-01';
