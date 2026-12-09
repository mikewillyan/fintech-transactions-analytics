<div align="right">
  <strong>🇺🇸 English</strong> | <a href="./README.pt.md">🇧🇷🇵🇹 Português</a>
</div>

# Financial Transactions, Commissions & Anomaly Analytics

**End-to-End Private Banking & FinTech BI Solution** | `Python` • `SQL (Star Schema)` • `Power BI (.pbip / DAX / HTML Visuals / RLS)`

🔗 **[Open Live Interactive Power BI Dashboard](https://app.powerbi.com/view?r=eyJrIjoiMzEzNjJjNGMtZjViMS00MzIzLWE0YjctNDFkMTcwYjJmZDcwIiwidCI6Ijc2MjEwYjRkLTA3ODUtNDE2Mi05OWQ2LTFlMWFkNjFmZGNlMCJ9)**

---

## 1. Business Problem

Private Banking and FinTech leadership need continuous visibility into **transaction volume, commission revenue, operational peak hours, and compliance/fee anomalies** across multiple management areas and currencies. Relying on manual spreadsheets or flat CSV exports leads to delayed reporting, inconsistent FX conversions, and undetected revenue leakage or suspicious activity.

This project delivers a production-grade analytics workflow that:
1. Cleans and validates raw multi-currency transactional data (`EUR`, `USD`, `BRL`, `GBP`).
2. Models the data into a **Star Schema** across **7 management areas**, **35 advisors**, **800 clients**, and **10 financial products**.
3. Publishes an interactive **3-page Power BI executive report** (`.pbip` Git-friendly format, DAX, custom HTML/CSS visuals, and RLS) flagging **121 financial/operational anomalies**.

---

## 2. Executive Summary (2025)

| Metric | Value |
| :--- | :--- |
| **Completed Transactions** | `45,115` (`91.1%` settlement completion rate) |
| **Net Transaction Volume** | `€368,243,203.65` (`€368.2M`) |
| **Total Commission Revenue** | `€2,217,949.61` (`0.60%` effective fee rate) |
| **Average Ticket** | `€8,162.32` |
| **Flagged Anomalies** | `121` (`48` Structuring, `38` Off-Hour Spikes, `35` Commission Outliers) |

---

## 3. Step-by-Step Analysis, Insights & Recommended Actions

### Part A — Executive Revenue & Client Concentration

#### 1. Management Area Performance
![Commission Revenue by Management Area](./assets/charts/chart_01_area_ranking.png)
- **Finding:** *Wealth Core* (`€388k`, `17.5%`) and *Digital Private* (`€387k`, `17.4%`) lead across the 7 management areas, generating `34.9%` of total commission income.
- **Recommended Action:** Replicate the advisory playbook of *Wealth Core* and *Digital Private* across lower-performing desks (*Corporate FX* at `€230k` and *Advisory Plus* at `€269k`).

#### 2. Product Margin vs. Transaction Volume
![Commission Revenue by Product Category](./assets/charts/chart_02_product_mix.png)
- **Finding:** *Wealth Advisory* drives `31.8%` of total fees (`€705k` at `1.22%` effective rate) on just `15.7%` of volume, while *Crypto Custody* yields `1.04%` (`€414k`). High-volume *Equity Trade* and *FX Transfer* yield `0.42%`.
- **Recommended Action:** Expand *Wealth Advisory* cross-sell into *Corporate* and *Affluent* accounts that currently transact primarily in *FX Transfer* and *Equity Trade*.

#### 3. Seasonality & Q4 Momentum
![Monthly Commission Revenue Trend](./assets/charts/chart_03_monthly_trend.png)
- **Finding:** Commission revenue peaked in Q4 (`29.2%` of annual fees), with Nov–Dec generating `€449k` after an August seasonal dip (`€154k`).
- **Recommended Action:** Launch Q3 pre-positioning campaigns in August to smooth seasonal dips and prepare desk capacity ahead of Q4 inflows.

#### 4. Pareto Concentration (Top 10 Clients)
![Top 10 Clients by Commission Revenue](./assets/charts/chart_04_top10_clients.png)
- **Finding:** The **Top 10 clients generate `26.4%` of total commission revenue**, led by *Marta Teixeira* (`€148.5k`), with `8` of `10` accounts in the *Private* segment.
- **Recommended Action:** Implement dedicated relationship health tracking and churn-prevention alerts for Top 10 Private Banking accounts.

<details>
<summary>📷 View Full Page 1 — Executive Overview</summary>

![Power BI Page 1 Executive Overview](./assets/pbi_page1_executive_overview.png)

</details>

---

### Part B — Operational Capacity, Channels & Data Hygiene

#### 5. Execution Channel Mix & Attribution Gap
![Net Transaction Volume by Execution Channel](./assets/charts/chart_05_channel_mix.png)
- **Finding:** Digital channels (*Web Portal* `37.2%`, *Mobile App* `26.3%`, *API* `11.6%`) represent `75.2%` of volume (`€276.9M`), while `452` completed orders (`€3.9M` / `1.0%`) are tagged `Unknown`.
- **Recommended Action:** Enforce non-null `channel` validation at ingestion/API gateway level to eliminate the `€3.9M` attribution gap.

#### 6. Client Segments & Multi-Currency Exposure
![Segment Commission and Currency Mix](./assets/charts/chart_06_segment_currency.png)
- **Finding:** *Private* clients drive `54.9%` of fees (`€10.6k` avg ticket), while *Corporate* clients average `€19.5k` per ticket (`31.2%` of fees). `EUR` (`54.8%`) and `USD` (`22.3%`) dominate volume, with `BRL` (`14.9%`) and `GBP` (`8.0%`) adding FX exposure.
- **Recommended Action:** Tailor fee tiers and FX hedging bundles for *Corporate* accounts with high average tickets (`€19.5k`).

#### 7. Hourly Load & Operational Peak Windows
![Hourly Volume Distribution UTC](./assets/charts/chart_07_hourly_profile.png)
- **Finding:** `63.1%` of net volume (`€232.2M`) executes during `09:00–12:00` and `14:00–17:00 UTC`, peaking at `10:00 UTC` (`€45.3M`) during European market overlap.
- **Recommended Action:** Scale infrastructure auto-scaling and Private Desk staffing specifically for the `09:00–17:00 UTC` peak windows.

<details>
<summary>📷 View Full Page 2 — Operational & Channel Analytics</summary>

![Power BI Page 2 Operational and Channel Analytics](./assets/pbi_page2_operational_channel.png)

</details>

---

### Part C — Risk, Compliance & Settlement Monitoring

#### 8. Anomaly Detection Rules Breakdown
![Flagged Transactions by Detection Rule](./assets/charts/chart_08_anomaly_rules.png)
- **Finding:** `121` completed transactions (`0.27%`) were flagged across 3 rules: **Structuring / Smurfing** (`48` / `39.7%`), **Off-Hour High-Value Spikes** (`38` / `31.4%`), and **Commission Rate Outliers** (`35` / `28.9%`).
- **Recommended Action:**
  - *Structuring:* Add real-time velocity rules in API/Web channels for repeated `< €10k` splits within 60 minutes.
  - *Off-Hour Spikes:* Require step-up MFA for transfers `>= €50k` between `01:00–04:59 UTC`.
  - *Fee Outliers:* Audit manual fee-override permissions to prevent commission leakage.

#### 9. Settlement Health & Failed Orders
![Settlement Health Breakdown](./assets/charts/chart_09_settlement_health.png)
- **Finding:** `8.9%` of total orders (`4,423` of `49,538`) did not complete — `2,454` (`4.9%`) were *Reversed/Failed* and `1,969` (`4.0%`) remain *Pending*.
- **Recommended Action:** Investigate root causes of *Reversed/Failed* settlements by channel and currency to recover stalled transaction volume.

#### 10. Prioritized Compliance Review Queue
![Top Flagged Transactions Table](./assets/charts/chart_10_flagged_table.png)
- **Finding:** The top 8 highest-value alerts (`€155.9k` to `€183.8k`) are all *Off-Hour High-Value Spikes* in *Crypto Custody* executed via *Private Desk* between `01:00–04:00 UTC`.
- **Recommended Action:** Route `Crypto Custody` + `Private Desk` off-hour orders directly to automated pre-settlement compliance review.

<details>
<summary>📷 View Full Page 3 — Risk & Anomaly Monitoring</summary>

![Power BI Page 3 Risk and Anomaly Monitoring](./assets/pbi_page3_risk_anomaly.png)

</details>

---

## 4. Data Engineering, SQL & Python Highlights

### Python ETL & Anomaly Pipeline (`python/`)
Raw ingestion (`50,327` rows in `data/raw/`) contained real-world multi-currency quality issues. The Python pipeline (`pandas`, `numpy`) handles ingestion, cleaning, and statistical/rule-based flagging:

| Stage | Script | Key Operations & Impact |
| :--- | :--- | :--- |
| **1. ETL & Quality Gates** | [`01_etl_cleaning.py`](./python/01_etl_cleaning.py) | Removed `744` duplicate `transaction_id` rows; standardized `currency`, `status`, and `channel`; recovered `743` missing `amount_eur` values via `amount_local * fx_rate_to_eur`; quarantined `45` non-positive rows; exported `49,538` clean records. |
| **2. Anomaly Detection** | [`02_anomaly_detection.py`](./python/02_anomaly_detection.py) | Applied a 60-minute rolling window per client for *Structuring / Smurfing* (`48`), UTC off-hour high-value thresholds (`38`), and effective vs. base fee ratio checks (`35`), exporting `121` flagged alerts to `fact_anomalies.csv`. |

### SQL Dimensional Modeling & Analytical Layer (`sql/`)
- **Star Schema & Indexes ([`01_star_schema.sql`](./sql/01_star_schema.sql)):** Defines `fact_transactions` linked to `dim_clients`, `dim_advisors`, and `dim_products` with composite indexes on `(txn_date)`, `(client_id)`, `(advisor_id)`, and `(status, txn_hour)`.
- **Analytical KPIs ([`02_business_kpis.sql`](./sql/02_business_kpis.sql)):** Uses **CTEs** and **Window Functions** (`LAG()` for MoM growth, `DENSE_RANK()` and `SUM() OVER()` for Pareto cumulative revenue share).
- **BI-Ready Views ([`03_analytical_views.sql`](./sql/03_analytical_views.sql)):** Exposes `vw_executive_monthly_kpis`, `vw_area_product_performance`, `vw_pareto_top_clients`, and `vw_compliance_anomaly_alerts` for direct BI consumption.

---

## 5. Architecture & Tech Stack

```text
[Raw Multi-Currency CSVs (data/raw/)]
        │
        ▼  python/01_etl_cleaning.py (Deduplication, FX Recovery, Quarantine)
[Clean Star Schema CSVs] ──► [SQL: PostgreSQL / DuckDB]
        │                       ├── sql/01_star_schema.sql (DDL & Indexes)
        │                       ├── sql/02_business_kpis.sql (CTEs, Window Functions)
        ▼                       └── sql/03_analytical_views.sql (4 BI Views)
python/02_anomaly_detection.py          │
        │                               ▼
        └──────────────────────► [Power BI Project (.pbip) — powerbi/dashboard/]
                                        ├── DAX Measures (powerbi/dax_measures.dax)
                                        └── Row-Level Security (7 Management Areas)
```

- **Data Dictionary:** [`docs/data_dictionary.md`](./docs/data_dictionary.md)
- **SQL Layer:** [`sql/01_star_schema.sql`](./sql/01_star_schema.sql) | [`sql/02_business_kpis.sql`](./sql/02_business_kpis.sql) | [`sql/03_analytical_views.sql`](./sql/03_analytical_views.sql)
- **Power BI Project & DAX:** [`powerbi/dashboard/`](./powerbi/dashboard/) | [`powerbi/dax_measures.dax`](./powerbi/dax_measures.dax) | [`powerbi/README.md`](./powerbi/README.md)

---

## 6. How to Reproduce

```bash
pip install -r requirements.txt
python python/01_etl_cleaning.py
python python/02_anomaly_detection.py
```
