"""Run all FinTech SQL KPIs and analytical views locally against processed CSVs using DuckDB."""

from pathlib import Path
import duckdb

ROOT_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT_DIR / "data" / "processed"
SQL_DIR = ROOT_DIR / "sql"

TABLE_MAP = {
    "fact_transactions": "fact_transactions_clean.csv",
    "fact_anomalies": "fact_anomalies.csv",
    "dim_clients": "dim_clients.csv",
    "dim_advisors": "dim_advisors.csv",
    "dim_products": "dim_products.csv",
}


def load_tables(con: duckdb.DuckDBPyConnection) -> None:
    for table, filename in TABLE_MAP.items():
        csv_path = (PROC_DIR / filename).as_posix()
        con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv_auto('{csv_path}');")
        count = con.execute(f"SELECT COUNT(*) FROM {table};").fetchone()[0]
        print(f"Loaded {table:<18} -> {count:,} rows")


def run_sql_file(con: duckdb.DuckDBPyConnection, sql_file: Path) -> None:
    print(f"\n=== Running {sql_file.name} ===")
    statements = [s.strip() for s in sql_file.read_text(encoding="utf-8").split(";") if s.strip()]
    for idx, stmt in enumerate(statements, start=1):
        cur = con.execute(stmt)
        if cur.description is not None:
            df = cur.fetchdf()
            print(f"-- Statement {idx}: {len(df)} rows --")
            print(df.head(10).to_string(index=False))


def main() -> None:
    con = duckdb.connect(":memory:")
    load_tables(con)

    run_sql_file(con, SQL_DIR / "01_business_kpis.sql")
    run_sql_file(con, SQL_DIR / "02_analytical_views.sql")

    print("\n=== Anomaly Rules Check (SQL View vs Python Output) ===")
    sql_counts = con.execute(
        "SELECT sql_rule_flag, COUNT(*) AS alerts FROM vw_compliance_anomaly_alerts GROUP BY 1 ORDER BY 2 DESC;"
    ).fetchdf()
    print(sql_counts.to_string(index=False))


if __name__ == "__main__":
    main()
