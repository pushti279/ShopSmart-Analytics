# Phase 1 — Business Understanding

## ShopSmart Analytics: Customer Segmentation & Loyalty Intelligence

### 1. Business Context

ShopSmart is a UK-based online retailer selling predominantly gift and homeware
items to both individual consumers and small wholesale buyers across 40+
countries. Like most transactional e-commerce businesses, ShopSmart holds two
years of raw invoice-level data but has never converted it into a customer
intelligence layer. Marketing spend is undifferentiated, retention is not
actively managed, and there is no systematic way to identify which customers
are worth protecting, growing, or re-activating.

### 2. Business Problem

> "We know *what* customers bought. We do not know *who* our best customers
> are, who is about to churn, or what each customer segment is worth to us."

This is the classic gap between **transactional data** and **customer
intelligence** — and it is exactly the gap RFM analysis, clustering, and CLV
modeling are designed to close.

### 3. Business Objectives

| # | Objective | Why it matters |
|---|---|---|
| 1 | Segment customers by purchase behavior | Enables targeted, not blanket, marketing |
| 2 | Identify Champions & Loyal customers | Protect the revenue base — the top ~20% typically drive ~80% of revenue |
| 3 | Identify At Risk / Cannot-Lose-Them customers | Trigger win-back campaigns before revenue is lost silently |
| 4 | Estimate Customer Lifetime Value (CLV) | Justify acquisition cost and prioritize retention spend |
| 5 | Flag churn risk | Move from reactive to proactive retention |
| 6 | Deliver decision-ready dashboards & reports | Make the analysis usable by non-technical stakeholders |

### 4. Analytical Questions This Project Answers

1. What does the revenue trend look like month over month, and is it seasonal?
2. Which customers and countries generate the most revenue?
3. What is the natural distribution of Recency, Frequency, and Monetary value?
4. Which customer segments exist, and how large / valuable is each?
5. Does an unsupervised clustering approach (K-Means) validate or refine the
   rule-based RFM segments?
6. What is each customer's (and segment's) estimated lifetime value?
7. Which customers show early churn-risk signals?
8. What specific marketing action should be taken for each segment?

### 5. Success Criteria

- A clean, validated, analysis-ready transaction dataset with full data-quality
  audit trail.
- RFM scores and business-named segments for every customer.
- A clustering-based cross-check of those segments with statistically
  justified cluster counts (elbow + silhouette).
- CLV and churn-risk indicators at the customer level.
- SQL views answering the core KPIs a BI/analytics team would be asked for.
- An executive Power BI dashboard.
- A self-serve Streamlit app that runs the whole pipeline on a fresh upload.
- A written business report translating all of the above into recommendations.

### 6. Dataset

**Source:** [Online Retail II, UCI / Kaggle](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci)
**Grain:** one row per invoice line item
**Period:** 01-Dec-2009 → 09-Dec-2011 (2 full years, UK-based online retailer)
**Rows:** 1,067,371 · **Columns:** 8

| Column | Type | Description |
|---|---|---|
| Invoice | string | Invoice number. Prefix `C` = cancellation/return |
| StockCode | string | Product/item code |
| Description | string | Product name |
| Quantity | int | Units purchased (line item) |
| InvoiceDate | datetime | Date & time of the transaction |
| Price | float | Unit price (GBP) |
| Customer ID | float | Unique customer identifier (nullable — guest checkouts) |
| Country | string | Customer's country |

### 7. Known Data Quality Issues (identified during profiling, addressed in Phase 2)

- **243,007 rows (~22.8%)** have a missing `Customer ID` — these are
  non-attributable "guest" transactions and cannot be used in customer-level
  analysis (RFM/CLV require a known customer).
- **19,494 invoices** are prefixed `C` (cancellations), carrying negative
  quantities.
- **22,950 rows** have negative `Quantity` beyond cancellations (returns/data
  entry errors).
- **6,202 rows** have `Price == 0` (free items, data errors, or adjustments —
  e.g. codes like `POST`, `M`, `BANK CHARGES`, `DOT`).
- **5 rows** have negative `Price`.
- **34,335 fully duplicated rows**.
- **4,382 rows** missing `Description`.
- Extreme outliers exist on both `Quantity` (min −80,995, max 80,995) and
  `Price` (max ~£38,970), consistent with wholesale bulk orders and a small
  number of data-entry errors.

### 8. Scope & Assumptions

- Analysis is at the **customer** level; guest/anonymous transactions are
  excluded from RFM/CLV/segmentation but retained in overall revenue EDA
  where relevant.
- Cancellations are treated as legitimate business events (returns) and
  analyzed separately, not simply deleted, to preserve return-rate insight.
- "Today" for Recency calculations is defined as one day after the last
  transaction in the dataset (2011-12-10), simulating an analysis run at the
  end of the observed period.
- Currency is GBP throughout; no FX conversion is performed.

### 9. Deliverable Roadmap (this engagement)

1. ✅ Business Understanding *(this document)*
2. Data Cleaning & Validation
3. Exploratory Data Analysis
4. Feature Engineering
5. RFM Analysis & Rule-Based Segmentation
6. K-Means Clustering (validation of segments)
7. Customer Lifetime Value
8. Churn Risk Identification
9. SQL Business Analysis Layer
10. Power BI Executive Dashboard
11. Streamlit Application
12. AI-Generated Business Recommendations
13. Executive Business Report
14. GitHub Portfolio Packaging (README, resume bullets, interview prep)

Each phase is delivered as a standalone, reviewable artifact before moving to
the next.
