from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "harvestiq.duckdb"
SQL_PATH = ROOT / "sql" / "row_status_reconciliation.sql"


def main():
    if not (ROOT / "data" / "raw" / "raw_client_purchases.csv").exists():
        raise FileNotFoundError(
            "Missing data/raw/raw_client_purchases.csv — please extract Namdev's zip into data/raw/."
        )

    con = duckdb.connect(str(DB_PATH))
    sql_script = SQL_PATH.read_text(encoding="utf-8")

    # Execute the full SQL script directly (safe with semicolons inside quotes)
    con.execute(sql_script)

    # Print the final reconciliation summary
    print("\n--- Final Row Status Reconciliation ---")
    summary = con.execute("""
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
    """).df()
    print(summary.to_string(index=False))

    con.close()
    print(f"\nDone! DuckDB saved to {DB_PATH}")


if __name__ == "__main__":
    main()
