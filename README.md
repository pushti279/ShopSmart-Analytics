# ShopSmart Analytics
### Customer Segmentation & Loyalty Intelligence — RFM · K-Means · CLV · Churn Risk · SQL · Power BI · Streamlit

> An end-to-end analytics-consulting engagement, built in 14 phases on the
> real [Online Retail II](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci)
> dataset (1,067,371 transactions, 2 years, UK-based online retailer) —
> not a synthetic or toy dataset.

![Architecture](assets/screenshots/00_architecture_diagram.png)

---

## The Business Problem

> *"We know **what** customers bought. We don't know **who** our best
> customers are, who's about to churn, or what each customer is worth to us."*

ShopSmart Analytics closes that gap: it turns raw invoice-level transactions
into a customer intelligence layer — segments, lifetime value, and churn
risk — delivered the way a real analytics consulting engagement would ship
it: notebooks, SQL, a BI dashboard, a self-serve app, and an executive
report, not a single Kaggle-style notebook.

Full business case: [`docs/01_business_understanding.md`](docs/01_business_understanding.md)

## Headline Results

| Metric | Value |
|---|---|
| Raw transaction rows processed | 1,067,371 |
| Clean, customer-attributable rows | 797,815 |
| Customers analyzed | 5,878 |
| Total historical revenue (known customers) | £17,374,804 |
| **Revenue share from top 20% of customers** | **77.2%** |
| Customers who bought only once | 27.6% |
| Customers flagged **High Churn Risk** | 927 / 4,255 scored (21.8%) |
| Champions segment (top-value customers) | 1,289 customers |
| Cannot-Lose-Them segment (high-value, going quiet) | 617 customers |
| Churn model performance (Random Forest) | **ROC-AUC 0.823** |

## Architecture & Workflow

```
Raw CSV (1.07M rows)
      │
      ▼
Phase 2  Data Cleaning ─────────────► 797,815 clean rows
      │
      ▼
Phase 3  EDA  (revenue, seasonality, products, countries, Pareto)
      │
      ▼
Phase 4  Feature Engineering ───────► customer_features.csv (5,878 customers)
      │
      ▼
Phase 5  RFM Scoring & Segmentation ► rfm_clusters.csv (10 segments)
      │
      ├──► Phase 6  K-Means Clustering (validates segments statistically)
      │
      ▼
Phase 7  CLV (historical + predictive) ─► customer_clv.csv
      │
      ▼
Phase 8  Churn Risk (Random Forest, AUC 0.823) ─► churn_scores.csv
      │
      ├──► Phase 9   SQL layer (SQLite + 10 business queries)
      ├──► Phase 10  Power BI star-schema exports + DAX + wireframe
      ├──► Phase 11  Streamlit self-serve app (upload → segment → download)
      ├──► Phase 12  AI/rules-based recommendation engine per segment
      └──► Phase 13  Executive Business Report (.docx / .pdf)
```

## Repository Structure

```
├── docs/
│   └── 01_business_understanding.md    # Phase 1: business case, objectives, scope
├── notebooks/                            # Phases 2–8, fully executed with real outputs
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda.ipynb
│   ├── 04_feature_engineering.ipynb
│   ├── 05_rfm_analysis.ipynb
│   ├── 06_kmeans_clustering.ipynb
│   ├── 07_clv_analysis.ipynb
│   └── 08_churn_risk.ipynb
├── scripts/                              # Reproducible builders for every notebook + the SQLite DB
├── src/
│   ├── pipeline.py                       # Shared cleaning → RFM → CLV logic (used by the Streamlit app)
│   └── recommendations.py                # Segment playbook + optional live-AI recommendation
├── sql/
│   ├── schema.sql
│   ├── queries/                          # 10 business-question SQL scripts
│   └── query_validation_outputs.md       # Proof every query runs, real output samples
├── powerbi/
│   ├── README.md                         # Full build guide, DAX measures, panel layout
│   └── data_exports/                     # Ready-to-import star-schema CSVs
├── streamlit_app/
│   └── app.py                            # Self-serve web app (upload → clean → segment → download)
├── reports/
│   └── ShopSmart_Executive_Business_Report.{docx,pdf}
├── assets/screenshots/                   # Every chart, wireframe, and diagram used above
├── data/
│   ├── raw/                              # Full CSV gitignored; 5k-row sample included
│   └── processed/                        # Small derived CSVs committed; two large files gitignored
└── requirements.txt · LICENSE · .gitignore
```

