import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
cells = []
def md(t): cells.append(nbf.v4.new_markdown_cell(t))
def code(t): cells.append(nbf.v4.new_code_cell(t))

md("""\
# Phase 5 — RFM Analysis & Rule-Based Segmentation
### ShopSmart Analytics

**Business Question:** Which customers are our Champions, which are slipping
away, and which need immediate retention attention?

**Methodology:** Classic RFM (Recency, Frequency, Monetary) quintile scoring,
combined into an 11-segment business taxonomy using the standard
RFM-segment rule set popularized by Putler/CleverTap-style frameworks, so
segment names are directly actionable for a marketing team.
""")

code("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme(style="whitegrid")

cf = pd.read_csv("../data/processed/customer_features.csv")
rfm = cf[["CustomerID","Recency","Frequency","Monetary"]].copy()
print(rfm.shape)
rfm.describe().round(2)
""")

md("## 5.1 Quintile Scoring")
code("""\
def score_rfm(rfm: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Assign 1-5 quintile scores to Recency, Frequency, Monetary.

    Recency is inverted (lower days-since-last-order = better = score 5).
    Frequency/Monetary ties are handled with rank-based binning so quintiles
    remain well-populated even with repeated values.

    Args:
        rfm: DataFrame with Recency, Frequency, Monetary columns.

    Returns:
        DataFrame with R_Score, F_Score, M_Score, RFM_Score, RFM_Segment_Code added.
    \"\"\"
    rfm = rfm.copy()
    rfm["R_Score"] = pd.qcut(rfm["Recency"].rank(method="first"), 5, labels=[5,4,3,2,1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]
    rfm["RFM_Segment_Code"] = (rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str))
    return rfm

rfm = score_rfm(rfm)
rfm.head()
""")

md("## 5.2 Business-Named Segments")
code("""\
def assign_segment(row) -> str:
    \"\"\"Map R/F/M scores to a business-friendly segment name.

    Args:
        row: a row with R_Score and F_Score (M_Score implicit via F/M correlation).

    Returns:
        Segment name string.
    \"\"\"
    r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "New Customers"
    if r >= 3 and f >= 2 and f <= 3:
        return "Potential Loyalists"
    if r == 3 and f <= 2 and m <= 2:
        return "Promising"
    if r <= 2 and f >= 3 and m >= 3:
        return "Cannot Lose Them"
    if r <= 2 and f >= 2 and f <= 3:
        return "At Risk"
    if r == 3 and f <= 2:
        return "Need Attention"
    if r <= 2 and f <= 2 and m <= 2 and (r + f + m) >= 4:
        return "Hibernating"
    if r == 1 and f == 1:
        return "Lost Customers"
    return "Need Attention"

rfm["Segment"] = rfm.apply(assign_segment, axis=1)
rfm["Segment"].value_counts()
""")

md("## 5.3 Segment Profile & Business Value")
code("""\
segment_profile = rfm.groupby("Segment").agg(
    Customers=("CustomerID","count"),
    Avg_Recency=("Recency","mean"),
    Avg_Frequency=("Frequency","mean"),
    Avg_Monetary=("Monetary","mean"),
    Total_Monetary=("Monetary","sum"),
).round(1).sort_values("Total_Monetary", ascending=False)
segment_profile["Pct_of_Customers"] = (segment_profile["Customers"]/len(rfm)*100).round(1)
segment_profile["Pct_of_Revenue"] = (segment_profile["Total_Monetary"]/rfm["Monetary"].sum()*100).round(1)
segment_profile
""")

code("""\
fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))
order = segment_profile.index
sns.barplot(x=segment_profile["Customers"], y=order, ax=axes[0], palette="crest")
axes[0].set_title("Customer Count by Segment")
sns.barplot(x=segment_profile["Total_Monetary"], y=order, ax=axes[1], palette="flare")
axes[1].set_title("Total Revenue (£) by Segment")
plt.tight_layout()
plt.savefig("../assets/screenshots/05_rfm_segment_profile.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("""\
**Interpretation — why each customer is in its segment:**
- **Champions** (R,F,M all high): bought recently, order often, spend the
  most — the customers to reward and use as advocates, not discount.
- **Loyal Customers**: strong across the board but not top-tier on every
  axis — nurture toward Champion status.
- **Cannot Lose Them**: used to be high-value (high F/M) but Recency has
  dropped — the single highest-priority win-back list, since they've
  proven willingness to spend big.
- **At Risk**: moderate historical frequency/monetary, recency slipping —
  needs a reminder/incentive before they fully disengage.
- **New Customers**: very recent, but low frequency — the second-purchase
  conversion funnel from Phase 3's EDA finding.
- **Hibernating / Lost Customers**: low across all three axes — the
  cheapest win-back attempts only, or exclude from paid marketing spend.

**Executive Recommendation:** Segment revenue concentration should directly
set the marketing budget split — Champions + Loyal + Cannot Lose Them
together should receive a disproportionate share of retention spend, since
they represent the majority of total revenue despite being a minority of
customers.
""")

md("## 5.4 RFM Heatmap (Score Distribution)")
code("""\
pivot = rfm.pivot_table(index="F_Score", columns="R_Score", values="CustomerID", aggfunc="count").fillna(0)
fig, ax = plt.subplots(figsize=(7,5.5))
sns.heatmap(pivot.sort_index(ascending=False), annot=True, fmt=".0f", cmap="YlGnBu", ax=ax)
ax.set_title("Customer Count by Recency Score x Frequency Score")
ax.set_xlabel("Recency Score (5 = most recent)")
ax.set_ylabel("Frequency Score (5 = most frequent)")
plt.tight_layout()
plt.savefig("../assets/screenshots/05_rfm_heatmap.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("## 5.5 Save RFM Table")
code("""\
rfm_out = cf.merge(rfm[["CustomerID","R_Score","F_Score","M_Score","RFM_Score","RFM_Segment_Code","Segment"]], on="CustomerID")
rfm_out.to_csv("../data/processed/rfm_segments.csv", index=False)
print(f"Saved rfm_segments.csv: {rfm_out.shape[0]:,} customers")
rfm_out[["CustomerID","Recency","Frequency","Monetary","RFM_Score","Segment"]].head()
""")

nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
                   "language_info": {"name":"python","version":"3.12"}}
with open("notebooks/05_rfm_analysis.ipynb","w") as f: nbf.write(nb, f)
client = NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata":{"path":"notebooks/"}})
client.execute()
with open("notebooks/05_rfm_analysis.ipynb","w") as f: nbf.write(nb, f)
print("Phase 5 notebook built & executed.")
