-- Churn by number of add-on services (0 to 6 of security, backup, device protection, tech support, streaming TV, streaming movies).
-- Table: customers. Output: customers, churned customers, churn rate, share of
-- all customers, monthly revenue of churned customers, and a risk rank where
-- 1 is the segment with the highest churn rate.

WITH segment AS (
    SELECT
        addon_services AS segment,
        COUNT(*)                                            AS customers,
        SUM(churn_flag)                                     AS churned,
        SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END) AS churned_monthly_revenue
    FROM customers
    GROUP BY addon_services
)
SELECT
    segment,
    customers,
    churned,
    ROUND(100.0 * churned / customers, 1)                  AS churn_rate_pct,
    ROUND(100.0 * customers / SUM(customers) OVER (), 1)   AS share_of_customers_pct,
    ROUND(churned_monthly_revenue, 2)                      AS churned_monthly_revenue,
    RANK() OVER (ORDER BY 1.0 * churned / customers DESC) AS risk_rank
FROM segment
ORDER BY segment;
