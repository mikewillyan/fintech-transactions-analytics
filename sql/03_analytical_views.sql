-- ============================================================================
-- 03_analytical_views.sql
-- Production-Ready Analytical Views for BI & Compliance Consumption
-- Demonstrates: Views, CTEs, Window Functions (LAG, DENSE_RANK, Running Sum)
-- ============================================================================

-- 1. Executive Monthly KPIs with MoM Growth & Running YTD Revenue
CREATE OR REPLACE VIEW vw_executive_monthly_kpis AS
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', txn_date)::DATE AS month_start,
        COUNT(*)                            AS completed_txns,
        ROUND(SUM(amount_eur), 2)           AS net_volume_eur,
        ROUND(SUM(commission_eur), 2)       AS commission_revenue_eur,
        ROUND(AVG(amount_eur), 2)           AS avg_ticket_eur
    FROM fact_transactions
    WHERE status = 'Completed'
    GROUP BY 1
)
SELECT
    month_start,
    completed_txns,
    net_volume_eur,
    commission_revenue_eur,
    avg_ticket_eur,
    ROUND(SUM(commission_revenue_eur) OVER (ORDER BY month_start), 2) AS ytd_commission_eur,
    LAG(commission_revenue_eur) OVER (ORDER BY month_start)         AS prev_month_commission_eur,
    ROUND(
        100.0 * (commission_revenue_eur - LAG(commission_revenue_eur) OVER (ORDER BY month_start))
        / NULLIF(LAG(commission_revenue_eur) OVER (ORDER BY month_start), 0),
        2
    ) AS mom_commission_growth_pct
FROM monthly;


-- 2. Management Area & Product Margin Matrix (Effective Fee Rate vs. Base Rate)
CREATE OR REPLACE VIEW vw_area_product_performance AS
SELECT
    a.management_area,
    p.category                                                              AS product_category,
    COUNT(DISTINCT f.client_id)                                             AS active_clients,
    COUNT(*)                                                                AS completed_txns,
    ROUND(SUM(f.amount_eur), 2)                                             AS net_volume_eur,
    ROUND(SUM(f.commission_eur), 2)                                         AS commission_revenue_eur,
    ROUND(100.0 * SUM(f.commission_eur) / NULLIF(SUM(f.amount_eur), 0), 3)  AS effective_fee_rate_pct,
    ROUND(100.0 * AVG(p.base_commission_rate), 3)                           AS avg_base_rate_pct
FROM fact_transactions f
JOIN dim_advisors a ON f.advisor_id = a.advisor_id
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.status = 'Completed'
GROUP BY 1, 2;


-- 3. Pareto Client Concentration View (Cumulative Revenue Share)
CREATE OR REPLACE VIEW vw_pareto_top_clients AS
WITH client_totals AS (
    SELECT
        c.client_id,
        c.client_name,
        c.segment,
        c.country,
        COUNT(*)                    AS completed_txns,
        ROUND(SUM(f.amount_eur), 2) AS net_volume_eur,
        ROUND(SUM(f.commission_eur), 2) AS commission_revenue_eur
    FROM fact_transactions f
    JOIN dim_clients c ON f.client_id = c.client_id
    WHERE f.status = 'Completed'
    GROUP BY 1, 2, 3, 4
)
SELECT
    *,
    DENSE_RANK() OVER (ORDER BY commission_revenue_eur DESC) AS revenue_rank,
    ROUND(
        100.0 * SUM(commission_revenue_eur) OVER (ORDER BY commission_revenue_eur DESC)
        / NULLIF(SUM(commission_revenue_eur) OVER (), 0),
        2
    ) AS cumulative_revenue_share_pct
FROM client_totals;


-- 4. Compliance & Fee Anomaly Alerts View
CREATE OR REPLACE VIEW vw_compliance_anomaly_alerts AS
SELECT
    f.transaction_id,
    f.transaction_timestamp,
    f.txn_hour,
    c.client_id,
    c.client_name,
    c.segment,
    a.management_area,
    p.category AS product_category,
    f.channel,
    f.amount_eur,
    f.commission_eur,
    ROUND(f.commission_eur / NULLIF(f.amount_eur, 0), 5) AS effective_rate,
    p.base_commission_rate,
    CASE
        WHEN f.txn_hour BETWEEN 1 AND 4 AND f.amount_eur >= 50000
            THEN 'Off-Hour High-Value Spike'
        WHEN (f.commission_eur / NULLIF(f.amount_eur, 0)) / NULLIF(p.base_commission_rate, 0) < 0.25
          OR (f.commission_eur / NULLIF(f.amount_eur, 0)) / NULLIF(p.base_commission_rate, 0) > 2.50
            THEN 'Commission Rate Outlier'
    END AS sql_rule_flag
FROM fact_transactions f
JOIN dim_clients  c ON f.client_id = c.client_id
JOIN dim_advisors a ON f.advisor_id = a.advisor_id
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.status = 'Completed'
  AND (
      (f.txn_hour BETWEEN 1 AND 4 AND f.amount_eur >= 50000)
      OR (f.commission_eur / NULLIF(f.amount_eur, 0)) / NULLIF(p.base_commission_rate, 0) < 0.25
      OR (f.commission_eur / NULLIF(f.amount_eur, 0)) / NULLIF(p.base_commission_rate, 0) > 2.50
  );
