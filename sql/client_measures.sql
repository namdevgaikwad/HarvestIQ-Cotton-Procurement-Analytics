-- =====================================================================
-- HarvestIQ Week 3 - Task 4: Client Measures (BRD v1.0: R12-R17)
-- =====================================================================

-- 1. R12 & R16-R17: Moisture-Adjusted Price (8% basis) & Deduction Check
CREATE OR REPLACE TABLE measure_r12_moisture_adjusted AS
WITH base AS (
    SELECT
        txn_no,
        txn_date,
        farmer_code,              -- Masked code only (Annexure A.4)
        village,
        grade_clean,              -- 'Fine', 'Medium', 'Kala'
        qty_kg,                   -- Raw qty converted to kg (Man * 20, Qtl * 100)
        rate_per_qtl,             -- Rule 2: if raw rate < 3000 then rate * 5 else rate
        moisture_pct,             -- Numeric moisture % (handle 'High' per Open Point 1)
        actual_deduction_kg,      -- Actual deduction converted to kg (Rule/R16)
        GREATEST(0, FLOOR(COALESCE(moisture_pct, 8) - 8)) AS excess_full_moisture_pct
    FROM clean_purchases
)
SELECT
    *,
    -- Rule 3: 1% weight off for each full % above 8
    qty_kg * (excess_full_moisture_pct / 100.0) AS rule3_expected_deduction_kg,
    (qty_kg * (1 - excess_full_moisture_pct / 100.0)) / 100.0 AS deducted_qty_qtl,
    -- Effective price paid per quintal on deducted weight
    (rate_per_qtl * (qty_kg / 100.0))
        / NULLIF((qty_kg * (1 - excess_full_moisture_pct / 100.0)) / 100.0, 0) AS price_paid_per_qtl_8pct,
    -- R17: Variance against Rule 3 (for farmers' complaints)
    actual_deduction_kg - (qty_kg * (excess_full_moisture_pct / 100.0)) AS deduction_variance_kg
FROM base;

-- 2. R13: Price Gap vs Rajkot APMC (Rule 4 grade mapping)
CREATE OR REPLACE TABLE measure_r13_rajkot_gap AS
SELECT
    m.txn_no,
    m.txn_date,
    DATE_TRUNC('week', m.txn_date) AS week_start,
    m.farmer_code,
    m.grade_clean,
    m.deducted_qty_qtl,
    m.price_paid_per_qtl_8pct,
    CASE
        WHEN m.grade_clean = 'Fine'   THEN r.max_price
        WHEN m.grade_clean = 'Medium' THEN r.modal_price
        WHEN m.grade_clean = 'Kala'   THEN r.min_price
        ELSE r.modal_price
    END AS rajkot_benchmark_price,
    m.price_paid_per_qtl_8pct - (
        CASE
            WHEN m.grade_clean = 'Fine'   THEN r.max_price
            WHEN m.grade_clean = 'Medium' THEN r.modal_price
            WHEN m.grade_clean = 'Kala'   THEN r.min_price
            ELSE r.modal_price
        END
    ) AS price_gap_per_qtl,
    (m.price_paid_per_qtl_8pct - (
        CASE
            WHEN m.grade_clean = 'Fine'   THEN r.max_price
            WHEN m.grade_clean = 'Medium' THEN r.modal_price
            WHEN m.grade_clean = 'Kala'   THEN r.min_price
            ELSE r.modal_price
        END
    )) * m.deducted_qty_qtl AS total_gap_inr
FROM measure_r12_moisture_adjusted m
LEFT JOIN rajkot_daily_prices r
    ON m.txn_date = r.market_date
WHERE r.modal_price IS NOT NULL;

-- 3. Weekly Summary for MD & Finance Head (Hetal Patel)
CREATE OR REPLACE TABLE measure_r13_weekly_summary AS
SELECT
    week_start,
    COUNT(*) AS txn_count,
    ROUND(SUM(deducted_qty_qtl), 2) AS total_deducted_qty_qtl,
    ROUND(AVG(price_gap_per_qtl), 2) AS avg_gap_per_qtl,
    ROUND(SUM(total_gap_inr), 2) AS total_extra_cost_inr
FROM measure_r13_rajkot_gap
GROUP BY week_start
ORDER BY week_start;

-- 4. R14: Payment Delays (Days from purchase to payment)
CREATE OR REPLACE TABLE measure_r14_payment_delays AS
SELECT
    txn_no,
    farmer_code,
    txn_date AS purchase_date,
    payment_date,
    DATEDIFF('day', txn_date, payment_date) AS delay_days
FROM clean_purchases
WHERE txn_date IS NOT NULL
  AND payment_date IS NOT NULL;

-- 5. R15: Volume Bought by Week and Village
CREATE OR REPLACE TABLE measure_r15_volume_week_village AS
SELECT
    DATE_TRUNC('week', txn_date) AS week_start,
    village,
    COUNT(*) AS txn_count,
    ROUND(SUM(qty_kg / 100.0), 2) AS total_qty_qtl
FROM clean_purchases
GROUP BY week_start, village
ORDER BY week_start, total_qty_qtl DESC;
