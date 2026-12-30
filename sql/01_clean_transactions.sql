-- ============================================================
-- HarvestIQ | Week 3 - Task 1: Clean Transactions
-- Purpose: Load, profile, clean and validate procurement data.
-- Source: data/analytical/procurement_base.csv
-- Database: DuckDB
-- ============================================================
-- 1. LOAD SOURCE DATA
CREATE OR REPLACE TABLE source_procurement AS
SELECT *
FROM read_csv_auto(
        'data/analytical/procurement_base.csv',
        header = TRUE
    );
-- 2. BASIC DATA PROFILE
-- Record count and unique transactions
SELECT COUNT(*) AS total_records,
    COUNT(DISTINCT TXN_NO) AS unique_transactions
FROM source_procurement;
-- Transaction types and existing duplicate flags
SELECT TYPE,
    FLAG_DUPLICATE_TXN_NO,
    COUNT(*) AS record_count
FROM source_procurement
GROUP BY TYPE,
    FLAG_DUPLICATE_TXN_NO
ORDER BY TYPE,
    FLAG_DUPLICATE_TXN_NO;
-- 3. DATA QUALITY VALIDATION
SELECT COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE PARTY_CODE IS NULL
            OR TRIM(CAST(PARTY_CODE AS VARCHAR)) = ''
    ) AS missing_party_code,
    COUNT(*) FILTER (
        WHERE MARKET IS NULL
            OR TRIM(CAST(MARKET AS VARCHAR)) = ''
    ) AS missing_market,
    COUNT(*) FILTER (
        WHERE PAY_DATE IS NULL
    ) AS missing_payment_date,
    COUNT(*) FILTER (
        WHERE MOISTURE IS NULL
    ) AS missing_moisture,
    COUNT(*) FILTER (
        WHERE DEDUCTION_KG IS NULL
            OR TRIM(CAST(DEDUCTION_KG AS VARCHAR)) = ''
    ) AS missing_deduction,
    COUNT(*) FILTER (
        WHERE QTY IS NULL
            OR QTY <= 0
    ) AS invalid_quantity,
    COUNT(*) FILTER (
        WHERE RATE IS NULL
            OR RATE <= 0
    ) AS invalid_rate,
    COUNT(*) FILTER (
        WHERE TXN_DATE IS NULL
    ) AS missing_transaction_date,
    COUNT(*) FILTER (
        WHERE PAY_DATE IS NOT NULL
            AND TXN_DATE IS NOT NULL
            AND PAY_DATE < TXN_DATE
    ) AS payment_before_transaction,
    COUNT(*) FILTER (
        WHERE FLAG_PLACEHOLDER_PARTY = TRUE
    ) AS placeholder_party_records
FROM source_procurement;
-- 4. DUPLICATE TRANSACTION ANALYSIS
SELECT COUNT(*) AS duplicate_groups,
    SUM(occurrence_count) AS duplicate_records
FROM (
        SELECT TXN_NO,
            COUNT(*) AS occurrence_count
        FROM source_procurement
        GROUP BY TXN_NO
        HAVING COUNT(*) > 1
    );
-- 5. INSPECT DUPLICATE TRANSACTION DETAILS
SELECT TXN_NO,
    TXN_DATE,
    TYPE,
    PARTY_CODE,
    QTY,
    UNIT,
    RATE,
    AMOUNT,
    SOURCE_FILE,
    SOURCE_MONTH
FROM source_procurement
WHERE TXN_NO IN (
        SELECT TXN_NO
        FROM source_procurement
        GROUP BY TXN_NO
        HAVING COUNT(*) > 1
    )
ORDER BY TXN_NO,
    SOURCE_FILE;
-- 6. CREATE CLEANED PROCUREMENT TABLE
-- Standardize blank PARTY_CODE and MARKET values.
-- Preserve all records and original transaction information.
CREATE OR REPLACE TABLE cleaned_procurement AS
SELECT * REPLACE (
        NULLIF(TRIM(CAST(PARTY_CODE AS VARCHAR)), '') AS PARTY_CODE,
        NULLIF(TRIM(CAST(MARKET AS VARCHAR)), '') AS MARKET
    )
FROM source_procurement;
-- 7. FINAL CLEANED DATA VALIDATION
SELECT COUNT(*) AS total_records,
    COUNT(DISTINCT TXN_NO) AS unique_transactions,
    COUNT(*) FILTER (
        WHERE PARTY_CODE IS NULL
    ) AS missing_party_code,
    COUNT(*) FILTER (
        WHERE MARKET IS NULL
    ) AS missing_market,
    COUNT(*) FILTER (
        WHERE FLAG_DUPLICATE_TXN_NO = TRUE
    ) AS duplicate_flagged_records
FROM cleaned_procurement;