## Technology Stack

**Analysis & ML:** Python, pandas, NumPy, scikit-learn (K-Means, Random Forest), SciPy
**Visualization:** Matplotlib, Seaborn
**Data layer:** SQLite, ANSI-standard SQL (CTEs, window functions)
**BI:** Power BI (star-schema exports + DAX; see the Mac note below)
**App:** Streamlit
**Report:** python-docx (Word), PDF export
**Notebook execution:** Jupyter, nbformat/nbclient (every notebook in this repo was executed end-to-end, not hand-typed with fake outputs)

## Key Insights

1. **Revenue is highly concentrated** — the top 20% of customers generate 77.2% of revenue, confirming this business is exactly the kind RFM/CLV segmentation is built for.
2. **27.6% of customers never come back after their first order** — the single largest lifetime-value lever available; Phase 12's "New Customers" and "Potential Loyalists" playbooks target this directly.
3. **617 "Cannot Lose Them" customers** are historically high-value and high-frequency but have gone quiet — this is the highest-ROI retention list in the business (Phase 5, Phase 13).
4. **A Random Forest churn model reaches 0.823 ROC-AUC** using only Recency/Frequency/Monetary-derived features — no external data needed (Phase 8).
5. **K-Means clustering (k=4, chosen via elbow + silhouette) statistically validates** the rule-based RFM segments rather than contradicting them (Phase 6).
6. Revenue is heavily **UK-concentrated (82.8%)**, and the business shows **zero weekend order volume**, suggesting a B2B-leaning customer base with a fulfilment-driven ordering cadence.

## Dashboard & Notebook Previews

| | |
|---|---|
| ![Monthly Revenue](assets/screenshots/03_monthly_revenue_trend.png) | ![RFM Heatmap](assets/screenshots/05_rfm_heatmap.png) |
| ![Elbow & Silhouette](assets/screenshots/06_elbow_silhouette.png) | ![Churn ROC](assets/screenshots/08_churn_roc_curve.png) |
| ![CLV by Segment](assets/screenshots/07_clv_by_segment.png) | ![Dashboard Wireframe](assets/screenshots/10_dashboard_wireframe.png) |

---

## Installation & Usage (macOS)

