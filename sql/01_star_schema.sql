-- ============================================================================
-- 01_star_schema.sql
-- PostgreSQL / DuckDB DDL for the Financial Transactions Star Schema
-- ============================================================================

CREATE TABLE IF NOT EXISTS dim_advisors (
    advisor_id       VARCHAR(20) PRIMARY KEY,
    advisor_name     VARCHAR(100) NOT NULL,
    management_area  VARCHAR(50)  NOT NULL,
    region           VARCHAR(50)  NOT NULL,
    seniority        VARCHAR(20)  NOT NULL,
    hire_date        DATE         NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_clients (
    client_id        VARCHAR(20) PRIMARY KEY,
    client_name      VARCHAR(120) NOT NULL,
    segment          VARCHAR(30)  NOT NULL,
    country          VARCHAR(10)  NOT NULL,
    advisor_id       VARCHAR(20)  NOT NULL REFERENCES dim_advisors(advisor_id),
    onboarding_date  DATE         NOT NULL,
    risk_profile     VARCHAR(30)  NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_products (
    product_id            VARCHAR(20) PRIMARY KEY,
    product_name          VARCHAR(100) NOT NULL,
    category              VARCHAR(50)  NOT NULL,
    base_commission_rate  DECIMAL(6,4) NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id        VARCHAR(20) PRIMARY KEY,
    transaction_timestamp TIMESTAMP     NOT NULL,
    txn_date              DATE          NOT NULL,
    txn_hour              INTEGER       NOT NULL,
    is_peak_hour          BOOLEAN       NOT NULL,
    client_id             VARCHAR(20)   NOT NULL REFERENCES dim_clients(client_id),
    advisor_id            VARCHAR(20)   NOT NULL REFERENCES dim_advisors(advisor_id),
    product_id            VARCHAR(20)   NOT NULL REFERENCES dim_products(product_id),
    channel               VARCHAR(30)   NOT NULL,
    currency              VARCHAR(10)   NOT NULL,
    amount_local          DECIMAL(14,2) NOT NULL,
    fx_rate_to_eur        DECIMAL(10,4) NOT NULL,
    amount_eur            DECIMAL(14,2) NOT NULL,
    commission_eur        DECIMAL(12,2) NOT NULL,
    status                VARCHAR(20)   NOT NULL
);

-- Analytical indexes for BI & reporting queries
CREATE INDEX IF NOT EXISTS idx_fact_txn_date    ON fact_transactions (txn_date);
CREATE INDEX IF NOT EXISTS idx_fact_client      ON fact_transactions (client_id);
CREATE INDEX IF NOT EXISTS idx_fact_advisor     ON fact_transactions (advisor_id);
CREATE INDEX IF NOT EXISTS idx_fact_status_hour ON fact_transactions (status, txn_hour);
