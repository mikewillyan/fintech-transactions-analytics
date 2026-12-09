"""
02_anomaly_detection.py
-----------------------
Identifies financial & operational anomalies on cleaned transactions:
1. Structuring / Smurfing (>= 4 txns between 9,000-10,000 EUR within 60 mins)
2. Off-hour high-value spikes (>= 50,000 EUR between 01:00-04:59 UTC)
3. Commission rate anomalies (effective rate deviating strongly from base rate)
"""

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"


def detect_anomalies(df: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    completed = df[df["status"] == "Completed"].copy()
    completed["transaction_timestamp"] = pd.to_datetime(completed["transaction_timestamp"])
    completed = completed.merge(
        products[["product_id", "category", "base_commission_rate"]],
        on="product_id",
        how="left",
    )

    flags = []

    # 1. Structuring / Smurfing detection (60-min rolling window)
    near_threshold = completed[
        (completed["amount_eur"] >= 9000) & (completed["amount_eur"] < 10000)
    ].sort_values(["client_id", "transaction_timestamp"])

    structuring_ids = set()
    for _, grp in near_threshold.groupby("client_id"):
        if len(grp) < 4:
            continue
        times = grp["transaction_timestamp"].to_numpy()
        ids = grp["transaction_id"].to_numpy()
        for i in range(len(times)):
            window_end = times[i] + np.timedelta64(60, "m")
            in_win = (times >= times[i]) & (times <= window_end)
            if in_win.sum() >= 4:
                structuring_ids.update(ids[in_win])

    for tid in structuring_ids:
        flags.append((tid, "Structuring / Smurfing"))

    # 2. Off-hour high-value spikes (01:00-04:59 UTC, >= 50,000 EUR)
    off_hour_mask = (completed["txn_hour"].between(1, 4)) & (completed["amount_eur"] >= 50000)
    for tid in completed.loc[off_hour_mask, "transaction_id"]:
        flags.append((tid, "Off-Hour High-Value Spike"))

    # 3. Commission leakage / fee outlier
    completed["effective_rate"] = completed["commission_eur"] / completed["amount_eur"]
    completed["rate_ratio"] = completed["effective_rate"] / completed["base_commission_rate"]
    comm_outlier_mask = (completed["rate_ratio"] < 0.25) | (completed["rate_ratio"] > 2.5)
    for tid in completed.loc[comm_outlier_mask, "transaction_id"]:
        flags.append((tid, "Commission Rate Outlier"))

    flags_df = pd.DataFrame(flags, columns=["transaction_id", "anomaly_type"]).drop_duplicates()
    return completed.merge(flags_df, on="transaction_id", how="inner")


def main() -> None:
    df = pd.read_csv(PROC_DIR / "fact_transactions_clean.csv")
    products = pd.read_csv(PROC_DIR / "dim_products.csv")

    anomalies = detect_anomalies(df, products)
    anomalies.to_csv(PROC_DIR / "fact_anomalies.csv", index=False)

    completed = df[df["status"] == "Completed"]
    print("=== ANOMALY & EXECUTIVE METRICS SUMMARY ===")
    print(f"Completed transactions: {len(completed):,}")
    print(f"Net Volume (EUR):       €{completed['amount_eur'].sum():,.2f}")
    print(f"Commission Rev (EUR):   €{completed['commission_eur'].sum():,.2f}")
    print(f"Average Ticket (EUR):   €{completed['amount_eur'].mean():,.2f}")
    print(f"Flagged Anomalies:      {len(anomalies):,}")
    print(anomalies["anomaly_type"].value_counts().to_string())


if __name__ == "__main__":
    main()
