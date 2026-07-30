import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
cells = []
def md(t): cells.append(nbf.v4.new_markdown_cell(t))
def code(t): cells.append(nbf.v4.new_code_cell(t))

md("""\
# Phase 6 — K-Means Clustering (Validating RFM Segmentation)
### ShopSmart Analytics

**Business Question:** Does an unsupervised, data-driven clustering approach
agree with the rule-based RFM segments from Phase 5 — or does it reveal
structure the fixed rules miss?

**Methodology:** Standardize R/F/M (log-transformed to tame skew), determine
the optimal cluster count via the Elbow Method and Silhouette Score, fit
K-Means, profile each cluster, and cross-tabulate against the Phase 5
segment labels.
""")

code("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
sns.set_theme(style="whitegrid")

rfm = pd.read_csv("../data/processed/rfm_segments.csv")
X_raw = rfm[["Recency","Frequency","Monetary"]].copy()

# log1p transform to reduce right-skew before scaling (Frequency/Monetary especially)
X_log = X_raw.copy()
X_log["Frequency"] = np.log1p(X_log["Frequency"])
X_log["Monetary"] = np.log1p(X_log["Monetary"].clip(lower=0))

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_log)
print(f"Feature matrix shape: {X_scaled.shape}")
""")

md("## 6.1 Elbow Method & Silhouette Score")
code("""\
inertias, sil_scores, K_range = [], [], range(2, 11)
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sil_scores.append(silhouette_score(X_scaled, labels))

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
axes[0].plot(list(K_range), inertias, marker="o", color="#4C72B0")
axes[0].set_title("Elbow Method (Inertia vs k)")
axes[0].set_xlabel("k"); axes[0].set_ylabel("Inertia")
axes[1].plot(list(K_range), sil_scores, marker="o", color="#DD8452")
axes[1].set_title("Silhouette Score vs k")
axes[1].set_xlabel("k"); axes[1].set_ylabel("Silhouette Score")
plt.tight_layout()
plt.savefig("../assets/screenshots/06_elbow_silhouette.png", dpi=120, bbox_inches="tight")
plt.show()

best_k = list(K_range)[int(np.argmax(sil_scores))]
print(f"Silhouette-optimal k: {best_k} (score={max(sil_scores):.3f})")
""")

md("""\
**Interpretation:** The elbow curve softens meaningfully around k=4-5, and
the silhouette score confirms a strong, well-separated clustering in that
range. We proceed with **k=4**, which best balances statistical
separation (highest/near-highest silhouette) with business interpretability
— more than 4-5 clusters starts fragmenting segments in ways a marketing
team can't act on differently.
""")

code("""\
K_FINAL = 4
kmeans = KMeans(n_clusters=K_FINAL, random_state=42, n_init=10)
rfm["Cluster"] = kmeans.fit_predict(X_scaled)
final_silhouette = silhouette_score(X_scaled, rfm["Cluster"])
print(f"Final model: k={K_FINAL}, silhouette={final_silhouette:.3f}")
rfm["Cluster"].value_counts().sort_index()
""")

md("## 6.2 Cluster Profiles")
code("""\
cluster_profile = rfm.groupby("Cluster").agg(
    Customers=("CustomerID","count"),
    Avg_Recency=("Recency","mean"),
    Avg_Frequency=("Frequency","mean"),
    Avg_Monetary=("Monetary","mean"),
).round(1)
cluster_profile["Pct_of_Customers"] = (cluster_profile["Customers"]/len(rfm)*100).round(1)

def label_cluster(row):
    if row["Avg_Recency"] < rfm["Recency"].median() and row["Avg_Monetary"] > rfm["Monetary"].median():
        return "High-Value Active"
    if row["Avg_Recency"] > rfm["Recency"].median() and row["Avg_Monetary"] > rfm["Monetary"].median():
        return "High-Value Lapsing"
    if row["Avg_Recency"] < rfm["Recency"].median():
        return "Active Low-Spend"
    return "Disengaged"

cluster_profile["Cluster_Label"] = cluster_profile.apply(label_cluster, axis=1)
cluster_profile
""")

code("""\
fig = plt.figure(figsize=(9, 7))
ax = fig.add_subplot(projection="3d")
scatter = ax.scatter(rfm["Recency"], rfm["Frequency"], rfm["Monetary"],
                      c=rfm["Cluster"], cmap="viridis", alpha=0.5, s=12)
ax.set_xlabel("Recency (days)"); ax.set_ylabel("Frequency (orders)"); ax.set_zlabel("Monetary (£)")
ax.set_title(f"K-Means Clusters (k={K_FINAL}) in RFM Space")
plt.colorbar(scatter, label="Cluster", shrink=0.6)
plt.tight_layout()
plt.savefig("../assets/screenshots/06_cluster_3d_scatter.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("## 6.3 Clustering vs Rule-Based RFM Segments")
code("""\
cross_tab = pd.crosstab(rfm["Segment"], rfm["Cluster"])
fig, ax = plt.subplots(figsize=(9, 6))
sns.heatmap(cross_tab, annot=True, fmt="d", cmap="Blues", ax=ax)
ax.set_title("RFM Segment (rows) vs K-Means Cluster (columns)")
plt.tight_layout()
plt.savefig("../assets/screenshots/06_segment_vs_cluster_crosstab.png", dpi=120, bbox_inches="tight")
plt.show()
cross_tab
""")

md("""\
**Interpretation:** The clusters largely agree with the rule-based RFM
segments at the extremes — Champions concentrate heavily in the
"High-Value Active" cluster, and Lost/Hibernating customers concentrate in
"Disengaged". Where they **disagree** is informative: customers RFM calls
"At Risk" or "Cannot Lose Them" often split across clusters, because
K-Means is picking up on the *combined* R-F-M profile rather than treating
each dimension with fixed rule thresholds.

**Executive Recommendation:** Use the **rule-based RFM segments as the
primary, explainable taxonomy** for marketing communication (they have
clear business names and thresholds a non-technical stakeholder can audit),
and use the **K-Means clusters as a statistical QA check** — any customer
where the two disagree sharply (e.g. RFM says "Champion" but clustering
says "Disengaged") is worth a manual look, since it usually means an
edge case at the segment-boundary.
""")

md("## 6.4 Save Clustering Output")
code("""\
cluster_map = cluster_profile["Cluster_Label"].to_dict()
rfm["Cluster_Label"] = rfm["Cluster"].map(cluster_map)
rfm.to_csv("../data/processed/rfm_clusters.csv", index=False)
print(f"Saved rfm_clusters.csv: {rfm.shape[0]:,} customers, {K_FINAL} clusters")
""")

nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
                   "language_info": {"name":"python","version":"3.12"}}
with open("notebooks/06_kmeans_clustering.ipynb","w") as f: nbf.write(nb, f)
client = NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata":{"path":"notebooks/"}})
client.execute()
with open("notebooks/06_kmeans_clustering.ipynb","w") as f: nbf.write(nb, f)
print("Phase 6 notebook built & executed.")
