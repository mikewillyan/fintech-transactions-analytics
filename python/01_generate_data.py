"""
01_generate_data.py
-------------------
Generates a realistic, multi-table Private Banking / FinTech dataset with:
- Relational Star Schema dimensions (advisors, clients, products)
- 50,000+ transactional records across 2025 with business seasonality & peak hours
- Controlled data quality issues (duplicates, nulls, casing, negative errors)
- Injected anomaly patterns (structuring/smurfing, off-hour spikes, commission leakage)
"""

from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

RANDOM_SEED = 42
rng = np.random.default_rng(RANDOM_SEED)

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_advisors(n_advisors: int = 35) -> pd.DataFrame:
    """Create 35 advisors distributed across 7 management areas."""
    management_areas = [
        "Wealth Core",
        "Corporate FX",
        "Digital Private",
        "Iberia Desk",
        "LATAM Desk",
        "Institutional",
        "Advisory Plus",
    ]
    regions = ["Porto", "Lisbon", "Madrid", "São Paulo", "Remote"]
    seniorities = ["Junior", "Mid", "Senior", "Principal"]
    first_names = [
        "Ana", "João", "Mariana", "Pedro", "Beatriz", "Tiago", "Sofia",
        "Lucas", "Inês", "Rafael", "Camila", "Diogo", "Carolina", "Gabriel",
        "Laura", "Bruno", "Helena", "Miguel",
    ]
    last_names = [
        "Silva", "Santos", "Ferreira", "Oliveira", "Costa", "Rodrigues",
        "Martins", "Almeida", "Pereira", "Sousa", "Carvalho", "Mendes",
    ]

    rows = []
    start_date = datetime(2018, 1, 1)
    for i in range(1, n_advisors + 1):
        name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
        area = management_areas[(i - 1) % len(management_areas)]
        region = rng.choice(regions, p=[0.28, 0.28, 0.14, 0.20, 0.10])
        seniority = rng.choice(seniorities, p=[0.15, 0.35, 0.35, 0.15])
        hire_date = (start_date + timedelta(days=int(rng.integers(0, 2300)))).strftime("%Y-%m-%d")
        rows.append(
            {
                "advisor_id": f"ADV-{i:03d}",
                "advisor_name": name,
                "management_area": area,
                "region": region,
                "seniority": seniority,
                "hire_date": hire_date,
            }
        )
    return pd.DataFrame(rows)


def generate_clients(advisors_df: pd.DataFrame, n_clients: int = 800) -> pd.DataFrame:
    """Create 800 clients across Private, Affluent, and Corporate segments."""
    segments = ["Private", "Affluent", "Corporate"]
    countries = ["PT", "BR", "ES", "UK"]
    risk_profiles = ["Conservative", "Moderate", "Aggressive"]
    prefixes = ["Group", "Holdings", "Capital", "Ventures", "Investments", "Partners"]
    first_names = [
        "André", "Cláudia", "Henrique", "Patrícia", "Duarte", "Matilde",
        "Eduardo", "Renata", "Vasco", "Daniela", "Rodrigo", "Marta",
    ]
    last_names = [
        "Nogueira", "Ribeiro", "Teixeira", "Moreira", "Fonseca", "Pinto",
        "Barbosa", "Monteiro", "Cardoso", "Correia",
    ]

    advisor_ids = advisors_df["advisor_id"].tolist()
    rows = []
    start_date = datetime(2019, 1, 1)
    for i in range(1, n_clients + 1):
        segment = rng.choice(segments, p=[0.35, 0.45, 0.20])
        if segment == "Corporate":
            name = f"{rng.choice(last_names)} {rng.choice(prefixes)}"
        else:
            name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
        country = rng.choice(countries, p=[0.42, 0.33, 0.15, 0.10])
        risk = rng.choice(risk_profiles, p=[0.30, 0.45, 0.25])
        onboard = (start_date + timedelta(days=int(rng.integers(0, 2100)))).strftime("%Y-%m-%d")
        rows.append(
            {
                "client_id": f"CLT-{i:04d}",
                "client_name": name,
                "segment": segment,
                "country": country,
                "advisor_id": rng.choice(advisor_ids),
                "onboarding_date": onboard,
                "risk_profile": risk,
            }
        )
    return pd.DataFrame(rows)


