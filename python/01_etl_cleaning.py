"""
02_clean_and_etl.py
-------------------
Cleans raw transactional data, enforces data quality rules, quarantines invalid
records, and exports Star Schema-ready CSVs to data/processed/.
"""

from pathlib import Path
import shutil
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROC_DIR = BASE_DIR / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def run_etl() -> None:
    df = pd.read_csv(RAW_DIR / "fact_transactions_raw.csv")
    raw_count = len(df)

    # 1. Remove exact/ID duplicates
    df = df.drop_duplicates(subset=["transaction_id"], keep="first").copy()
    dedup_removed = raw_count - len(df)

    # 2. Standardize string formatting
    df["currency"] = df["currency"].astype(str).str.strip().str.upper()
    df["status"] = df["status"].astype(str).str.strip().str.title()
    df["channel"] = df["channel"].fillna("Unknown").astype(str).str.strip()

    # 3. Parse timestamp & derive time features
    df["transaction_timestamp"] = pd.to_datetime(df["transaction_timestamp"])
    df["txn_date"] = df["transaction_timestamp"].dt.date
    df["txn_hour"] = df["transaction_timestamp"].dt.hour
    df["is_peak_hour"] = df["txn_hour"].isin([9, 10, 11, 14, 15, 16])

    # 4. Recover missing amount_eur from amount_local * fx_rate_to_eur
    missing_eur_mask = df["amount_eur"].isna()
    recovered_eur_count = int(missing_eur_mask.sum())
    df.loc[missing_eur_mask, "amount_eur"] = (
        df.loc[missing_eur_mask, "amount_local"] * df.loc[missing_eur_mask, "fx_rate_to_eur"]
    ).round(2)

    # 5. Quarantine negative/zero amount errors
    invalid_mask = (df["amount_local"] <= 0) | (df["amount_eur"] <= 0)
    quarantined = df.loc[invalid_mask].copy()
    quarantined["quarantine_reason"] = "Non-positive transaction amount"
    clean_df = df.loc[~invalid_mask].copy()

    # Sort chronologically
    clean_df = clean_df.sort_values("transaction_timestamp").reset_index(drop=True)

    # Export processed tables
    clean_df.to_csv(PROC_DIR / "fact_transactions_clean.csv", index=False)
    quarantined.to_csv(PROC_DIR / "quarantined_transactions.csv", index=False)

    for dim_file in ["dim_advisors.csv", "dim_clients.csv", "dim_products.csv"]:
        shutil.copy2(RAW_DIR / dim_file, PROC_DIR / dim_file)

    print("=== ETL DATA QUALITY SUMMARY ===")
    print(f"Raw rows ingested:        {raw_count:,}")
    print(f"Duplicates removed:       {dedup_removed:,}")
    print(f"Recovered amount_eur:     {recovered_eur_count:,}")
    print(f"Quarantined invalid rows: {len(quarantined):,}")
    print(f"Clean rows exported:      {len(clean_df):,}")


if __name__ == "__main__":
    run_etl()
