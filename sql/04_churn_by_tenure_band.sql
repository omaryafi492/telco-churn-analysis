-- Churn by tenure band (months of service).
-- Table: customers. Output: customers, churned customers, churn rate, share of
-- all customers, monthly revenue of churned customers, and a risk rank where
-- 1 is the segment with the highest churn rate.

WITH segment AS (
    SELECT
        tenure_band AS segment,
        COUNT(*)                                            AS customers,
        SUM(churn_flag)                                     AS churned,
        SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END) AS churned_monthly_revenue
    FROM customers
    GROUP BY tenure_band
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
ORDER BY CASE segment WHEN '0-12 months' THEN 1 WHEN '13-24 months' THEN 2 WHEN '25-48 months' THEN 3 WHEN '49-60 months' THEN 4 ELSE 5 END;
