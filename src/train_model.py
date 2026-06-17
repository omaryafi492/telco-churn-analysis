"""Train and evaluate the churn model, score every customer and size revenue at risk.

Reads data/processed/telco_clean.csv and writes:
  data/processed/telco_scored.csv, data/processed/test_predictions.csv,
  reports/metrics.json, reports/model_coefficients.csv,
  tableau/data/telco_churn_scored.csv

Run from the project folder:  python -I src/train_model.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

import modeling as m
from common import (
    CLEAN_CSV, COEF_CSV, METRICS_JSON, SCORED_CSV, TABLEAU_CSV, TEST_PRED_CSV,
)


def segment_rates(df: pd.DataFrame, col: str) -> dict:
    g = df.groupby(col)["churn_flag"].agg(["size", "sum", "mean"])
    return {
        str(k): {"customers": int(r["size"]), "churned": int(r["sum"]), "churn_rate": float(r["mean"])}
        for k, r in g.iterrows()
    }


def main() -> None:
    df = pd.read_csv(CLEAN_CSV)

    # Held-out evaluation.
    X_train, X_test, y_train, y_test = m.split_data(df)
    pipe, proba, lr, base, cm = m.evaluate(X_train, X_test, y_train, y_test)
    coefs = m.coefficient_table(pipe)

    # Cross-validated scores for every customer, then risk tiers.
    oof = m.out_of_fold_scores(df)
    scored = df.copy()
    scored["churn_probability"] = oof.round(4)
    scored["risk_tier"] = m.assign_tier(oof).values
    tiers = m.tier_summary(scored)
    from sklearn.metrics import roc_auc_score
    oof_auc = float(roc_auc_score(scored["churn_flag"], oof))

    # Revenue at risk.
    total_mrr = float(df["monthly_charges"].sum())
    churned_mrr = float(df.loc[df["churn_flag"] == 1, "monthly_charges"].sum())
    high_active = scored[(scored["risk_tier"] == "High") & (scored["churn_flag"] == 0)]
    revenue = {
        "total_customers": int(len(df)),
        "total_mrr": total_mrr,
        "churned_customers": int(df["churn_flag"].sum()),
        "churned_mrr": churned_mrr,
        "churned_mrr_share": churned_mrr / total_mrr,
        "active_high_risk_customers": int(len(high_active)),
        "active_high_risk_mrr": float(high_active["monthly_charges"].sum()),
        "active_high_risk_mrr_share": float(high_active["monthly_charges"].sum() / total_mrr),
    }

    metrics = {
        "split": {"train_rows": int(len(X_train)), "test_rows": int(len(X_test)),
                  "train_churn_rate": float(y_train.mean()), "test_churn_rate": float(y_test.mean())},
        "logistic_regression": lr,
        "dummy_baseline": base,
        "confusion_matrix": {"tn": int(cm[0, 0]), "fp": int(cm[0, 1]), "fn": int(cm[1, 0]), "tp": int(cm[1, 1])},
        "out_of_fold_roc_auc": oof_auc,
        "tier_cutoffs": {"medium": m.MEDIUM_CUTOFF, "high": m.HIGH_CUTOFF},
        "risk_tiers": {
            tier: {k: (float(v) if k != "customers" and k != "churned" else int(v)) for k, v in row.items()}
            for tier, row in tiers.iterrows()
        },
        "revenue": revenue,
        "overall_churn_rate": float(df["churn_flag"].mean()),
        "segments": {
            col: segment_rates(df, col)
            for col in ["contract", "internet_service", "payment_method", "tenure_band",
                        "addon_services", "senior_citizen"]
        },
    }

    METRICS_JSON.parent.mkdir(parents=True, exist_ok=True)
    METRICS_JSON.write_text(json.dumps(metrics, indent=2) + "\n")
    coefs.to_csv(COEF_CSV, index=False)
    scored.to_csv(SCORED_CSV, index=False)
    TABLEAU_CSV.parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(TABLEAU_CSV, index=False)
    pd.DataFrame({"churn_flag": y_test.values, "churn_probability": proba}).to_csv(TEST_PRED_CSV, index=False)

    print(f"Test ROC-AUC: {lr['roc_auc']:.4f}")
    print(f"5-fold CV ROC-AUC (train): {lr['cv_roc_auc_mean']:.4f} +/- {lr['cv_roc_auc_std']:.4f}")
    print(f"Precision {lr['precision']:.3f}  Recall {lr['recall']:.3f}  F1 {lr['f1']:.3f}")
    print(f"Out-of-fold ROC-AUC (all customers): {oof_auc:.4f}")
    print(tiers.round(3).to_string())
    print(f"Churned MRR: {churned_mrr:,.2f} of {total_mrr:,.2f} ({churned_mrr / total_mrr:.1%})")
    print(f"Active High-tier MRR: {revenue['active_high_risk_mrr']:,.2f} "
          f"({revenue['active_high_risk_customers']} customers)")


if __name__ == "__main__":
    main()
