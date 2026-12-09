# Power BI Semantic Model & Dashboard Guide

## 1. Data Connection & Star Schema
1. Open **Power BI Desktop** -> **Get Data** -> **Text/CSV** (or connect to PostgreSQL/DuckDB using `sql/01_business_kpis.sql` and `sql/02_analytical_views.sql`).
2. Load the processed tables from `data/processed/`:
   - `fact_transactions_clean.csv` (rename to `fact_transactions`)
   - `fact_anomalies.csv` (rename to `fact_anomalies`)
   - `dim_clients.csv`
   - `dim_advisors.csv`
   - `dim_products.csv`
3. Create a `dim_date` table in Power Query or DAX (`CALENDARAUTO()`), mark it as **Date Table**, and link `dim_date[Date]` -> `fact_transactions[txn_date]` (`1:*`, single direction).
4. Link all dimension tables (`dim_clients`, `dim_advisors`, `dim_products`) to `fact_transactions` (`1:*`, single direction). Link `fact_anomalies[transaction_id]` to `fact_transactions[transaction_id]` (`1:1` or `*:1`).

## 2. DAX Measures
Copy the measures from [`dax_measures.dax`](./dax_measures.dax) into a dedicated `_Measures` table.

## 3. Recommended 3-Page Executive Report (HTML Storytelling Architecture)
All visuals are built as modular **HTML/CSS/SVG DAX measures** (inspired by *Storytelling with Data* principles) inside `_Measures` (`06. HTML - Page 1`, `07. HTML - Page 2`, `08. HTML - Page 3`), documented in [`dax_measures.dax`](./dax_measures.dax).

To render them in **Power BI Desktop**:
1. Click **Get more visuals** (`...` in the Visualizations pane) -> search and add **HTML Content** (by Daniel Marsh-Patrick).
2. Add one **HTML Content** visual per card/chart on each page (`1280×720` canvas, `#FFFFFF` page background) and bind the corresponding measure:
   - **Page 1 — Executive Overview:** `HTML_P1_KPIs` (top strip), `HTML_P1_Monthly_Trend`, `HTML_P1_Area_Ranking`, `HTML_P1_Product_Mix`, `HTML_P1_Top10_Clients` (2×2 grid below).
   - **Page 2 — Operational & Channel Analytics:** `HTML_P2_KPIs` (top strip), `HTML_P2_Hourly_Profile`, `HTML_P2_Channel_Mix` (2-column row), `HTML_P2_Segment_Currency` (bottom full-width).
   - **Page 3 — Risk & Anomaly Monitoring:** `HTML_P3_KPIs` (top strip), `HTML_P3_Anomaly_Types`, `HTML_P3_Status_Health` (2-column row), `HTML_P3_Anomaly_Table` (bottom full-width).
3. Add native Power BI **Slicers** (`dim_date[Month]`, `dim_advisors[management_area]`, `dim_clients[segment]`, `fact_transactions[channel]`) in a compact header bar—every HTML/SVG visual reacts dynamically to slicers.
4. You can open [`fintech-transaction-analytics.pbip`](./dashboard/fintech-transaction-analytics.pbip) directly in **Power BI Desktop** to inspect and refresh the full model.

## 4. Row-Level Security (RLS / RBAC) — Enterprise Governance Blueprint
> **Note:** Active RLS roles are intentionally omitted from the published `.pbip` because Power BI *Publish to Web* (`app.powerbi.com/view?r=...`) blocks semantic models with RLS enabled (`ReportRLSEnabledException`). To enable enterprise governance across the **7 management areas** in a private Power BI Service workspace:
1. Go to **Modeling** -> **Manage Roles**.
2. Create one role per management area (e.g., `Role_WealthCore`) with DAX filter on `dim_advisors`:
   ```dax
   [management_area] = "Wealth Core"
   ```
3. Or create a dynamic RLS role using `USERPRINCIPALNAME()` mapped to an advisor/area access table.