def generate_products() -> pd.DataFrame:
    """Create 10 realistic financial products with standard commission rates."""
    products = [
        ("PRD-01", "Spot FX Transfer", "FX Transfer", 0.0035),
        ("PRD-02", "Forward FX Hedge", "FX Transfer", 0.0055),
        ("PRD-03", "EU Equity Execution", "Equity Trade", 0.0040),
        ("PRD-04", "US Equity Execution", "Equity Trade", 0.0045),
        ("PRD-05", "Euro Sovereign Bond", "Fixed Income", 0.0025),
        ("PRD-06", "Corporate Credit Note", "Fixed Income", 0.0050),
        ("PRD-07", "Institutional BTC Custody", "Crypto Custody", 0.0095),
        ("PRD-08", "Multi-Asset Crypto Basket", "Crypto Custody", 0.0120),
        ("PRD-09", "Discretionary Portfolio Mandate", "Wealth Advisory", 0.0110),
        ("PRD-10", "Cross-Border Tax & Estate Plan", "Wealth Advisory", 0.0140),
    ]
    return pd.DataFrame(
        products,
        columns=["product_id", "product_name", "category", "base_commission_rate"],
    )


def _sample_timestamps(n: int) -> list[datetime]:
    """Sample timestamps across 2025 with monthly seasonality and business peak hours."""
    month_weights = np.array([0.075, 0.070, 0.088, 0.078, 0.080, 0.092, 0.076, 0.068, 0.085, 0.090, 0.098, 0.100])
    month_weights /= month_weights.sum()

    hour_weights = np.array([
        0.004, 0.003, 0.003, 0.003, 0.005, 0.010,  # 00-05
        0.020, 0.045, 0.075, 0.115, 0.125, 0.105,  # 06-11 (peak 09-11)
        0.065, 0.075, 0.105, 0.110, 0.085, 0.025,  # 12-17 (peak 14-16)
        0.010, 0.005, 0.003, 0.002, 0.002, 0.002,  # 18-23
    ])
    hour_weights /= hour_weights.sum()

    months = rng.choice(np.arange(1, 13), size=n, p=month_weights)
    hours = rng.choice(np.arange(0, 24), size=n, p=hour_weights)
    minutes = rng.integers(0, 60, size=n)
    seconds = rng.integers(0, 60, size=n)

    days_in_month = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
    timestamps = []
    for m, h, mi, s in zip(months, hours, minutes, seconds):
        d = int(rng.integers(1, days_in_month[int(m)] + 1))
        timestamps.append(datetime(2025, int(m), d, int(h), int(mi), int(s)))
    return timestamps


