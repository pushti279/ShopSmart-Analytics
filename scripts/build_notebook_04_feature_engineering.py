import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
cells = []
def md(t): cells.append(nbf.v4.new_markdown_cell(t))
def code(t): cells.append(nbf.v4.new_code_cell(t))

md("""\
# Phase 4 — Feature Engineering (Customer-Level)
### ShopSmart Analytics

**Business Question:** What customer-level behavioural signals do we need
in order to run RFM, clustering, CLV, and churn models in the next four
phases?

**Methodology:** Aggregate the cleaned, line-item-level transaction table
(Phase 2 output) up to one row per customer, engineering the full feature
set that all downstream models will share — this avoids recomputing the
same aggregations five different ways in five different notebooks.
""")

code("""\
import pandas as pd
import numpy as np

df = pd.read_csv("../data/processed/cleaned_retail_data.csv", parse_dates=["InvoiceDate"])
sales = df[~df["IsCancelled"]].copy()
snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)
print(f"Snapshot date (for Recency calculations): {snapshot_date.date()}")
""")

md("## 4.1 Core Transaction Aggregates")
code("""\
def build_customer_features(sales: pd.DataFrame, df_all: pd.DataFrame, snapshot_date) -> pd.DataFrame:
    \"\"\"Aggregate line-item transactions into one row per customer.

    Args:
        sales: non-cancelled transaction line items.
        df_all: full transaction set (sales + cancellations) for the same customers.
        snapshot_date: reference date for Recency calculations.

    Returns:
        Customer-level feature DataFrame indexed by CustomerID.
    \"\"\"
    g = sales.groupby("CustomerID")

    feat = g.agg(
        Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
        Frequency=("Invoice", "nunique"),
        Monetary=("TotalAmount", "sum"),
        FirstPurchase=("InvoiceDate", "min"),
        LastPurchase=("InvoiceDate", "max"),
        AvgOrderValue=("TotalAmount", lambda x: x.sum() / sales.loc[x.index, "Invoice"].nunique()),
        DistinctProducts=("StockCode", "nunique"),
        TotalUnits=("Quantity", "sum"),
        CountriesUsed=("Country", "nunique"),
        PrimaryCountry=("Country", lambda x: x.mode().iat[0]),
    )

    feat["TenureDays"] = (feat["LastPurchase"] - feat["FirstPurchase"]).dt.days
    feat["AvgDaysBetweenOrders"] = np.where(
        feat["Frequency"] > 1, feat["TenureDays"] / (feat["Frequency"] - 1), np.nan
    )
    feat["AvgBasketSize"] = feat["TotalUnits"] / feat["Frequency"]

    # cancellation rate uses the full transaction set (sales + cancellations)
    cancel_counts = df_all[df_all["IsCancelled"]].groupby("CustomerID")["Invoice"].nunique()
    total_invoice_counts = df_all.groupby("CustomerID")["Invoice"].nunique()
    feat["CancellationRate"] = (cancel_counts / total_invoice_counts).reindex(feat.index).fillna(0.0)

    return feat.reset_index()

customer_features = build_customer_features(sales, df, snapshot_date)
customer_features.head()
""")

md("""\
**Business Insight:** Beyond Recency/Frequency/Monetary, `CancellationRate`
and `AvgDaysBetweenOrders` are the two features that will matter most for
churn detection in Phase 8 — a customer whose order cadence is
slowing down, or whose return rate is climbing, is showing risk before
Recency alone would flag them.
""")

md("## 4.2 Feature Distributions & Sanity Checks")
code("""\
print(customer_features.shape)
customer_features[["Recency","Frequency","Monetary","AvgOrderValue","TenureDays",
                    "AvgDaysBetweenOrders","AvgBasketSize","CancellationRate"]].describe().round(2)
""")

code("""\
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme(style="whitegrid")

fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
sns.histplot(customer_features["Recency"], bins=40, ax=axes[0], color="#4C72B0")
axes[0].set_title("Recency (days since last order)")
sns.histplot(customer_features["Frequency"].clip(upper=customer_features['Frequency'].quantile(0.95)), bins=30, ax=axes[1], color="#DD8452")
axes[1].set_title("Frequency (orders, 95th pct capped)")
sns.histplot(customer_features["Monetary"].clip(upper=customer_features['Monetary'].quantile(0.95)), bins=30, ax=axes[2], color="#55A868")
axes[2].set_title("Monetary (£, 95th pct capped)")
plt.tight_layout()
plt.savefig("../assets/screenshots/04_rfm_raw_distributions.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("""\
**Interpretation:** All three core variables are right-skewed, as expected
for retail spend data — a small number of customers order very frequently
and spend heavily. This skew is exactly why Phase 5 uses **quintile-based
scoring** rather than raw-value thresholds: quintiles rank customers
relative to each other regardless of the skew, so a handful of extreme
outliers can't distort every other customer's segment.
""")

md("## 4.3 Save Customer Feature Table")
code("""\
customer_features.to_csv("../data/processed/customer_features.csv", index=False)
print(f"Saved customer_features.csv: {customer_features.shape[0]:,} customers x {customer_features.shape[1]} features")
customer_features.columns.tolist()
""")

md("""\
**Executive Recommendation:** This feature table is the single source of
truth for every customer-level phase from here forward (RFM, clustering,
CLV, churn) — one aggregation logic, reused everywhere, so a segment a
marketer sees in the RFM notebook, the clustering notebook, and the
dashboard are all guaranteed to be counting the same thing the same way.
""")

nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
                   "language_info": {"name":"python","version":"3.12"}}
with open("notebooks/04_feature_engineering.ipynb","w") as f: nbf.write(nb, f)
client = NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata":{"path":"notebooks/"}})
client.execute()
with open("notebooks/04_feature_engineering.ipynb","w") as f: nbf.write(nb, f)
print("Phase 4 notebook built & executed.")
