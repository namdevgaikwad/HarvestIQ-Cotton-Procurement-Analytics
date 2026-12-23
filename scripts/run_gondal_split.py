"""Execute sql/gondal_yard_gate_split.sql on data/harvestiq.duckdb and print summary."""

from pathlib import Path
import duckdb

DB_PATH = Path("data/harvestiq.duckdb")
SQL_PATH = Path("sql/gondal_yard_gate_split.sql")


def main() -> None:
    sql_text = SQL_PATH.read_text(encoding="utf-8")
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute(sql_text)
        rows = con.execute("SELECT * FROM v_gondal_channel_summary").fetchall()
        cols = [desc[0] for desc in con.description]

    print(" | ".join(cols))
    print("-" * 95)
    for row in rows:
        print(" | ".join(str(v) for v in row))


if __name__ == "__main__":
    main()
