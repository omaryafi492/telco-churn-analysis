-- Risk tier summary.
-- Tables: customers joined to customer_scores. Tiers come from cross-validated
-- churn probabilities: Low below 0.35, Medium 0.35 to below 0.65, High 0.65 and
-- above. Output: customers, actual churn rate and monthly revenue per tier,
-- plus the monthly revenue of customers in the tier who have not churned.

WITH scored AS (
    SELECT c.*, s.churn_probability, s.risk_tier
    FROM customers AS c
    JOIN customer_scores AS s USING (customer_id)
),
tier AS (
    SELECT
        risk_tier,
        COUNT(*)                                                       AS customers,
        SUM(churn_flag)                                                AS churned,
        SUM(monthly_charges)                                           AS monthly_revenue,
        SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END)  AS churned_monthly_revenue,
        SUM(CASE WHEN churn_flag = 0 THEN monthly_charges ELSE 0 END)  AS active_monthly_revenue
    FROM scored
    GROUP BY risk_tier
)
SELECT
    risk_tier,
    customers,
    churned,
    ROUND(100.0 * churned / customers, 1)                 AS churn_rate_pct,
    ROUND(monthly_revenue, 2)                             AS monthly_revenue,
    ROUND(churned_monthly_revenue, 2)                     AS churned_monthly_revenue,
    ROUND(active_monthly_revenue, 2)                      AS active_monthly_revenue,
    ROUND(100.0 * monthly_revenue / SUM(monthly_revenue) OVER (), 1) AS pct_of_total_mrr
FROM tier
ORDER BY CASE risk_tier WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;
