"""Shared paths, constants and helpers for the Telco churn project."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
CLEAN_CSV = PROJECT_ROOT / "data" / "processed" / "telco_clean.csv"
SCORED_CSV = PROJECT_ROOT / "data" / "processed" / "telco_scored.csv"
TEST_PRED_CSV = PROJECT_ROOT / "data" / "processed" / "test_predictions.csv"
DB_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn.db"
METRICS_JSON = PROJECT_ROOT / "reports" / "metrics.json"
COEF_CSV = PROJECT_ROOT / "reports" / "model_coefficients.csv"
TABLEAU_CSV = PROJECT_ROOT / "tableau" / "data" / "telco_churn_scored.csv"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
SQL_DIR = PROJECT_ROOT / "sql"
DASHBOARD_HTML = PROJECT_ROOT / "dashboard" / "telco_churn_dashboard.html"

RANDOM_STATE = 42

ADDON_COLUMNS = [
    "online_security",
    "online_backup",
    "device_protection",
    "tech_support",
    "streaming_tv",
    "streaming_movies",
]

TENURE_BANDS = ["0-12 months", "13-24 months", "25-48 months", "49-60 months", "61-72 months"]
TIER_ORDER = ["Low", "Medium", "High"]

# Colour palette used by every chart in the project.
NAVY = "#1c5cab"
RED = "#b5473a"
GREY = "#8c96a3"
LIGHT = "#d9dee5"
PALETTE = {"base": NAVY, "churn": RED, "neutral": GREY, "light": LIGHT}
TIER_COLORS = {"Low": "#86b6ef", "Medium": "#2a78d6", "High": "#104281"}  # one-hue ordinal ramp


def ensure_src_on_path():
    """Allow notebooks and isolated-mode scripts to import sibling modules."""
    src = str(Path(__file__).resolve().parent)
    if src not in sys.path:
        sys.path.insert(0, src)
