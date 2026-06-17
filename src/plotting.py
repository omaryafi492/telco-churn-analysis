"""Matplotlib chart helpers with one consistent style, used by scripts and notebooks."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve

from common import GREY, LIGHT, NAVY, RED, TIER_COLORS


def set_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.style": "normal",
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.labelsize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": GREY,
            "axes.labelcolor": "#2b2f36",
            "xtick.color": "#2b2f36",
            "ytick.color": "#2b2f36",
            "figure.dpi": 110,
            "savefig.dpi": 160,
            "savefig.bbox": "tight",
            "figure.facecolor": "white",
        }
    )


def churn_bar(ax, df, col, order=None, title="", xlabel="", wrap=False):
    """Churn rate (%) per segment with customer counts and the overall rate as a reference line."""
    g = df.groupby(col)["churn_flag"].agg(["size", "mean"])
    if order is not None:
        g = g.reindex(order)
    overall = df["churn_flag"].mean() * 100
    rates = g["mean"] * 100
    labels = [str(i).replace(" (", "\n(").replace(" months", "\nmonths") if wrap else str(i) for i in g.index]
    bars = ax.bar(labels, rates, color=NAVY, width=0.65)
    for bar, rate, n in zip(bars, rates, g["size"]):
        ax.text(bar.get_x() + bar.get_width() / 2, rate + 0.8, f"{rate:.1f}%",
                ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.text(bar.get_x() + bar.get_width() / 2, 1.0, f"n={n:,}", ha="center",
                va="bottom", fontsize=8.5, color="white")
    ax.axhline(overall, color="#52514e", linestyle="-", linewidth=1, alpha=0.8, zorder=0)
    ax.text(len(g) - 0.5, overall + 0.8, f"Overall {overall:.1f}%", color="#52514e",
            ha="right", va="bottom", fontsize=9)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Churn rate (% of customers)")
    ax.set_ylim(0, max(rates.max() * 1.18, overall * 1.3))
    ax.yaxis.grid(True, color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    return ax


def roc_plot(ax, y_true, proba, auc):
    fpr, tpr, _ = roc_curve(y_true, proba)
    ax.plot(fpr, tpr, color=NAVY, linewidth=2, label=f"Logistic regression (AUC = {auc:.3f})")
    ax.plot([0, 1], [0, 1], color=GREY, linestyle="--", linewidth=1, label="Chance (AUC = 0.500)")
    ax.set_xlabel("False positive rate (share of retained customers flagged)")
    ax.set_ylabel("True positive rate (share of churners caught)")
    ax.set_title("ROC curve on the held-out test set")
    ax.legend(loc="lower right", frameon=False)
    ax.yaxis.grid(True, color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    return ax


def confusion_plot(ax, cm):
    cm = np.asarray(cm)
    ax.imshow(cm, cmap="Blues", vmin=0, vmax=cm.max() * 1.15)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center", fontsize=15, fontweight="bold",
                    color="white" if cm[i, j] > cm.max() * 0.55 else "#1f2a37")
    ax.set_xticks([0, 1], ["Retained", "Churned"])
    ax.set_yticks([0, 1], ["Retained", "Churned"])
    ax.set_xlabel("Predicted class (threshold 0.5)")
    ax.set_ylabel("Actual class")
    ax.set_title("Confusion matrix, test set (customers)")
    for s in ax.spines.values():
        s.set_visible(False)
    return ax


def odds_plot(ax, coefs, n=12):
    top = coefs.head(n).iloc[::-1]
    colors = [RED if v > 1 else NAVY for v in top["odds_ratio"]]
    labels = [f"{f}\n{c}" for f, c in zip(top["feature"], top["comparison"])]
    ax.barh(labels, top["odds_ratio"], color=colors, height=0.65)
    ax.axvline(1, color="#2b2f36", linewidth=1)
    for y, v in enumerate(top["odds_ratio"]):
        ax.text(v + 0.05, y, f"{v:.2f}", va="center", fontsize=9)
    ax.set_xlabel("Odds ratio (above 1 raises churn odds, below 1 lowers them)")
    ax.set_title(f"Top {n} model coefficients as odds ratios")
    ax.tick_params(axis="y", labelsize=8.5)
    ax.xaxis.grid(True, color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    return ax


def tier_plot(ax, tiers, overall_rate):
    order = ["Low", "Medium", "High"]
    t = tiers.reindex(order)
    rates = t["churn_rate"] * 100
    bars = ax.bar(order, rates, color=[TIER_COLORS[x] for x in order], width=0.6)
    for bar, rate, n in zip(bars, rates, t["customers"]):
        ax.text(bar.get_x() + bar.get_width() / 2, rate + 1, f"{rate:.1f}%", ha="center",
                fontweight="bold")
        ax.text(bar.get_x() + bar.get_width() / 2, 1.5, f"{int(n):,} customers", ha="center",
                color="white", fontsize=9)
    ax.axhline(overall_rate * 100, color=RED, linestyle="--", linewidth=1.2)
    ax.text(-0.45, overall_rate * 100 + 1, f"Overall {overall_rate * 100:.1f}%", color=RED,
            ha="left", fontsize=9)
    ax.set_title("Actual churn rate by risk tier")
    ax.set_xlabel("Risk tier (from cross-validated churn probability)")
    ax.set_ylabel("Churn rate (% of customers)")
    ax.set_ylim(0, rates.max() * 1.18)
    ax.yaxis.grid(True, color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    return ax


def probability_band_plot(ax, df):
    bands = pd.cut(df["churn_probability"], np.arange(0, 1.01, 0.1), include_lowest=True)
    g = df.groupby(bands, observed=True)["churn_flag"].agg(["size", "mean"])
    labels = [f"{iv.left:.1f}-{iv.right:.1f}" for iv in g.index]
    ax.bar(labels, g["mean"] * 100, color=NAVY, width=0.7)
    ax.set_xlabel("Cross-validated churn probability band")
    ax.set_ylabel("Actual churn rate (% of customers)")
    ax.set_title("Actual churn rate by probability band")
    ax.yaxis.grid(True, color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    return ax
