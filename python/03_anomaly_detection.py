"""
03_anomaly_detection.py
-----------------------
Identifies financial & operational anomalies on cleaned transactions:
1. Structuring / Smurfing (>= 4 txns between 9,000-10,000 EUR within 60 mins)
2. Off-hour high-value spikes (>= 50,000 EUR between 01:00-04:59 UTC)
3. Commission rate anomalies (effective rate deviating strongly from base rate)

Also generates executive summary charts in assets/.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
ASSETS_DIR = BASE_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def detect_anomalies(df: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    completed = df[df["status"] == "Completed"].copy()
    completed["transaction_timestamp"] = pd.to_datetime(completed["transaction_timestamp"])
    completed = completed.merge(
        products[["product_id", "category", "base_commission_rate"]],
        on="product_id",
        how="left",
    )

    flags = []

    # 1. Structuring / Smurfing detection
    near_threshold = completed[
        (completed["amount_eur"] >= 9000) & (completed["amount_eur"] < 10000)
    ].sort_values(["client_id", "transaction_timestamp"])

    structuring_ids = set()
    for client_id, grp in near_threshold.groupby("client_id"):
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
    anomalies = completed.merge(flags_df, on="transaction_id", how="inner")
    return anomalies


def generate_charts(df: pd.DataFrame, anomalies: pd.DataFrame) -> None:
    completed = df[df["status"] == "Completed"].copy()
    completed["transaction_timestamp"] = pd.to_datetime(completed["transaction_timestamp"])
    completed["month"] = completed["transaction_timestamp"].dt.to_period("M").astype(str)

    # Chart 1: Monthly Commission Revenue & Volume
    monthly = (
        completed.groupby("month", as_index=False)
        .agg(volume_eur=("amount_eur", "sum"), commission_eur=("commission_eur", "sum"))
        .sort_values("month")
    )

    fig, ax1 = plt.subplots(figsize=(10, 5))
    bars = ax1.bar(monthly["month"], monthly["commission_eur"] / 1000, color="#1f4e79", alpha=0.85, label="Commission Revenue (€k)")
    ax1.set_ylabel("Commission Revenue (€ Thousands)", color="#1f4e79", fontweight="bold")
    ax1.tick_params(axis="x", rotation=45)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2 = ax1.twinx()
    ax2.plot(monthly["month"], monthly["volume_eur"] / 1e6, color="#d95f02", marker="o", linewidth=2.2, label="Transaction Volume (€M)")
    ax2.set_ylabel("Net Transaction Volume (€ Millions)", color="#d95f02", fontweight="bold")

    plt.title("2025 Monthly Commission Revenue & Transaction Volume", fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    plt.savefig(ASSETS_DIR / "monthly_revenue_and_volume.png", dpi=150)
    plt.close(fig)

    # Chart 2: Hourly Transaction Distribution (Peak-Hour) + Anomaly Breakdown
    hourly = completed.groupby("txn_hour", as_index=False).agg(txns=("transaction_id", "count"))
    colors = ["#d95f02" if h in [9, 10, 11, 14, 15, 16] else "#4c72b0" for h in hourly["txn_hour"]]

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12, 4.8))
    ax_l.bar(hourly["txn_hour"], hourly["txns"], color=colors)
    ax_l.set_title("Hourly Transaction Volume (Peak Hours in Orange)", fontsize=11, fontweight="bold")
    ax_l.set_xlabel("Hour of Day (UTC)")
    ax_l.set_ylabel("Completed Transactions")
    ax_l.set_xticks(range(0, 24, 2))
    ax_l.grid(axis="y", linestyle="--", alpha=0.4)

    anom_counts = anomalies["anomaly_type"].value_counts()
    ax_r.barh(anom_counts.index, anom_counts.values, color="#c0392b", alpha=0.88)
    ax_r.set_title("Detected Anomalies by Category", fontsize=11, fontweight="bold")
    ax_r.set_xlabel("Flagged Transactions")
    ax_r.grid(axis="x", linestyle="--", alpha=0.4)
    for i, v in enumerate(anom_counts.values):
        ax_r.text(v + 0.8, i, str(v), va="center", fontweight="bold")

    fig.tight_layout()
    plt.savefig(ASSETS_DIR / "peak_hour_and_anomalies.png", dpi=150)
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(PROC_DIR / "fact_transactions_clean.csv")
    products = pd.read_csv(PROC_DIR / "dim_products.csv")

    anomalies = detect_anomalies(df, products)
    anomalies.to_csv(PROC_DIR / "fact_anomalies.csv", index=False)

    generate_charts(df, anomalies)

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
