-- Split Gondal yard vs. Factory gate purchases and map to existing APMC benchmarks:
--   Gondal Yard / Gondal -> Gondal APMC
--   Factory Gate         -> Rajkot APMC
-- Does not depend on row_status or modify the existing data-loading pipeline.

CREATE OR REPLACE VIEW v_gondal_yard_gate_split AS
SELECT
    TXN_NO,
    TXN_DATE,
    TYPE,
    PARTY_CODE,
    VARIETY,
    GRADE,
    QTY,
    UNIT,
    RATE,
    AMOUNT,
    MARKET AS raw_market,
    CASE
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) = 'gondal yard' THEN 'Gondal Yard'
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) = 'factory gate' THEN 'Factory Gate'
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) = 'gondal' THEN 'Gondal (Unspecified)'
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) LIKE '%rajkot%' THEN 'Rajkot'
        WHEN TRIM(COALESCE(MARKET, '')) = '' THEN 'Unknown'
        ELSE 'Other'
    END AS market_channel,
    CASE
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) IN ('gondal yard', 'gondal')
            THEN 'Gondal APMC'
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) = 'factory gate'
            OR LOWER(TRIM(COALESCE(MARKET, ''))) LIKE '%rajkot%'
            THEN 'Rajkot APMC'
        ELSE NULL
    END AS benchmark_market,
    MOISTURE,
    DEDUCTION_KG,
    SOURCE_FILE,
    SOURCE_MONTH
FROM raw_client_purchases;

CREATE OR REPLACE VIEW v_gondal_channel_summary AS
SELECT
    market_channel,
    benchmark_market,
    COUNT(*) AS total_rows,
    ROUND(AVG(RATE), 2) AS avg_rate
FROM v_gondal_yard_gate_split
GROUP BY market_channel, benchmark_market
ORDER BY total_rows DESC;
