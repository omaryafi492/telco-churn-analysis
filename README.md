# Telecom Customer Churn Analysis and Prediction

Exploratory analysis, SQL segmentation, a class-weighted logistic regression model and an interactive dashboard for customer churn at a telecom provider. The project finds which customers leave, scores every customer with a churn risk tier, and sizes the monthly revenue at stake.

**Stack:** Python (pandas, scikit-learn, matplotlib, Plotly), SQL (SQLite), Tableau (build kit included).

![Dashboard overview](reports/figures/dashboard_overview.png)

## Business questions

1. How many customers churn, and how much monthly recurring revenue (MRR) do they represent?
2. Which contract types, services, payment methods and tenure bands carry the highest churn?
3. Can churn be predicted well enough to rank customers by risk, so that retention offers reach the riskiest customers first?
4. How much monthly revenue is still at risk among customers who have not yet left?

## Dataset

IBM Telco Customer Churn dataset, available on Kaggle: https://www.kaggle.com/datasets/blastchar/telco-customer-churn

It contains 7,043 customers and 21 columns: customer demographics, account information (tenure, contract, payment method, monthly and total charges), subscribed services (phone, internet, security, backup, protection, support, streaming) and a churn label for customers who left within the last month.

The raw file is not committed to this repository. Download it and place it at `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`. Instructions are in [data/README.md](data/README.md).

## Approach

1. **Cleaning** (`src/clean_data.py`). `TotalCharges` is stored as text and is blank for 11 customers with a tenure of 0 months who have not been billed yet. Those values are set to 0 and the column is converted to a number. The churn label is encoded as 0/1, and a tenure band column (0-12, 13-24, 25-48, 49-60, 61-72 months) and an add-on service count (0 to 6) are added.
2. **SQL analysis** (`sql/`, `src/build_database.py`). The cleaned and scored data is loaded into a SQLite database. Nine queries with CTEs and window functions answer the segment questions: churn by contract, internet service, payment method, tenure band, add-on count and senior citizen status, revenue at risk, risk tier summary and the highest-risk segment combinations.
3. **Exploration** (`notebooks/01_cleaning_eda_and_sql.ipynb`). Data quality checks, charts and the SQL results.
4. **Model** (`src/modeling.py`, `notebooks/02_model_and_risk_tiers.ipynb`). A stratified 80/20 train/test split (`random_state=42`) and a scikit-learn pipeline: one-hot encoding for categorical features and standard scaling for numeric features, followed by `LogisticRegression(class_weight="balanced")`. A majority-class `DummyClassifier` is the baseline.
5. **Risk tiers**. Every customer is scored with 5-fold `cross_val_predict` so that no customer is scored by a model that saw that customer. Scores are grouped into Low, Medium and High tiers.
6. **Dashboards**. A self-contained interactive HTML dashboard (Plotly) and a Tableau build kit with the scored data, calculated fields and a dashboard specification.

## Key findings

All figures come from the code in this repository.

- **Overall churn:** 1,869 of 7,043 customers churned (26.5%).
- **Contract type is the strongest segment signal.** Month-to-month customers churn at 42.7%, one-year customers at 11.3% and two-year customers at 2.8%.
- **Fiber optic internet** customers churn at 41.9%, against 19.0% for DSL and 7.4% for customers with no internet service.
- **Electronic check** payers churn at 45.3%, against 19.1% for mailed check, 16.7% for bank transfer and 15.2% for credit card.
- **Tenure:** churn falls from 47.4% in the first 12 months to 6.6% after 60 months.
- **Senior citizens** churn at 41.7%, against 23.6% for other customers.
- **Riskiest combination:** month-to-month, fiber optic, electronic check customers (1,307 customers) churn at 60.4%.
- **Revenue at risk:** churned customers paid \$139,130.85 per month out of \$456,116.60 total MRR, which is 30.5% of MRR. Month-to-month contracts account for 86.9% of that lost revenue.
- **Still retained but high risk:** 845 active customers in the High risk tier pay $65,346.25 per month (14.3% of total MRR).

![Churn by segment](reports/figures/churn_by_segment.png)

## Model results

Test set: 1,409 customers (26.5% churn). Precision, recall and F1 are for the churn class at a 0.5 probability threshold.

| Model | Test ROC-AUC | 5-fold CV ROC-AUC (train) | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Dummy (majority class) | 0.500 | 0.500 | 0.735 | 0.000 | 0.000 | 0.000 |
| Logistic regression, class weight balanced | 0.842 | 0.846 (std 0.012) | 0.738 | 0.504 | 0.783 | 0.614 |

Confusion matrix on the test set: 747 true negatives, 288 false positives, 81 false negatives and 293 true positives. The model catches 78% of churners and flags about one retained customer for every churner it catches, which suits a setting where a retention offer costs less than a lost customer. The dummy model has similar accuracy but catches no churners.

| ROC curve | Confusion matrix |
|---|---|
| ![ROC curve](reports/figures/roc_curve.png) | ![Confusion matrix](reports/figures/confusion_matrix.png) |

### Coefficients as odds ratios

Holding the other features constant:

| Feature | Comparison | Odds ratio | Plain-language reading |
|---|---|---|---|
| Contract: two year | vs month-to-month | 0.24 | Odds of churn about 76% lower |
| Contract: one year | vs month-to-month | 0.49 | Odds of churn about 51% lower |
| Internet service: fiber optic | vs DSL | 3.40 | Odds of churn 3.4 times as high |
| Tenure | per +1 SD (24.6 months) | 0.31 | Odds of churn about 69% lower |
| Payment: electronic check | vs bank transfer (automatic) | 1.50 | Odds of churn about 50% higher |
| Streaming movies: yes | vs no | 1.52 | Odds of churn about 52% higher |
| Paperless billing: yes | vs no | 1.40 | Odds of churn about 40% higher |
| Online security: yes | vs no | 0.72 | Odds of churn about 28% lower |
| Tech support: yes | vs no | 0.76 | Odds of churn about 24% lower |

Monthly charges, total charges and tenure are strongly related, so the individual coefficients for the two charge columns should not be read in isolation. Odds ratios describe associations in this data, not proven causes. The full table is in `reports/model_coefficients.csv`.

![Odds ratios](reports/figures/odds_ratios.png)

## Risk tiers

Each customer receives a cross-validated churn probability (out-of-fold ROC-AUC over all customers: 0.845). Because the model is class weighted, its scores run high (mean 0.41 against an actual churn rate of 0.27) and are best read as relative risk scores. Tiers use round cut-offs placed 0.15 on each side of the 0.5 decision boundary:

| Tier | Churn probability | Customers | Actual churn rate | Monthly revenue |
|---|---|---|---|---|
| Low | below 0.35 | 3,208 | 5.3% | $179,757.00 |
| Medium | 0.35 to below 0.65 | 1,753 | 26.4% | $112,972.35 |
| High | 0.65 and above | 2,082 | 59.4% | $163,387.25 |

Actual churn rises from 5.3% in the Low tier to 59.4% in the High tier, which is 11.3 times higher. The Medium tier sits at the overall average, and the High tier is more than double it. The cut-offs are not tuned to maximise any metric. The tier table is measured on the same customers used to choose round cut-offs, so it describes how well the scores rank customers rather than being an independent test.

![Risk tiers](reports/figures/risk_tiers.png)

## Dashboards

**Interactive HTML dashboard.** `dashboard/telco_churn_dashboard.html` is a single file with the charting library embedded, so it opens offline in any browser. It is laid out as a dark operations console: faceted filters in a sidebar (each option shows how many customers it would select), four headline figures, and six charts of churn by contract, tenure, payment method, internet service, add-on count and predicted risk tier. Segments that churn above the current average are drawn in blue and the rest in grey, and every figure and chart recalculates when a filter changes. Build it with `python -I src/build_dashboard.py`.

**Tableau build kit.** Tableau cannot be automated, so the `tableau/` folder holds everything needed to build the dashboard in Tableau Desktop or Tableau Public:

- `tableau/data/telco_churn_scored.csv`: cleaned data with churn probability and risk tier (7,043 rows)
- `tableau/calculated_fields.md`: formulas for Churn Rate, Revenue at Risk, Tenure Band, Risk Tier and the other fields
- `tableau/DASHBOARD_SPEC.md`: sheets, marks, filters, layout, step-by-step build instructions and validation values to check against

## Project structure

```
telco-churn-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── README.md                      download instructions
│   ├── raw/                           raw CSV (not committed)
│   └── processed/                     generated files (not committed)
├── src/
│   ├── common.py                      paths and constants
│   ├── clean_data.py                  cleaning and feature columns
│   ├── modeling.py                    pipeline, metrics, tiers, coefficients
│   ├── train_model.py                 evaluation, scoring, revenue at risk
│   ├── build_database.py              SQLite database
│   ├── plotting.py                    shared chart style and helpers
│   ├── make_figures.py                README figures
│   └── build_dashboard.py             interactive HTML dashboard
├── sql/                               nine segment queries (CTEs, window functions)
├── notebooks/
│   ├── 01_cleaning_eda_and_sql.ipynb
│   └── 02_model_and_risk_tiers.ipynb
├── reports/
│   ├── metrics.json                   all model and revenue metrics
│   ├── model_coefficients.csv
│   └── figures/                       PNG charts
├── dashboard/
│   └── telco_churn_dashboard.html
└── tableau/
    ├── calculated_fields.md
    ├── DASHBOARD_SPEC.md
    └── data/telco_churn_scored.csv
```

## How to reproduce

Python 3.11 or later is recommended. Run every command from the project root.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Place the raw CSV at data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv (see data/README.md)

# 2. Run the pipeline
python -I src/clean_data.py
python -I src/train_model.py
python -I src/build_database.py
python -I src/make_figures.py
python -I src/build_dashboard.py

# 3. Execute the notebooks
jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning_eda_and_sql.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_model_and_risk_tiers.ipynb
```

The SQL files can also be run directly against `data/processed/telco_churn.db` with any SQLite client, for example `sqlite3 data/processed/telco_churn.db < sql/01_churn_by_contract.sql`.

## Limitations

- The data is a single snapshot, so the analysis cannot show how churn changes over time.
- "Revenue at risk" is the monthly revenue of customers who have already churned, plus the revenue of active customers the model rates as High risk. It is not a forecast of future losses.
- Logistic regression coefficients show associations, not causes. A retention offer should be tested with a controlled experiment before its effect is assumed.
