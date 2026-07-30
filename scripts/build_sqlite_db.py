"""
Rebuilds sql/shopsmart.db from the Phase 2-8 notebook outputs in
data/processed/. Run this after re-generating those CSVs (or after cloning
the repo and running the notebooks yourself) to get a fresh, queryable
database for the sql/queries/*.sql scripts.

Usage:
    python scripts/build_sqlite_db.py
"""
import pandas as pd
import sqlite3
import os

def main():
    os.makedirs("sql", exist_ok=True)
    conn = sqlite3.connect("sql/shopsmart.db")

    df = pd.read_csv("data/processed/cleaned_retail_data.csv", parse_dates=["InvoiceDate"])
    rfm = pd.read_csv("data/processed/rfm_clusters.csv")
    clv = pd.read_csv("data/processed/customer_clv.csv")
    churn = pd.read_csv("data/processed/churn_scores.csv")

    df.to_sql("transactions", conn, if_exists="replace", index=False)
    rfm.to_sql("rfm_segments", conn, if_exists="replace", index=False)
    clv[["CustomerID", "Historical_CLV", "Predictive_CLV"]].to_sql(
        "customer_clv", conn, if_exists="replace", index=False
    )
    churn[["CustomerID", "Churn_Probability", "Churn_Risk_Tier"]].to_sql(
        "churn_scores", conn, if_exists="replace", index=False
    )

    cur = conn.cursor()
    cur.execute("CREATE INDEX IF NOT EXISTS idx_txn_customer ON transactions(CustomerID)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_txn_invoice ON transactions(Invoice)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_txn_date ON transactions(InvoiceDate)")
    conn.commit()
    conn.close()
    print("sql/shopsmart.db rebuilt successfully.")

if __name__ == "__main__":
    main()
