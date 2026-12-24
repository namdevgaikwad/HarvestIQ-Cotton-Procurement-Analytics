"""Execute sql/gondal_yard_gate_split.sql and verify against existing market_benchmarks.csv."""

from pathlib import Path
import duckdb

DB_PATH = Path("data/harvestiq.duckdb")
SQL_PATH = Path("sql/gondal_yard_gate_split.sql")
BENCHMARKS_CSV = Path("data/analytical/market_benchmarks.csv")


def main() -> None:
    sql_text = SQL_PATH.read_text(encoding="utf-8")
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute(sql_text)

        # Print channel summary from raw_client_purchases
        print("=== Channel Summary (v_gondal_channel_summary) ===")
        rows = con.execute("SELECT * FROM v_gondal_channel_summary").fetchall()
        cols = [desc[0] for desc in con.description]
        print(" | ".join(cols))
        print("-" * 70)
        for row in rows:
            print(" | ".join(str(v) for v in row))

        # Reuse existing market_benchmarks.csv without modifying any tables
        if BENCHMARKS_CSV.exists():
            print("\n=== Benchmark Integration Check (market_benchmarks.csv) ===")
            bench_sql = f"""
                SELECT
                    s.market_channel,
                    s.benchmark_market,
                    COUNT(*) AS matched_benchmark_rows
                FROM v_gondal_yard_gate_split s
                INNER JOIN read_csv_auto('{BENCHMARKS_CSV.as_posix()}') b
                    ON s.benchmark_market = b.MARKET
                   AND s.TXN_DATE = CAST(b.ARRIVAL_DATE AS VARCHAR)
                GROUP BY s.market_channel, s.benchmark_market
                ORDER BY matched_benchmark_rows DESC
            """
            b_rows = con.execute(bench_sql).fetchall()
            b_cols = [desc[0] for desc in con.description]
            print(" | ".join(b_cols))
            print("-" * 70)
            for row in b_rows:
                print(" | ".join(str(v) for v in row))
        else:
            print(f"\nNote: {BENCHMARKS_CSV} not found locally; skipped benchmark join check.")


if __name__ == "__main__":
    main()
