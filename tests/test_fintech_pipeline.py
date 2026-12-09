import importlib.util
from pathlib import Path
import duckdb
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
PY_DIR = ROOT_DIR / "python"
PROC_DIR = ROOT_DIR / "data" / "processed"
SQL_DIR = ROOT_DIR / "sql"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_detect_anomalies_rules_on_synthetic_data():
    mod = _load_module("anomaly_detection", PY_DIR / "02_anomaly_detection.py")

    products = pd.DataFrame(
        [
            {"product_id": "P1", "category": "FX Transfer", "base_commission_rate": 0.005},
        ]
    )
    txns = pd.DataFrame(
        [
            # 4 structuring txns in 40 mins (9,000 <= amount < 10,000)
            {"transaction_id": "T1", "transaction_timestamp": "2025-05-01 10:00:00", "client_id": "C1", "product_id": "P1", "txn_hour": 10, "amount_eur": 9500.0, "commission_eur": 47.5, "status": "Completed"},
            {"transaction_id": "T2", "transaction_timestamp": "2025-05-01 10:10:00", "client_id": "C1", "product_id": "P1", "txn_hour": 10, "amount_eur": 9600.0, "commission_eur": 48.0, "status": "Completed"},
            {"transaction_id": "T3", "transaction_timestamp": "2025-05-01 10:20:00", "client_id": "C1", "product_id": "P1", "txn_hour": 10, "amount_eur": 9700.0, "commission_eur": 48.5, "status": "Completed"},
            {"transaction_id": "T4", "transaction_timestamp": "2025-05-01 10:30:00", "client_id": "C1", "product_id": "P1", "txn_hour": 10, "amount_eur": 9800.0, "commission_eur": 49.0, "status": "Completed"},
            # Off-hour high-value spike (hour 2, amount >= 50,000)
            {"transaction_id": "T5", "transaction_timestamp": "2025-05-01 02:15:00", "client_id": "C2", "product_id": "P1", "txn_hour": 2, "amount_eur": 75000.0, "commission_eur": 375.0, "status": "Completed"},
            # Commission rate outlier (effective = 0.02 vs base 0.005 -> ratio 4.0 > 2.5)
            {"transaction_id": "T6", "transaction_timestamp": "2025-05-01 14:00:00", "client_id": "C3", "product_id": "P1", "txn_hour": 14, "amount_eur": 20000.0, "commission_eur": 400.0, "status": "Completed"},
            # Normal transaction
            {"transaction_id": "T7", "transaction_timestamp": "2025-05-01 15:00:00", "client_id": "C4", "product_id": "P1", "txn_hour": 15, "amount_eur": 5000.0, "commission_eur": 25.0, "status": "Completed"},
        ]
    )

    out = mod.detect_anomalies(txns, products)
    flagged = dict(zip(out["transaction_id"], out["anomaly_type"]))
    assert flagged["T1"] == "Structuring / Smurfing"
    assert flagged["T4"] == "Structuring / Smurfing"
    assert flagged["T5"] == "Off-Hour High-Value Spike"
    assert flagged["T6"] == "Commission Rate Outlier"
    assert "T7" not in flagged


def test_sql_anomaly_view_matches_python_output():
    con = duckdb.connect(":memory:")
    for table, csv_name in {
        "fact_transactions": "fact_transactions_clean.csv",
        "fact_anomalies": "fact_anomalies.csv",
        "dim_clients": "dim_clients.csv",
        "dim_advisors": "dim_advisors.csv",
        "dim_products": "dim_products.csv",
    }.items():
        con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv_auto('{(PROC_DIR / csv_name).as_posix()}');")

    for stmt in [s.strip() for s in (SQL_DIR / "02_analytical_views.sql").read_text(encoding="utf-8").split(";") if s.strip()]:
        con.execute(stmt)

    sql_counts = dict(
        con.execute("SELECT sql_rule_flag, COUNT(*) FROM vw_compliance_anomaly_alerts GROUP BY 1;").fetchall()
    )
    py_counts = dict(
        con.execute("SELECT anomaly_type, COUNT(*) FROM fact_anomalies GROUP BY 1;").fetchall()
    )
    assert sql_counts == py_counts
    assert sum(sql_counts.values()) == 121
