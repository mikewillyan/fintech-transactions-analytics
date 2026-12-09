# Data Dictionary — Financial Transactions, Commissions & Anomaly Analytics

This document describes the relational/dimensional **Star Schema** used across the Python ETL pipeline, SQL analytical layer, and Power BI semantic model.

---

## 1. Dimensional Model Overview

- **Fact Table:** `fact_transactions` (granularity: 1 row per financial transaction)
- **Dimension Tables:** `dim_clients`, `dim_advisors`, `dim_products`, `dim_date` (generated in SQL / Power BI)

---

## 2. Tables & Columns

### `dim_advisors`
Private banking advisors and relationship managers grouped into 7 management areas.

| Column | Type | Description |
| :--- | :--- | :--- |
| `advisor_id` | VARCHAR (PK) | Unique advisor identifier (e.g., `ADV-001`) |
| `advisor_name` | VARCHAR | Full name of the advisor |
| `management_area` | VARCHAR | Business unit (7 areas: *Wealth Core*, *Corporate FX*, *Digital Private*, *Iberia Desk*, *LATAM Desk*, *Institutional*, *Advisory Plus*) |
| `region` | VARCHAR | Office location (`Porto`, `Lisbon`, `Madrid`, `São Paulo`, `Remote`) |
| `seniority` | VARCHAR | Role level (`Junior`, `Mid`, `Senior`, `Principal`) |
| `hire_date` | DATE | Advisor start date |

---

### `dim_clients`
Client master data with segmentation and risk classification.

| Column | Type | Description |
| :--- | :--- | :--- |
| `client_id` | VARCHAR (PK) | Unique client identifier (e.g., `CLT-0001`) |
| `client_name` | VARCHAR | Client or entity name |
| `segment` | VARCHAR | Client tier (`Private`, `Affluent`, `Corporate`) |
| `country` | VARCHAR | Primary country (`PT`, `BR`, `ES`, `UK`) |
| `advisor_id` | VARCHAR (FK) | Assigned relationship advisor (`dim_advisors.advisor_id`) |
| `onboarding_date` | DATE | Client onboarding date |
| `risk_profile` | VARCHAR | Investment risk appetite (`Conservative`, `Moderate`, `Aggressive`) |

---

### `dim_products`
Financial products and transaction categories with standard commission rates.

| Column | Type | Description |
| :--- | :--- | :--- |
| `product_id` | VARCHAR (PK) | Unique product identifier (e.g., `PRD-01`) |
| `product_name` | VARCHAR | Product name |
| `category` | VARCHAR | Product family (`FX Transfer`, `Equity Trade`, `Fixed Income`, `Crypto Custody`, `Wealth Advisory`) |
| `base_commission_rate` | DECIMAL(6,4) | Expected standard commission rate (e.g., `0.0045` = 0.45%) |

---

### `fact_transactions`
Historical transactional records across 12 months (`2025-01-01` to `2025-12-31`).

| Column | Type | Description |
| :--- | :--- | :--- |
| `transaction_id` | VARCHAR (PK) | Unique transaction identifier (`TXN-000001`) |
| `transaction_timestamp` | TIMESTAMP | UTC date and time of transaction |
| `client_id` | VARCHAR (FK) | Reference to `dim_clients.client_id` |
| `advisor_id` | VARCHAR (FK) | Reference to `dim_advisors.advisor_id` |
| `product_id` | VARCHAR (FK) | Reference to `dim_products.product_id` |
| `channel` | VARCHAR | Execution channel (`Web Portal`, `Mobile App`, `Private Desk`, `API`) |
| `currency` | VARCHAR | Original transaction currency (`EUR`, `USD`, `BRL`, `GBP`) |
| `amount_local` | DECIMAL(14,2) | Transaction amount in original currency |
| `fx_rate_to_eur` | DECIMAL(10,4) | Exchange rate to convert `amount_local` into EUR |
| `amount_eur` | DECIMAL(14,2) | Transaction value standardized in EUR |
| `commission_eur` | DECIMAL(12,2) | Fee/commission earned in EUR |
| `status` | VARCHAR | Settlement status (`Completed`, `Pending`, `Reversed`, `Failed`) |

---

## 3. Core Business Metrics & KPIs

| Metric | Definition |
| :--- | :--- |
| **Net Transaction Volume (EUR)** | Sum of `amount_eur` where `status = 'Completed'` |
| **Total Commission Revenue (EUR)** | Sum of `commission_eur` where `status = 'Completed'` |
| **Average Ticket (EUR)** | `Net Transaction Volume / Count of Completed Transactions` |
| **Effective Commission Rate (%)** | `Total Commission Revenue / Net Transaction Volume` |
| **MoM Growth (%)** | Month-over-Month percentage change in Commission Revenue and Volume |
| **Peak-Hour Share (%)** | Share of volume executed during operational peak hours (`09:00–12:00` and `14:00–17:00` UTC) |
| **Anomaly Rate (%)** | Percentage of transactions flagged by statistical/rule-based anomaly checks |