def generate_transactions(
    clients_df: pd.DataFrame,
    products_df: pd.DataFrame,
    n_base: int = 49500,
) -> pd.DataFrame:
    """Generate realistic transactions with Pareto client activity, dirty data, and anomalies."""
    # Pareto weights so top ~20% clients generate ~70% of volume
    n_clients = len(clients_df)
    pareto_raw = rng.pareto(a=1.5, size=n_clients) + 0.2
    client_probs = pareto_raw / pareto_raw.sum()

    chosen_client_idx = rng.choice(n_clients, size=n_base, p=client_probs)
    chosen_clients = clients_df.iloc[chosen_client_idx].reset_index(drop=True)

    chosen_prod_idx = rng.choice(len(products_df), size=n_base, p=[0.18, 0.08, 0.16, 0.14, 0.10, 0.08, 0.06, 0.04, 0.10, 0.06])
    chosen_prods = products_df.iloc[chosen_prod_idx].reset_index(drop=True)

    timestamps = _sample_timestamps(n_base)
    channels = rng.choice(["Web Portal", "Mobile App", "Private Desk", "API"], size=n_base, p=[0.38, 0.27, 0.23, 0.12])
    currencies = rng.choice(["EUR", "USD", "BRL", "GBP"], size=n_base, p=[0.55, 0.22, 0.15, 0.08])

    fx_base = {"EUR": 1.0000, "USD": 0.9200, "BRL": 0.1720, "GBP": 1.1700}
    fx_rates = np.array([fx_base[c] * rng.normal(1.0, 0.012) for c in currencies]).round(4)

    # Ticket size depends on client segment
    seg_scale = chosen_clients["segment"].map({"Affluent": 7.4, "Private": 8.9, "Corporate": 9.5}).to_numpy()
    amount_eur = np.exp(rng.normal(loc=seg_scale, scale=0.85)).round(2)
    amount_local = (amount_eur / fx_rates).round(2)

    # Commission with slight realistic negotiation variance (+/- 8%)
    base_rates = chosen_prods["base_commission_rate"].to_numpy()
    commission_eur = (amount_eur * base_rates * rng.normal(1.0, 0.08, size=n_base)).round(2)

    statuses = rng.choice(["Completed", "Pending", "Reversed", "Failed"], size=n_base, p=[0.91, 0.04, 0.03, 0.02])

    df = pd.DataFrame(
        {
            "transaction_id": [f"TXN-{i:06d}" for i in range(1, n_base + 1)],
            "transaction_timestamp": [ts.strftime("%Y-%m-%d %H:%M:%S") for ts in timestamps],
            "client_id": chosen_clients["client_id"].to_numpy(),
            "advisor_id": chosen_clients["advisor_id"].to_numpy(),
            "product_id": chosen_prods["product_id"].to_numpy(),
            "channel": channels,
            "currency": currencies,
            "amount_local": amount_local,
            "fx_rate_to_eur": fx_rates,
            "amount_eur": amount_eur,
            "commission_eur": commission_eur,
            "status": statuses,
        }
    )

    # --- Inject realistic business anomalies ---
    next_id = n_base + 1
    anomaly_rows = []

    # 1. Structuring / Smurfing bursts (8 clients x 6 txns just under 10,000 EUR within 45 mins)
    struct_clients = clients_df.sample(8, random_state=RANDOM_SEED)
    for _, cl in struct_clients.iterrows():
        base_ts = datetime(2025, int(rng.integers(2, 12)), int(rng.integers(1, 28)), int(rng.integers(10, 17)), 0, 0)
        for k in range(6):
            amt_eur = round(float(rng.uniform(9250, 9940)), 2)
            anomaly_rows.append(
                {
                    "transaction_id": f"TXN-{next_id:06d}",
                    "transaction_timestamp": (base_ts + timedelta(minutes=k * 6)).strftime("%Y-%m-%d %H:%M:%S"),
                    "client_id": cl["client_id"],
                    "advisor_id": cl["advisor_id"],
                    "product_id": "PRD-01",
                    "channel": "API",
                    "currency": "EUR",
                    "amount_local": amt_eur,
                    "fx_rate_to_eur": 1.0,
                    "amount_eur": amt_eur,
                    "commission_eur": round(amt_eur * 0.0035, 2),
                    "status": "Completed",
                }
            )
            next_id += 1

    # 2. Off-hour high-value spikes (35 txns between 01:00 and 04:59 UTC)
    off_clients = clients_df.sample(35, replace=True, random_state=RANDOM_SEED + 1)
    for _, cl in off_clients.iterrows():
        ts = datetime(2025, int(rng.integers(1, 13)), int(rng.integers(1, 28)), int(rng.integers(1, 5)), int(rng.integers(0, 60)), 0)
        amt_eur = round(float(rng.uniform(55000, 185000)), 2)
        anomaly_rows.append(
            {
                "transaction_id": f"TXN-{next_id:06d}",
                "transaction_timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "client_id": cl["client_id"],
                "advisor_id": cl["advisor_id"],
                "product_id": "PRD-07",
                "channel": "Private Desk",
                "currency": "EUR",
                "amount_local": amt_eur,
                "fx_rate_to_eur": 1.0,
                "amount_eur": amt_eur,
                "commission_eur": round(amt_eur * 0.0095, 2),
                "status": "Completed",
            }
        )
        next_id += 1

    # 3. Commission leakage / fee anomalies (40 txns with abnormal commission rate)
    leak_idx = rng.choice(len(df), size=40, replace=False)
    for idx in leak_idx[:25]:
        df.loc[idx, "commission_eur"] = round(float(df.loc[idx, "amount_eur"]) * 0.0001, 2)  # severe undercharge
    for idx in leak_idx[25:]:
        df.loc[idx, "commission_eur"] = round(float(df.loc[idx, "amount_eur"]) * 0.0450, 2)  # extreme overcharge

    df = pd.concat([df, pd.DataFrame(anomaly_rows)], ignore_index=True)

    # --- Inject controlled dirty data for ETL cleaning demonstration ---
    # a) Missing amount_eur (~1.5% -> recoverable via amount_local * fx_rate_to_eur)
    null_amt_idx = rng.choice(len(df), size=int(len(df) * 0.015), replace=False)
    df.loc[null_amt_idx, "amount_eur"] = np.nan

    # b) Missing channel (~1.0%)
    null_ch_idx = rng.choice(len(df), size=int(len(df) * 0.010), replace=False)
    df.loc[null_ch_idx, "channel"] = np.nan

    # c) Inconsistent casing & whitespace in currency and status (~2%)
    dirty_str_idx = rng.choice(len(df), size=int(len(df) * 0.020), replace=False)
    df.loc[dirty_str_idx[: len(dirty_str_idx) // 2], "currency"] = (
        df.loc[dirty_str_idx[: len(dirty_str_idx) // 2], "currency"].str.lower() + " "
    )
    df.loc[dirty_str_idx[len(dirty_str_idx) // 2 :], "status"] = (
        df.loc[dirty_str_idx[len(dirty_str_idx) // 2 :], "status"].str.upper()
    )

    # d) Negative amount_local data-entry errors (45 rows)
    neg_idx = rng.choice(len(df), size=45, replace=False)
    df.loc[neg_idx, "amount_local"] = -df.loc[neg_idx, "amount_local"].abs()
    df.loc[neg_idx, "amount_eur"] = -df.loc[neg_idx, "amount_eur"].abs()

    # e) Exact duplicate rows (~1.5%)
    dup_sample = df.sample(frac=0.015, random_state=RANDOM_SEED)
    df = pd.concat([df, dup_sample], ignore_index=True)

    # Shuffle rows to simulate raw ingestion order
    df = df.sample(frac=1.0, random_state=RANDOM_SEED).reset_index(drop=True)
    return df


def main() -> None:
    advisors = generate_advisors()
    clients = generate_clients(advisors)
    products = generate_products()
    transactions_raw = generate_transactions(clients, products)

    advisors.to_csv(RAW_DIR / "dim_advisors.csv", index=False)
    clients.to_csv(RAW_DIR / "dim_clients.csv", index=False)
    products.to_csv(RAW_DIR / "dim_products.csv", index=False)
    transactions_raw.to_csv(RAW_DIR / "fact_transactions_raw.csv", index=False)

    print(f"Generated dim_advisors: {len(advisors)} rows")
    print(f"Generated dim_clients: {len(clients)} rows")
    print(f"Generated dim_products: {len(products)} rows")
    print(f"Generated fact_transactions_raw: {len(transactions_raw)} rows")


if __name__ == "__main__":
    main()
