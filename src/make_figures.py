"""Create the PNG charts used in the README.

Run from the project folder:  python -I src/make_figures.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import modeling as m
import plotting as pl
from common import COEF_CSV, FIGURES_DIR, METRICS_JSON, SCORED_CSV, TENURE_BANDS, TEST_PRED_CSV


def save(fig, name):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / name)
    plt.close(fig)
    print(f"Wrote reports/figures/{name}")


def main() -> None:
    pl.set_style()
    df = pd.read_csv(SCORED_CSV)
    metrics = json.loads(METRICS_JSON.read_text())
    coefs = pd.read_csv(COEF_CSV)
    test = pd.read_csv(TEST_PRED_CSV)

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    pl.churn_bar(axes[0, 0], df, "contract", ["Month-to-month", "One year", "Two year"],
                 "Churn by contract type", "Contract type")
    pl.churn_bar(axes[0, 1], df, "tenure_band", TENURE_BANDS, "Churn by tenure band",
                 "Tenure band", wrap=True)
    pl.churn_bar(axes[1, 0], df, "internet_service", ["Fiber optic", "DSL", "No"],
                 "Churn by internet service", "Internet service (No = no internet plan)")
    pl.churn_bar(axes[1, 1], df, "payment_method",
                 ["Electronic check", "Mailed check", "Bank transfer (automatic)",
                  "Credit card (automatic)"],
                 "Churn by payment method", "Payment method", wrap=True)
    fig.tight_layout(h_pad=2.5, w_pad=2.5)
    save(fig, "churn_by_segment.png")

    fig, ax = plt.subplots(figsize=(8, 5))
    pl.churn_bar(ax, df, "addon_services", list(range(7)), "Churn by number of add-on services",
                 "Add-on services subscribed (0 to 6)")
    save(fig, "churn_by_addon_services.png")

    fig, ax = plt.subplots(figsize=(7, 5.5))
    pl.roc_plot(ax, test["churn_flag"], test["churn_probability"], metrics["logistic_regression"]["roc_auc"])
    save(fig, "roc_curve.png")

    cmx = metrics["confusion_matrix"]
    fig, ax = plt.subplots(figsize=(5.5, 5))
    pl.confusion_plot(ax, [[cmx["tn"], cmx["fp"]], [cmx["fn"], cmx["tp"]]])
    save(fig, "confusion_matrix.png")

    fig, ax = plt.subplots(figsize=(9, 7))
    pl.odds_plot(ax, coefs, n=12)
    save(fig, "odds_ratios.png")

    tiers = m.tier_summary(df)
    fig, ax = plt.subplots(figsize=(7.5, 5))
    pl.tier_plot(ax, tiers, metrics["overall_churn_rate"])
    save(fig, "risk_tiers.png")


if __name__ == "__main__":
    main()
