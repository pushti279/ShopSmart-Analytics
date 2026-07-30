"""
ShopSmart Analytics — Streamlit App (Phase 11)

Self-serve customer segmentation & loyalty intelligence tool. Upload any
Online-Retail-II-shaped transaction CSV and get cleaning, RFM scoring,
segmentation, CLV, and AI-generated recommendations, all in the browser.

Run:
    streamlit run streamlit_app/app.py
"""
import io
import sys
from pathlib import Path

import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.pipeline import (
    load_and_standardize,
    clean_transactions,
    build_customer_features,
    score_rfm,
    compute_clv,
)
from src.recommendations import get_recommendation, build_recommendation_table

st.set_page_config(page_title="ShopSmart Analytics", page_icon="📊", layout="wide")
sns.set_theme(style="whitegrid")

SEGMENT_COLORS = {
    "Champions": "#D4AF37", "Loyal Customers": "#2E7D32", "Potential Loyalists": "#1565C0",
    "New Customers": "#00838F", "Promising": "#6A1B9A", "Need Attention": "#EF6C00",
    "At Risk": "#E65100", "Cannot Lose Them": "#B71C1C", "Hibernating": "#616161",
    "Lost Customers": "#212121",
}

st.title("📊 ShopSmart Analytics")
st.caption("Customer Segmentation & Loyalty Intelligence — RFM · K-Means · CLV · Churn Risk · AI Recommendations")

with st.sidebar:
    st.header("1. Upload Data")
    uploaded = st.file_uploader(
        "Upload a retail transaction CSV",
        type=["csv"],
        help="Expected columns: Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country",
    )
    use_sample = st.checkbox("Use bundled sample dataset instead", value=uploaded is None)
    st.divider()
    st.header("2. CLV Assumptions")
    lifespan_years = st.slider("Assumed customer lifespan (years)", 1.0, 5.0, 3.0, 0.5)
    margin = st.slider("Assumed gross margin", 0.1, 0.9, 0.5, 0.05)


@st.cache_data(show_spinner=False)
def run_pipeline(file_bytes: bytes, lifespan_years: float, margin: float):
    raw = load_and_standardize(io.BytesIO(file_bytes))
    known_df, guest_df, audit = clean_transactions(raw)
    features = build_customer_features(known_df)
    rfm = score_rfm(features)
    rfm = compute_clv(rfm, lifespan_years=lifespan_years, margin=margin)
    return known_df, guest_df, rfm, audit


data_source = None
if uploaded is not None and not use_sample:
    data_source = uploaded.getvalue()
elif use_sample:
    sample_path = Path(__file__).resolve().parent.parent / "data" / "raw" / "sample_online_retail_II.csv"
    if sample_path.exists():
        data_source = sample_path.read_bytes()
    else:
        st.warning("Sample dataset not found. Please upload a file.")

if data_source is None:
    st.info("Upload a CSV in the sidebar, or check 'Use bundled sample dataset' to try it out.")
    st.stop()

with st.spinner("Cleaning data, computing RFM, scoring segments..."):
    try:
        known_df, guest_df, rfm, audit = run_pipeline(data_source, lifespan_years, margin)
    except ValueError as e:
        st.error(str(e))
        st.stop()

tab_overview, tab_segments, tab_customer, tab_recommend, tab_download = st.tabs(
    ["📈 Overview", "🧩 Segments", "🔍 Customer Lookup", "🤖 AI Recommendations", "⬇️ Download"]
)

with tab_overview:
    st.subheader("Data Quality Summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows Loaded", f"{audit['initial_rows']:,}")
    c2.metric("Duplicates Removed", f"{audit['duplicates_removed']:,}")
    c3.metric("Guest Rows Excluded", f"{audit['guest_rows_excluded']:,}")
    c4.metric("Clean Customer Rows", f"{audit['final_rows']:,}")

    st.subheader("Business KPIs")
    sales = known_df[~known_df["IsCancelled"]]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"£{sales['TotalAmount'].sum():,.0f}")
    k2.metric("Customers", f"{rfm.shape[0]:,}")
    aov = sales.groupby("Invoice")["TotalAmount"].sum().mean()
    k3.metric("Avg Order Value", f"£{aov:,.2f}")
    k4.metric("Avg Historical CLV", f"£{rfm['Historical_CLV'].mean():,.0f}")

    st.subheader("Monthly Revenue Trend")
    monthly = sales.set_index("InvoiceDate").resample("ME")["TotalAmount"].sum()
    fig, ax = plt.subplots(figsize=(10, 3.5))
    monthly.plot(ax=ax, marker="o", color="#4C72B0")
    ax.set_ylabel("Revenue (£)")
    st.pyplot(fig)

