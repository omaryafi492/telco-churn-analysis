# Tableau calculated fields

Data source: `tableau/data/telco_churn_scored.csv` (one row per customer, 7,043 rows). Field names below match the column names in the file. Create each field with Analysis > Create Calculated Field, using the name in the heading.

## Parameters

Create these two parameters first (Data pane > drop-down arrow > Create Parameter).

| Parameter | Data type | Current value |
|---|---|---|
| High Risk Threshold | Float | 0.65 |
| Medium Risk Threshold | Float | 0.35 |

## Measures

**Customers**
```
COUNTD([customer_id])
```

**Churned Customers**
```
SUM([churn_flag])
```

**Churn Rate**
```
SUM([churn_flag]) / COUNTD([customer_id])
```
Format as a percentage with one decimal place.

**Overall Churn Rate**
```
{ FIXED : SUM([churn_flag]) / COUNTD([customer_id]) }
```
Churn rate of the full customer base (26.5%). A FIXED calculation is computed before dimension filters, so it does not change when the dashboard is filtered. Use it only where the unfiltered benchmark is wanted.

**Selection Churn Rate**
```
WINDOW_SUM(SUM([churn_flag])) / WINDOW_SUM(COUNTD([customer_id]))
```
Table calculation (Compute Using: Table across) that returns the churn rate of the customers currently in view, so it follows every filter. Use it for the average line on each churn rate chart.

**Above Average**
```
IF [Churn Rate] > [Selection Churn Rate] THEN "Above average" ELSE "At or below average" END
```
Put on Colour for every churn rate bar chart: "Above average" in `#3987E5`, "At or below average" in `#4A4945`.

**Churn Rate vs Overall (points)**
```
[Churn Rate] - [Overall Churn Rate]
```

**Total MRR**
```
SUM([monthly_charges])
```
Monthly recurring revenue of all customers in the view.

**Revenue at Risk (Churned MRR)**
```
SUM(IF [churn_flag] = 1 THEN [monthly_charges] END)
```
Monthly charges of customers who churned. For the full data set this is $139,130.85.

**Revenue at Risk %**
```
[Revenue at Risk (Churned MRR)] / [Total MRR]
```
Share of MRR that churned. For the full data set this is 30.5%.

**Active High-Risk MRR**
```
SUM(IF [risk_tier] = "High" AND [churn_flag] = 0 THEN [monthly_charges] END)
```
Monthly revenue of customers who are still active but sit in the High risk tier. This is the revenue a retention offer can still protect.

**Active High-Risk Customers**
```
COUNTD(IF [risk_tier] = "High" AND [churn_flag] = 0 THEN [customer_id] END)
```

**Average Monthly Charge**
```
AVG([monthly_charges])
```

## Dimensions

**Churn Status**
```
IF [churn_flag] = 1 THEN "Churned" ELSE "Retained" END
```

**Tenure Band**
```
IF [tenure_months] <= 12 THEN "0-12 months"
ELSEIF [tenure_months] <= 24 THEN "13-24 months"
ELSEIF [tenure_months] <= 48 THEN "25-48 months"
ELSEIF [tenure_months] <= 60 THEN "49-60 months"
ELSE "61-72 months"
END
```
The CSV already contains `tenure_band` with the same bands. Use this field when you want to change the cut-offs. Sort the bands manually in the order above.

**Add-on Services Count**
```
(IF [online_security] = "Yes" THEN 1 ELSE 0 END)
+ (IF [online_backup] = "Yes" THEN 1 ELSE 0 END)
+ (IF [device_protection] = "Yes" THEN 1 ELSE 0 END)
+ (IF [tech_support] = "Yes" THEN 1 ELSE 0 END)
+ (IF [streaming_tv] = "Yes" THEN 1 ELSE 0 END)
+ (IF [streaming_movies] = "Yes" THEN 1 ELSE 0 END)
```
Matches the `addon_services` column. Convert to a dimension (right-click > Convert to Dimension).

**Senior Citizen Label**
```
IF [senior_citizen] = 1 THEN "Senior citizen" ELSE "Not senior citizen" END
```

**Risk Tier (Live)**
```
IF [churn_probability] >= [High Risk Threshold] THEN "High"
ELSEIF [churn_probability] >= [Medium Risk Threshold] THEN "Medium"
ELSE "Low"
END
```
The CSV contains `risk_tier` computed with 0.65 and 0.35. Use this field to test other thresholds with the parameters.

**Risk Tier Sort**
```
IF [risk_tier] = "High" THEN 1 ELSEIF [risk_tier] = "Medium" THEN 2 ELSE 3 END
```
