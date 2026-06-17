"""Clean the raw IBM Telco churn file and write data/processed/telco_clean.csv.

Run from the project folder:  python -I src/clean_data.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

from common import ADDON_COLUMNS, CLEAN_CSV, RAW_CSV, TENURE_BANDS


def to_snake(name: str) -> str:
    renamed = {
        "customerID": "customer_id",
        "SeniorCitizen": "senior_citizen",
        "tenure": "tenure_months",
        "MonthlyCharges": "monthly_charges",
        "TotalCharges": "total_charges",
    }
    if name in renamed:
        return renamed[name]
    out = ""
    for i, ch in enumerate(name):
        if ch.isupper() and i > 0 and not name[i - 1].isupper():
            out += "_"
        out += ch.lower()
    return out


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = [to_snake(c) for c in df.columns]

    # TotalCharges is stored as text. Eleven customers with tenure 0 have a
    # blank value because they have not been billed yet, so the true total is 0.
    df["total_charges"] = pd.to_numeric(df["total_charges"].str.strip().replace("", pd.NA))
    blank = df["total_charges"].isna()
    assert (df.loc[blank, "tenure_months"] == 0).all(), "blank TotalCharges outside tenure 0"
    df.loc[blank, "total_charges"] = 0.0

    # Target: 1 = churned, 0 = retained.
    df["churn_flag"] = (df["churn"] == "Yes").astype(int)

    # Tenure band (months of service).
    df["tenure_band"] = pd.cut(
        df["tenure_months"],
        bins=[-1, 12, 24, 48, 60, 72],
        labels=TENURE_BANDS,
    ).astype(str)

    # Number of add-on services (security, backup, protection, support, streaming).
    df["addon_services"] = (df[ADDON_COLUMNS] == "Yes").sum(axis=1).astype(int)
    return df


def main() -> None:
    raw = pd.read_csv(RAW_CSV)
    n_blank = int((raw["TotalCharges"].str.strip() == "").sum())
    df = clean(raw)
    assert df["customer_id"].is_unique
    assert df.isna().sum().sum() == 0
    CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_CSV, index=False)
    print(f"Rows: {len(df):,}  Columns: {df.shape[1]}")
    print(f"Blank TotalCharges set to 0 (tenure 0): {n_blank}")
    print(f"Churn rate: {df['churn_flag'].mean():.4f}")
    print(f"Wrote {CLEAN_CSV}")


if __name__ == "__main__":
    main()
