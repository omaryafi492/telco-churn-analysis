-- Highest-risk customer segments.
-- Table: customers. Combines contract, internet service and payment method,
-- keeps segments with at least 100 customers, and ranks them by churn rate
-- with a window function. The top rows show where retention work should start.

WITH segment AS (
    SELECT
        contract,
        internet_service,
        payment_method,
        COUNT(*)                                            AS customers,
        SUM(churn_flag)                                     AS churned,
        SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END) AS churned_monthly_revenue
    FROM customers
    GROUP BY contract, internet_service, payment_method
    HAVING COUNT(*) >= 100
),
ranked AS (
    SELECT
        *,
        1.0 * churned / customers                                AS churn_rate,
        RANK() OVER (ORDER BY 1.0 * churned / customers DESC)   AS risk_rank
    FROM segment
)
SELECT
    risk_rank,
    contract,
    internet_service,
    payment_method,
    customers,
    churned,
    ROUND(100.0 * churn_rate, 1)          AS churn_rate_pct,
    ROUND(churned_monthly_revenue, 2)     AS churned_monthly_revenue
FROM ranked
WHERE risk_rank <= 10
ORDER BY risk_rank;
