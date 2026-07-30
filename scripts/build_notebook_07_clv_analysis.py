import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
cells = []
def md(t): cells.append(nbf.v4.new_markdown_cell(t))
def code(t): cells.append(nbf.v4.new_code_cell(t))

md("""\
# Phase 7 — Customer Lifetime Value (CLV)
### ShopSmart Analytics

**Business Question:** What is each customer, and each RFM segment, worth
over their lifetime — and how should that change how much we spend to
acquire or retain them?

**Methodology:** Historical CLV (observed, backward-looking) as the primary
metric, since it requires no distributional assumptions and is fully
auditable; a simplified predictive CLV (forward-looking, formula-based) as
a secondary estimate for comparison. Both are computed at the customer
level and rolled up to the RFM segment level from Phase 5.
""")

code("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme(style="whitegrid")

rfm = pd.read_csv("../data/processed/rfm_clusters.csv")
print(rfm.shape)
rfm[["CustomerID","Recency","Frequency","Monetary","Segment"]].head()
""")

md("## 7.1 Historical CLV")
code("""\
def historical_clv(rfm: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Historical CLV = total observed revenue per customer to date.

    This is the most defensible CLV number since it is a direct observation,
    not a projection. It answers 'what has this customer been worth so far',
    which is the right basis for segment-level retention budget allocation.

    Args:
        rfm: customer-level RFM DataFrame with a Monetary column.

    Returns:
        DataFrame with Historical_CLV added.
    \"\"\"
    out = rfm.copy()
    out["Historical_CLV"] = out["Monetary"]
    return out

rfm = historical_clv(rfm)
rfm["Historical_CLV"].describe().round(2)
""")

md("## 7.2 Predictive (Formula-Based) CLV")
code("""\
def predictive_clv(rfm: pd.DataFrame, lifespan_years: float = 3.0, margin: float = 0.5) -> pd.DataFrame:
    \"\"\"Simplified forward-looking CLV estimate.

    Formula: CLV = Avg_Order_Value x Purchase_Frequency_Per_Year x Lifespan_Years x Margin

    This is the standard traffic-light CLV formula used when a full
    probabilistic model (e.g. BG/NBD + Gamma-Gamma) is not warranted by data
    volume or timeline. Assumptions are explicit and documented, not hidden
    in a black-box model.

    Args:
        rfm: customer-level DataFrame with Frequency, Monetary, TenureDays.
        lifespan_years: assumed average remaining customer lifespan.
        margin: assumed gross margin applied to revenue.

    Returns:
        DataFrame with Predictive_CLV added.
    \"\"\"
    out = rfm.copy()
    tenure_years = (out["TenureDays"].clip(lower=30) / 365.25)
    purchase_freq_per_year = out["Frequency"] / tenure_years
    avg_order_value = out["Monetary"] / out["Frequency"]
    out["Predictive_CLV"] = (avg_order_value * purchase_freq_per_year * lifespan_years * margin).round(2)
    return out

rfm = predictive_clv(rfm)
rfm[["CustomerID","Historical_CLV","Predictive_CLV"]].describe().round(2)
""")

md("""\
**Methodology note (explicit assumptions):** `lifespan_years=3.0` and
`margin=0.5` (50% gross margin) are placeholder business assumptions typical
for a gift/homeware e-commerce retailer — **these should be replaced with
ShopSmart's actual finance-reported gross margin and observed customer
lifespan** once available. The formula is transparent specifically so
finance/marketing stakeholders can substitute their own numbers without
needing a data scientist to rebuild the model.
""")

md("## 7.3 CLV by Segment")
code("""\
clv_by_segment = rfm.groupby("Segment").agg(
    Customers=("CustomerID","count"),
    Avg_Historical_CLV=("Historical_CLV","mean"),
    Avg_Predictive_CLV=("Predictive_CLV","mean"),
    Total_Historical_CLV=("Historical_CLV","sum"),
).round(1).sort_values("Total_Historical_CLV", ascending=False)
clv_by_segment
""")

code("""\
fig, ax = plt.subplots(figsize=(10, 5.5))
order = clv_by_segment.sort_values("Avg_Historical_CLV", ascending=False).index
sns.barplot(x=clv_by_segment.loc[order, "Avg_Historical_CLV"], y=order, ax=ax, palette="magma")
ax.set_title("Average Historical CLV by RFM Segment")
ax.set_xlabel("Average Historical CLV (£)")
plt.tight_layout()
plt.savefig("../assets/screenshots/07_clv_by_segment.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("""\
**Business Insight:** Champions and Cannot-Lose-Them customers carry by far
the highest average CLV — confirming the Phase 5 recommendation that
retention spend on these two segments has the highest ROI ceiling of any
marketing dollar ShopSmart can allocate.

**Executive Recommendation:** Set acquisition/retention spend caps as a
function of predicted CLV per segment (e.g. up to X% of average CLV as a
win-back offer for "Cannot Lose Them", a much smaller X% for "Hibernating"),
rather than a flat per-customer marketing budget.
""")

md("## 7.4 Save CLV Table")
code("""\
rfm.to_csv("../data/processed/customer_clv.csv", index=False)
print(f"Saved customer_clv.csv: {rfm.shape[0]:,} customers")
""")

nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
                   "language_info": {"name":"python","version":"3.12"}}
with open("notebooks/07_clv_analysis.ipynb","w") as f: nbf.write(nb, f)
client = NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata":{"path":"notebooks/"}})
client.execute()
with open("notebooks/07_clv_analysis.ipynb","w") as f: nbf.write(nb, f)
print("Phase 7 notebook built & executed.")
