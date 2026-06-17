-- Monthly recurring revenue (MRR) at risk.
-- Table: customers. MRR is the sum of monthly_charges. Revenue at risk is the
-- MRR of customers who churned, shown overall and by contract type with each
-- contract's share of the total MRR lost.

WITH mrr AS (
    SELECT
        contract,
        SUM(monthly_charges)                                          AS total_mrr,
        SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END) AS churned_mrr
    FROM customers
    GROUP BY contract
),
with_total AS (
    SELECT
        contract,
        total_mrr,
        churned_mrr,
        SUM(total_mrr)   OVER () AS all_mrr,
        SUM(churned_mrr) OVER () AS all_churned_mrr
    FROM mrr
)
SELECT
    contract,
    ROUND(total_mrr, 2)                              AS total_mrr,
    ROUND(churned_mrr, 2)                            AS churned_mrr,
    ROUND(100.0 * churned_mrr / total_mrr, 1)        AS pct_of_contract_mrr_churned,
    ROUND(100.0 * churned_mrr / all_churned_mrr, 1)  AS pct_of_all_churned_mrr
FROM with_total

UNION ALL

SELECT
    'All contracts',
    ROUND(SUM(total_mrr), 2),
    ROUND(SUM(churned_mrr), 2),
    ROUND(100.0 * SUM(churned_mrr) / SUM(total_mrr), 1),
    100.0
FROM mrr;