with tab_segments:
    st.subheader("Segment Distribution")
    seg_counts = rfm["Segment"].value_counts()
    col1, col2 = st.columns([1, 1])
    with col1:
        fig, ax = plt.subplots(figsize=(6, 5))
        colors = [SEGMENT_COLORS.get(s, "#888") for s in seg_counts.index]
        ax.pie(seg_counts.values, labels=seg_counts.index, autopct="%1.0f%%", colors=colors,
               textprops={"fontsize": 8})
        ax.set_title("Customers by Segment")
        st.pyplot(fig)
    with col2:
        seg_summary = rfm.groupby("Segment").agg(
            Customers=("CustomerID", "count"),
            Avg_Recency=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary=("Monetary", "mean"),
            Total_CLV=("Historical_CLV", "sum"),
        ).round(1).sort_values("Total_CLV", ascending=False)
        st.dataframe(seg_summary, use_container_width=True)

    st.subheader("Revenue Concentration")
    fig, ax = plt.subplots(figsize=(10, 4))
    seg_rev = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=False)
    ax.bar(seg_rev.index, seg_rev.values, color=[SEGMENT_COLORS.get(s, "#888") for s in seg_rev.index])
    ax.set_ylabel("Total Monetary Value (£)")
    plt.xticks(rotation=30, ha="right")
    st.pyplot(fig)

with tab_customer:
    st.subheader("Look Up a Customer")
    cust_id = st.selectbox("Customer ID", options=rfm["CustomerID"].astype(str).tolist())
    row = rfm[rfm["CustomerID"].astype(str) == cust_id].iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Segment", row["Segment"])
    c2.metric("Recency (days)", int(row["Recency"]))
    c3.metric("Frequency (orders)", int(row["Frequency"]))
    c4.metric("Monetary (£)", f"{row['Monetary']:,.0f}")
    c5, c6 = st.columns(2)
    c5.metric("Historical CLV", f"£{row['Historical_CLV']:,.0f}")
    c6.metric("Predictive CLV", f"£{row['Predictive_CLV']:,.0f}")

with tab_recommend:
    st.subheader("AI-Generated Segment Recommendations")
    selected_segment = st.selectbox("Choose a segment", options=sorted(rfm["Segment"].unique()))
    rec = get_recommendation(selected_segment)
    for label, key in [
        ("📣 Marketing Strategy", "marketing_strategy"),
        ("✉️ Email Campaign", "email_campaign"),
        ("🎟️ Coupon Recommendation", "coupon_recommendation"),
        ("🔁 Retention Strategy", "retention_strategy"),
        ("🔗 Cross-Sell Ideas", "cross_sell"),
        ("⬆️ Upsell Opportunity", "upsell"),
        ("💼 Executive Recommendation", "business_recommendation"),
    ]:
        st.markdown(f"**{label}:** {rec[key]}")

    st.divider()
    st.subheader("All Segment Playbooks")
    st.dataframe(build_recommendation_table(sorted(rfm["Segment"].unique())), use_container_width=True)

with tab_download:
    st.subheader("Download Results")
    csv_buf = rfm.to_csv(index=False).encode("utf-8")
    st.download_button("Download Full RFM + CLV Report (CSV)", csv_buf, "shopsmart_rfm_clv_report.csv", "text/csv")

    rec_table = build_recommendation_table(sorted(rfm["Segment"].unique()))
    rec_buf = rec_table.to_csv(index=False).encode("utf-8")
    st.download_button("Download Segment Recommendations (CSV)", rec_buf, "shopsmart_recommendations.csv", "text/csv")

st.divider()
st.caption("ShopSmart Analytics · Built with Streamlit, pandas, and scikit-learn · Portfolio project")
