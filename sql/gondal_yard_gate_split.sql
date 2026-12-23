-- Split Gondal yard vs. Factory gate purchases and compare against Gondal APMC benchmarks.
-- Business rule requested by Hetal Patel (Saurashtra Cotton Ginning).

CREATE OR REPLACE VIEW v_gondal_yard_gate_split AS
SELECT
    raw_row_id,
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
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) IN ('gondal yard', 'factory gate', 'gondal')
            THEN 'Gondal APMC'
        WHEN LOWER(TRIM(COALESCE(MARKET, ''))) LIKE '%rajkot%'
            THEN 'Rajkot APMC'
        ELSE NULL
    END AS benchmark_market,
    MOISTURE,
    DEDUCTION_KG,
    row_status,
    SOURCE_FILE,
    SOURCE_MONTH
FROM raw_client_purchases;

CREATE OR REPLACE VIEW v_gondal_channel_summary AS
SELECT
    market_channel,
    benchmark_market,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN row_status = 'loaded' THEN 1 ELSE 0 END) AS loaded_rows,
    SUM(CASE WHEN row_status = 'loaded with correction' THEN 1 ELSE 0 END) AS corrected_rows,
    SUM(CASE WHEN row_status = 'set aside' THEN 1 ELSE 0 END) AS set_aside_rows,
    ROUND(AVG(RATE), 2) AS avg_rate
FROM v_gondal_yard_gate_split
GROUP BY market_channel, benchmark_market
ORDER BY total_rows DESC;
