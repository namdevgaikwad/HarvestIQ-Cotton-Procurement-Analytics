-- =========================================================================
-- HarvestIQ Week 2 Task 2: Row Status Reconciliation (DuckDB)
-- Source: data/raw/raw_client_purchases.csv (4,235 expected rows)
-- Rules aligned with scripts/build_procurement_base.py
-- =========================================================================

-- 1. Load Namdev's consolidated raw dataset into DuckDB
CREATE OR REPLACE TABLE raw_client_purchases AS
SELECT
    ROW_NUMBER() OVER () AS raw_row_id,
    *
FROM read_csv_auto('data/raw/raw_client_purchases.csv', header=True);

-- 2. Add status & correction_note columns defaulting to blank ('')
ALTER TABLE raw_client_purchases
ADD COLUMN IF NOT EXISTS row_status VARCHAR DEFAULT '';

ALTER TABLE raw_client_purchases
ADD COLUMN IF NOT EXISTS correction_note VARCHAR DEFAULT '';

-- 3. START CHECK: Confirm every row starts as blank ('') and equals total
SELECT
    COALESCE(NULLIF(row_status, ''), 'blank') AS status,
    COUNT(*) AS row_count
FROM raw_client_purchases
GROUP BY 1
UNION ALL
SELECT 'TOTAL', COUNT(*) FROM raw_client_purchases;

-- 4. Create the set_aside_rows audit table
CREATE OR REPLACE TABLE set_aside_rows (
    raw_row_id        BIGINT,
    source_file       VARCHAR,
    source_month      VARCHAR,
    txn_type          VARCHAR,
    set_aside_reason  VARCHAR NOT NULL,
    flagged_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Label SET ASIDE rows (365 non-procurement rows excluded from procurement_base)
UPDATE raw_client_purchases
SET row_status = 'set aside'
WHERE row_status = ''
  AND (
      TYPE IS NULL
      OR TRIM(CAST(TYPE AS VARCHAR)) NOT IN ('Kapas Kharidi', 'Purchase', 'PUR')
  );

-- Log every set-aside row with its written reason
INSERT INTO set_aside_rows (raw_row_id, source_file, source_month, txn_type, set_aside_reason)
SELECT
    raw_row_id,
    SOURCE_FILE,
    SOURCE_MONTH,
    TRIM(CAST(TYPE AS VARCHAR)),
    CASE
        WHEN TYPE IS NULL OR TRIM(CAST(TYPE AS VARCHAR)) = '' THEN 'Missing transaction TYPE; excluded from procurement base'
        ELSE 'Non-procurement transaction TYPE (' || TRIM(CAST(TYPE AS VARCHAR)) || '); excluded from procurement base'
    END
FROM raw_client_purchases
WHERE row_status = 'set aside';

-- 6. Label LOADED WITH CORRECTION rows
--    (Unit converted from Kg/Man to Qtl, or rate < 3000 multiplied by 5 from Per Man to Per Qtl)
UPDATE raw_client_purchases
SET
    row_status = 'loaded with correction',
    correction_note = TRIM(
        CONCAT_WS('; ',
            CASE WHEN TRIM(CAST(UNIT AS VARCHAR)) IN ('Kg', 'Man')
                 THEN 'Converted UNIT from ' || TRIM(CAST(UNIT AS VARCHAR)) || ' to Qtl' END,
            CASE WHEN TRY_CAST(RATE AS DOUBLE) < 3000
                 THEN 'Converted RATE from Per Man to Per Qtl (x5)' END,
            CASE WHEN TRIM(CAST(UNIT AS VARCHAR)) IS NOT NULL AND TRIM(CAST(UNIT AS VARCHAR)) NOT IN ('Kg', 'Man', 'Qtl')
                 THEN 'Flagged invalid UNIT: ' || TRIM(CAST(UNIT AS VARCHAR)) END,
            CASE WHEN TRY_CAST(QTY AS DOUBLE) IS NULL THEN 'Flagged missing/invalid QTY' END,
            CASE WHEN TRY_CAST(RATE AS DOUBLE) IS NULL THEN 'Flagged missing/invalid RATE' END
        )
    )
WHERE row_status = ''
  AND (
      TRIM(CAST(UNIT AS VARCHAR)) != 'Qtl'
      OR UNIT IS NULL
      OR TRY_CAST(RATE AS DOUBLE) < 3000
      OR TRY_CAST(QTY AS DOUBLE) IS NULL
      OR TRY_CAST(RATE AS DOUBLE) IS NULL
  );

-- 7. Label all remaining clean procurement rows as LOADED
UPDATE raw_client_purchases
SET row_status = 'loaded'
WHERE row_status = '';

-- 8. FINAL RECONCILIATION CHECK
--    Must show 0 blanks and: loaded + loaded with correction + set aside = 4,235
SELECT
    CASE
        WHEN row_status = '' OR row_status IS NULL THEN 'BLANK (ERROR)'
        ELSE row_status
    END AS status,
    COUNT(*) AS row_count
FROM raw_client_purchases
GROUP BY 1
UNION ALL
SELECT 'TOTAL_RAW_ROWS', COUNT(*) FROM raw_client_purchases
UNION ALL
SELECT 'SET_ASIDE_TABLE_COUNT', COUNT(*) FROM set_aside_rows;