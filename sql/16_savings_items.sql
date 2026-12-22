-- Prepare the items and the assumptions for the discount estimate.

-- The assumptions. None of these numbers come from the data.
CREATE OR REPLACE TABLE dim_scenario (
    scenario VARCHAR, discount_rate DOUBLE, acceptance_rate DOUBLE, window_days INTEGER, cost_of_money DOUBLE
);
INSERT INTO dim_scenario VALUES
    ('1 Low',  0.01, 0.10, 10, 0.06),
    ('2 Base', 0.02, 0.25, 15, 0.06),
    ('3 High', 0.03, 0.40, 20, 0.06);

-- One row per item that could earn a discount
CREATE OR REPLACE TABLE fact_savings_items AS
WITH ready AS (
    SELECT
        fact_cases.case_id, vendor_id, item_category, is_simple_case,
        order_value_eur, first_vendor_date, first_clear_date,

        -- An item is ready when the last of these three things has happened.
        -- GREATEST picks the latest time and ignores empty ones. A block
        -- removed after the first clearing did not hold up that payment.
        GREATEST(
            fact_cases.first_invoice_time,
            fact_cases.first_receipt_time,
            CASE WHEN first_block_removal <= fact_cases.first_clear_time THEN first_block_removal END
        ) AS ready_time
    FROM fact_cases
    JOIN case_checks ON fact_cases.case_id = case_checks.case_id
    WHERE YEAR(first_clear_date) = 2018
      AND first_vendor_date IS NOT NULL
      AND order_value_eur > 0
      AND fact_cases.case_id NOT IN (SELECT case_id FROM fact_rule_results WHERE rule_id = 'M2' AND flagged)
)
SELECT
    *,
    -- Whole days, counted from the vendor's invoice date
    date_diff('day', first_vendor_date, CAST(timezone('Europe/Amsterdam', ready_time) AS DATE)) AS days_to_ready,
    date_diff('day', first_vendor_date, first_clear_date)                                       AS days_to_clear
FROM ready;