### 1. Prerequisites
- **Python 3.10+** — check with `python3 --version`. If missing: `brew install python3` (requires [Homebrew](https://brew.sh)).
- **Git** — usually preinstalled on Mac; check with `git --version`.

### 2. Get the project onto your Mac
```bash
# unzip the deliverable, then in Terminal:
cd ~/Downloads/shopsmart-analytics      # or wherever you unzipped it
```

### 3. Create a virtual environment (recommended)
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Add the full dataset
The 95MB raw CSV isn't committed to the repo (kept lightweight). Download
it from Kaggle and place it here:
```bash
# after downloading online_retail_II.csv from:
# https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci
cp ~/Downloads/online_retail_II.csv data/raw/online_retail_II.csv
```
*(A 5,000-row sample is already included at `data/raw/sample_online_retail_II.csv` if you just want to explore without downloading anything — the Streamlit app can run entirely on this sample.)*

### 6. Explore the notebooks
```bash
jupyter notebook notebooks/
```
Open any `.ipynb` — they already contain full outputs and charts from the
last real run, so you can read them without re-running anything. To
regenerate a notebook from scratch:
```bash
python scripts/build_notebook_05_rfm_analysis.py   # rebuilds notebooks/05_rfm_analysis.ipynb
```

### 7. Run the SQL layer
```bash
python scripts/build_sqlite_db.py                       # rebuilds sql/shopsmart.db from processed CSVs
sqlite3 sql/shopsmart.db < sql/queries/07_segment_kpis.sql
```
(No `sqlite3` command? It ships with macOS by default — check with `sqlite3 --version`.)

### 8. Run the Streamlit app
```bash
streamlit run streamlit_app/app.py
```
This opens automatically in your browser at `http://localhost:8501`. Check
**"Use bundled sample dataset"** in the sidebar for an instant demo, or
upload your own Online-Retail-II-shaped CSV.

### 9. Power BI on a Mac
Power BI Desktop is **Windows-only** — it will not install on macOS. Two
options, both covered in [`powerbi/README.md`](powerbi/README.md):
- **Power BI Service** (app.powerbi.com) — works in any Mac browser, free with a Microsoft/Office 365 account. Upload the 4 CSVs in `powerbi/data_exports/` directly.
- **Windows VM** (Parallels/UTM) if you want the full Desktop drag-and-drop authoring experience.
- **Or skip Power BI entirely** — the Streamlit app (step 8) reproduces every dashboard panel as an interactive web app that runs natively on Mac.

### 10. Read the executive report
Open `reports/ShopSmart_Executive_Business_Report.pdf` (or the `.docx`) directly — no setup needed.

---

## Publishing to GitHub

```bash
git init
git add .
git commit -m "ShopSmart Analytics: full 14-phase customer intelligence engagement"
git remote add origin https://github.com/<your-username>/shopsmart-analytics.git
git branch -M main
git push -u origin main
```
The `.gitignore` already excludes the two large data files (raw + cleaned,
~126MB combined) and the SQLite DB (~140MB), so this push stays fast and
under GitHub's file-size limits. Anyone cloning the repo can regenerate all
three locally in under 2 minutes using the scripts above.

---

## Resume Bullet Points

- Built an end-to-end customer analytics platform on 1M+ real e-commerce transactions, engineering RFM, CLV, and churn-risk features and segmenting 5,878 customers into 10 actionable business segments.
- Trained a Random Forest churn classifier (scikit-learn) achieving 0.823 ROC-AUC using a leakage-safe, time-based train/test split.
- Validated rule-based customer segments against unsupervised K-Means clustering (elbow method + silhouette score) to confirm segment integrity.
- Designed a 10-query SQL analytics layer (CTEs, window functions) and a star-schema data model for BI consumption, plus a Streamlit self-serve app used to operationalize segment recommendations.
- Quantified that the top 20% of customers drive 77% of revenue and that 27.6% of customers churn after one order, directly informing a retention-first marketing recommendation delivered in an executive report.

## Interview Questions This Project Prepares You For

1. **"Walk me through how you'd segment customers without labeled data."** → RFM quintile scoring + rule-based naming, cross-validated with K-Means (Phases 5–6).
2. **"How do you avoid data leakage in a churn model?"** → Time-based cutoff: features computed only from data before the cutoff, label observed in a holdout window after it (Phase 8).
3. **"Why not just use total spend to rank customers?"** → Recency and Frequency catch customers who *used to* spend a lot but have gone quiet (`Cannot Lose Them`) — Monetary alone would miss them entirely.
4. **"How would you productionize this?"** → `src/pipeline.py` is the single source of truth for cleaning/RFM/CLV logic, imported by both the analysis code and the Streamlit app — one implementation, not five copies.
5. **"How do you handle a dataset where 22.8% of rows have no customer ID?"** → Split into known-customer vs. guest transactions; guests are kept for revenue-level EDA but excluded from anything requiring identity (Phase 2).
6. **"Historical vs. predictive CLV — when do you use which?"** → Historical is transparent and audit-friendly for exec reporting; predictive projects forward value and is better for acquisition-spend decisions (Phase 7).

## Future Enhancements

- Swap the historical/formula-based CLV for a full BG/NBD + Gamma-Gamma probabilistic model (`lifetimes` library) for sharper forward-looking value estimates.
- Add a real product-affinity/market-basket analysis (association rules) to power the cross-sell recommendations in Phase 12 with actual co-purchase data instead of category heuristics.
- Wire the Streamlit app's "AI Recommendations" tab to a live LLM call (scaffolded in `src/recommendations.py::generate_ai_recommendation`, needs only an `ANTHROPIC_API_KEY`).
- Add a proper calendar dimension table to the Power BI model for true MoM/YoY DAX time intelligence.
- Containerize the Streamlit app (Dockerfile) for one-command deployment.

## License
MIT — see [LICENSE](LICENSE)

---
*Built by Stuti Gulati as a portfolio analytics-consulting engagement.*
