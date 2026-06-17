-- Churn by senior citizen flag.
-- Table: customers. Output mirrors the other segment queries.

WITH segment AS (
    SELECT
        CASE senior_citizen WHEN 1 THEN 'Senior citizen' ELSE 'Not senior citizen' END AS segment,
        COUNT(*)                                            AS customers,
        SUM(churn_flag)                                     AS churned,
        SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END) AS churned_monthly_revenue
    FROM customers
    GROUP BY senior_citizen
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
ORDER BY risk_rank;
