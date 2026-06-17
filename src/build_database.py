"""Load the cleaned and scored data into a SQLite database for the SQL analysis.

Tables:
  customers        one row per customer (cleaned attributes and churn outcome)
  customer_scores  cross-validated churn probability and risk tier per customer

Run from the project folder:  python -I src/build_database.py
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

from common import DB_PATH, SCORED_CSV

SCORE_COLUMNS = ["customer_id", "churn_probability", "risk_tier"]


def main() -> None:
    scored = pd.read_csv(SCORED_CSV)
    customers = scored.drop(columns=["churn_probability", "risk_tier"])
    scores = scored[SCORE_COLUMNS]
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as con:
        customers.to_sql("customers", con, index=False)
        scores.to_sql("customer_scores", con, index=False)
        con.execute("CREATE UNIQUE INDEX idx_customers_id ON customers(customer_id)")
        con.execute("CREATE UNIQUE INDEX idx_scores_id ON customer_scores(customer_id)")
        n_c = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        n_s = con.execute("SELECT COUNT(*) FROM customer_scores").fetchone()[0]
    print(f"Wrote {DB_PATH.name}: customers={n_c:,} customer_scores={n_s:,}")


if __name__ == "__main__":
    main()
