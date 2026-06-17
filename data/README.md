# Data

## Raw data (not committed)

The raw file is third-party data and is not stored in this repository.

- Source: IBM Telco Customer Churn dataset on Kaggle, https://www.kaggle.com/datasets/blastchar/telco-customer-churn
- Expected file name: `WA_Fn-UseC_-Telco-Customer-Churn.csv`
- Expected location: `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`
- Size: 7,043 rows and 21 columns

Download options:

1. Open the Kaggle page above, choose Download, unzip the archive, and place the CSV in `data/raw/`.
2. With the Kaggle command line tool configured: `kaggle datasets download -d blastchar/telco-customer-churn -p data/raw --unzip`

## Processed data (generated)

Running the scripts in `src/` creates the following files in `data/processed/`. They are ignored by git and can be recreated at any time.

| File | Created by | Contents |
|---|---|---|
| `telco_clean.csv` | `src/clean_data.py` | Cleaned customer table with churn flag, tenure band and add-on count |
| `telco_scored.csv` | `src/train_model.py` | Cleaned table plus cross-validated churn probability and risk tier |
| `test_predictions.csv` | `src/train_model.py` | Test-set labels and predicted probabilities used for the ROC curve |
| `telco_churn.db` | `src/build_database.py` | SQLite database with `customers` and `customer_scores` tables |

The scored table used by Tableau is committed at `tableau/data/telco_churn_scored.csv`.
