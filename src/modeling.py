"""Model definition and evaluation helpers shared by the scripts and notebooks."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from common import RANDOM_STATE

CATEGORICAL = [
    "gender", "partner", "dependents", "phone_service", "multiple_lines",
    "internet_service", "online_security", "online_backup", "device_protection",
    "tech_support", "streaming_tv", "streaming_movies", "contract",
    "paperless_billing", "payment_method",
]
NUMERIC = ["tenure_months", "monthly_charges", "total_charges"]
BINARY = ["senior_citizen"]
FEATURES = CATEGORICAL + NUMERIC + BINARY
TARGET = "churn_flag"

# Risk tier cut-offs on the cross-validated churn probability.
# Low: below 0.35, Medium: 0.35 to below 0.65, High: 0.65 and above.
MEDIUM_CUTOFF = 0.35
HIGH_CUTOFF = 0.65


def build_pipeline() -> Pipeline:
    """One-hot encoding, scaling and class-weighted logistic regression."""
    pre = ColumnTransformer(
        [
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORICAL),
            ("num", StandardScaler(), NUMERIC),
            ("bin", "passthrough", BINARY),
        ]
    )
    clf = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE)
    return Pipeline([("prep", pre), ("model", clf)])


def split_data(df: pd.DataFrame):
    """Stratified 80/20 split with a fixed seed."""
    return train_test_split(
        df[FEATURES], df[TARGET], test_size=0.2, stratify=df[TARGET], random_state=RANDOM_STATE
    )


def cv_splitter() -> StratifiedKFold:
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)


def classification_metrics(y_true, proba, threshold=0.5) -> dict:
    pred = (np.asarray(proba) >= threshold).astype(int)
    return {
        "roc_auc": float(roc_auc_score(y_true, proba)),
        "accuracy": float(accuracy_score(y_true, pred)),
        "precision": float(precision_score(y_true, pred, zero_division=0)),
        "recall": float(recall_score(y_true, pred, zero_division=0)),
        "f1": float(f1_score(y_true, pred, zero_division=0)),
    }


def evaluate(X_train, X_test, y_train, y_test):
    """Fit the logistic regression and a dummy baseline, return both with metrics."""
    pipe = build_pipeline().fit(X_train, y_train)
    proba = pipe.predict_proba(X_test)[:, 1]
    cv_auc = cross_val_score(build_pipeline(), X_train, y_train, cv=cv_splitter(), scoring="roc_auc")

    dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    dummy_proba = dummy.predict_proba(X_test)[:, 1]
    dummy_cv = cross_val_score(
        DummyClassifier(strategy="most_frequent"), X_train, y_train, cv=cv_splitter(), scoring="roc_auc"
    )
    lr = classification_metrics(y_test, proba)
    lr["cv_roc_auc_mean"] = float(cv_auc.mean())
    lr["cv_roc_auc_std"] = float(cv_auc.std())
    lr["cv_roc_auc_folds"] = [float(x) for x in cv_auc]
    base = classification_metrics(y_test, dummy_proba)
    base["cv_roc_auc_mean"] = float(dummy_cv.mean())
    base["cv_roc_auc_std"] = float(dummy_cv.std())
    cm = confusion_matrix(y_test, (proba >= 0.5).astype(int))
    return pipe, proba, lr, base, cm


def out_of_fold_scores(df: pd.DataFrame) -> np.ndarray:
    """Churn probability for every customer from a model that never saw that customer."""
    return cross_val_predict(
        build_pipeline(), df[FEATURES], df[TARGET], cv=cv_splitter(), method="predict_proba"
    )[:, 1]


def assign_tier(proba) -> pd.Series:
    p = pd.Series(np.asarray(proba))
    return pd.cut(
        p,
        bins=[-np.inf, MEDIUM_CUTOFF, HIGH_CUTOFF, np.inf],
        labels=["Low", "Medium", "High"],
        right=False,
    ).astype(str)


def tier_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Customers, actual churn rate and monthly revenue per risk tier."""
    g = df.groupby("risk_tier")
    out = pd.DataFrame(
        {
            "customers": g.size(),
            "churned": g["churn_flag"].sum(),
            "churn_rate": g["churn_flag"].mean(),
            "monthly_revenue": g["monthly_charges"].sum(),
            "churned_monthly_revenue": g.apply(
                lambda x: x.loc[x["churn_flag"] == 1, "monthly_charges"].sum(), include_groups=False
            ),
            "active_monthly_revenue": g.apply(
                lambda x: x.loc[x["churn_flag"] == 0, "monthly_charges"].sum(), include_groups=False
            ),
        }
    )
    return out.reindex(["Low", "Medium", "High"])


def coefficient_table(pipe: Pipeline) -> pd.DataFrame:
    """Coefficients as odds ratios with plain-language interpretation."""
    prep = pipe.named_steps["prep"]
    coefs = pipe.named_steps["model"].coef_[0]
    names = prep.get_feature_names_out()
    cat_enc = prep.named_transformers_["cat"]
    scaler = prep.named_transformers_["num"]
    reference = {
        col: cats[0] for col, cats in zip(CATEGORICAL, cat_enc.categories_)
    }
    scale = dict(zip(NUMERIC, scaler.scale_))
    rows = []
    for name, coef in zip(names, coefs):
        kind, rest = name.split("__", 1)
        odds = float(np.exp(coef))
        if kind == "cat":
            col = next(c for c in CATEGORICAL if rest.startswith(c + "_"))
            level = rest[len(col) + 1:]
            label = f"{col} = {level}"
            basis = f"vs {reference[col]}"
        elif kind == "num":
            label = rest
            basis = f"per +1 SD ({scale[rest]:,.1f})"
        else:
            label = rest
            basis = "1 vs 0"
        change = (odds - 1) * 100
        if odds >= 2:
            effect = f"odds of churn are {odds:.1f} times as high"
        else:
            effect = f"odds of churn {abs(change):.0f}% {'higher' if change >= 0 else 'lower'}"
        text = f"{label}, {basis}: {effect} (odds ratio {odds:.2f}), other features held constant"
        rows.append(
            {"feature": label, "comparison": basis, "coefficient": float(coef),
             "odds_ratio": odds, "interpretation": text}
        )
    out = pd.DataFrame(rows)
    out["abs_coef"] = out["coefficient"].abs()
    return out.sort_values("abs_coef", ascending=False).drop(columns="abs_coef").reset_index(drop=True)
