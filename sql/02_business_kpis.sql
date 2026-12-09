-- ============================================================================
-- 02_business_kpis.sql
-- Executive & Operational SQL Queries (CTEs, Window Functions, MoM, Top-N)
-- Compatible with PostgreSQL and DuckDB
-- ============================================================================

-- 1. Monthly Volume, Commission Revenue & Month-over-Month (MoM) Growth
WITH monthly_metrics AS (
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
    LAG(commission_revenue_eur) OVER (ORDER BY month_start) AS prev_month_commission,
    ROUND(
        100.0 * (commission_revenue_eur - LAG(commission_revenue_eur) OVER (ORDER BY month_start))
        / NULLIF(LAG(commission_revenue_eur) OVER (ORDER BY month_start), 0),
        2
    ) AS mom_commission_growth_pct
FROM monthly_metrics
ORDER BY month_start;


-- 2. Performance Across the 7 Management Areas (Revenue, Ticket & Effective Rate)
SELECT
    a.management_area,
    COUNT(DISTINCT f.client_id)                                  AS active_clients,
    COUNT(*)                                                     AS completed_txns,
    ROUND(SUM(f.amount_eur), 2)                                  AS net_volume_eur,
    ROUND(SUM(f.commission_eur), 2)                              AS commission_revenue_eur,
    ROUND(AVG(f.amount_eur), 2)                                  AS avg_ticket_eur,
    ROUND(100.0 * SUM(f.commission_eur) / NULLIF(SUM(f.amount_eur), 0), 3) AS effective_rate_pct
FROM fact_transactions f
JOIN dim_advisors a ON f.advisor_id = a.advisor_id
WHERE f.status = 'Completed'
GROUP BY a.management_area
ORDER BY commission_revenue_eur DESC;


-- 3. Top-10 Clients by Commission Revenue (with Pareto Cumulative Share)
WITH client_revenue AS (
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
),
ranked AS (
    SELECT
        *,
        DENSE_RANK() OVER (ORDER BY commission_revenue_eur DESC) AS revenue_rank,
        ROUND(
            100.0 * SUM(commission_revenue_eur) OVER (ORDER BY commission_revenue_eur DESC)
            / SUM(commission_revenue_eur) OVER (),
            2
        ) AS cumulative_revenue_share_pct
    FROM client_revenue
)
SELECT *
FROM ranked
WHERE revenue_rank <= 10
ORDER BY revenue_rank;


-- 4. Peak-Hour Operational Load & Channel Breakdown
SELECT
    txn_hour,
    is_peak_hour,
    channel,
    COUNT(*)                    AS completed_txns,
    ROUND(SUM(amount_eur), 2) AS net_volume_eur
FROM fact_transactions
WHERE status = 'Completed'
GROUP BY 1, 2, 3
ORDER BY txn_hour, completed_txns DESC;


-- 5. SQL-Based Anomaly Detection: Off-Hour High-Value Spikes & Fee Outliers
SELECT
    f.transaction_id,
    f.transaction_timestamp,
    c.client_name,
    c.segment,
    a.management_area,
    p.product_name,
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
    END AS anomaly_flag
FROM fact_transactions f
JOIN dim_clients c  ON f.client_id = c.client_id
JOIN dim_advisors a ON f.advisor_id = a.advisor_id
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.status = 'Completed'
  AND (
      (f.txn_hour BETWEEN 1 AND 4 AND f.amount_eur >= 50000)
      OR (f.commission_eur / NULLIF(f.amount_eur, 0)) / NULLIF(p.base_commission_rate, 0) < 0.25
      OR (f.commission_eur / NULLIF(f.amount_eur, 0)) / NULLIF(p.base_commission_rate, 0) > 2.50
  )
ORDER BY f.amount_eur DESC;
