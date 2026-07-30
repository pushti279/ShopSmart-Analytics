"""
ShopSmart Analytics — core pipeline module.

Reusable, tested cleaning -> feature engineering -> RFM -> segmentation ->
CLV logic shared between the Streamlit app (Phase 11) and the analysis
notebooks (Phases 2, 4, 5, 7), so there is exactly one implementation of
each business rule.
"""
from __future__ import annotations

import logging
from typing import Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger("shopsmart_pipeline")
if not logger.handlers:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")


def load_and_standardize(file_or_path) -> pd.DataFrame:
    """Load a raw retail transaction CSV and standardize column names.

    Args:
        file_or_path: path or file-like object (e.g. Streamlit UploadedFile).

    Returns:
        Raw DataFrame with standardized column names.

    Raises:
        ValueError: if required columns are missing.
    """
    df = pd.read_csv(file_or_path, encoding="latin-1")
    df.columns = [c.strip().replace(" ", "") for c in df.columns]

    required = {"Invoice", "StockCode", "Quantity", "InvoiceDate", "Price", "CustomerID", "Country"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Uploaded file is missing required columns: {missing}")

    logger.info(f"Loaded raw data: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


def clean_transactions(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Run the full Phase-2 cleaning pipeline.

    Args:
        df: raw, standardized transaction DataFrame.

    Returns:
        Tuple of (known_customer_df, guest_df, audit_summary_dict).
    """
    audit = {"initial_rows": len(df)}

    df = df.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Invoice"] = df["Invoice"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    df["Country"] = df["Country"].astype(str).str.strip()
    if "Description" in df.columns:
        df["Description"] = df["Description"].astype(str).str.strip().str.upper()
    else:
        df["Description"] = "UNKNOWN"

    before = len(df)
    df = df.drop_duplicates()
    audit["duplicates_removed"] = before - len(df)

    df["IsCancelled"] = df["Invoice"].str.startswith("C")

    guest_mask = df["CustomerID"].isna()
    guest_df = df[guest_mask].copy()
    known_df = df[~guest_mask].copy()
    known_df["CustomerID"] = known_df["CustomerID"].astype(int).astype(str)
    audit["guest_rows_excluded"] = len(guest_df)
    audit["known_customer_rows"] = len(known_df)

    before = len(known_df)
    bad_price = known_df["Price"] <= 0
    known_df = known_df[~bad_price]
    bad_qty = (known_df["Quantity"] == 0) | ((known_df["Quantity"] < 0) & (~known_df["IsCancelled"]))
    known_df = known_df[~bad_qty]
    audit["invalid_price_qty_removed"] = before - len(known_df)

    known_df = _engineer_calendar_features(known_df)
    guest_df = _engineer_calendar_features(guest_df)

    audit["final_rows"] = len(known_df)
    logger.info(f"Cleaning complete: {audit}")
    return known_df, guest_df, audit


def _engineer_calendar_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add TotalAmount and calendar-derived features.

    Args:
        df: cleaned transaction DataFrame.

    Returns:
        DataFrame with engineered features added.
    """
    df = df.copy()
    df["TotalAmount"] = df["Quantity"] * df["Price"]
    df["InvoiceYear"] = df["InvoiceDate"].dt.year
    df["InvoiceMonth"] = df["InvoiceDate"].dt.month
    df["InvoiceDay"] = df["InvoiceDate"].dt.day
    df["Weekday"] = df["InvoiceDate"].dt.day_name()
    df["Quarter"] = df["InvoiceDate"].dt.quarter
    df["IsWeekend"] = df["InvoiceDate"].dt.dayofweek.isin([5, 6])
    return df


def build_customer_features(known_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate cleaned line items to one row per customer (Phase 4 logic).

    Args:
        known_df: cleaned, customer-attributable transaction DataFrame.

    Returns:
        Customer-level feature DataFrame.
    """
    sales = known_df[~known_df["IsCancelled"]].copy()
    snapshot_date = known_df["InvoiceDate"].max() + pd.Timedelta(days=1)

    g = sales.groupby("CustomerID")
    feat = g.agg(
        Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
        Frequency=("Invoice", "nunique"),
        Monetary=("TotalAmount", "sum"),
        FirstPurchase=("InvoiceDate", "min"),
        LastPurchase=("InvoiceDate", "max"),
        DistinctProducts=("StockCode", "nunique"),
        TotalUnits=("Quantity", "sum"),
    ).reset_index()

    feat["TenureDays"] = (feat["LastPurchase"] - feat["FirstPurchase"]).dt.days
    feat["AvgOrderValue"] = feat["Monetary"] / feat["Frequency"]
    feat["AvgBasketSize"] = feat["TotalUnits"] / feat["Frequency"]

    cancel_counts = known_df[known_df["IsCancelled"]].groupby("CustomerID")["Invoice"].nunique()
    total_counts = known_df.groupby("CustomerID")["Invoice"].nunique()
    feat["CancellationRate"] = (cancel_counts / total_counts).reindex(feat["CustomerID"]).fillna(0.0).values

    return feat


def score_rfm(features: pd.DataFrame) -> pd.DataFrame:
    """Assign 1-5 quintile RFM scores and business segment labels (Phase 5 logic).

    Args:
        features: customer-level feature DataFrame with Recency/Frequency/Monetary.

    Returns:
        DataFrame with R/F/M scores and Segment added.
    """
    rfm = features.copy()
    rfm["R_Score"] = pd.qcut(rfm["Recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]
    rfm["Segment"] = rfm.apply(_assign_segment, axis=1)
    return rfm


def _assign_segment(row) -> str:
    """Map R/F/M scores to a business-friendly segment name."""
    r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "New Customers"
    if r >= 3 and 2 <= f <= 3:
        return "Potential Loyalists"
    if r == 3 and f <= 2 and m <= 2:
        return "Promising"
    if r <= 2 and f >= 3 and m >= 3:
        return "Cannot Lose Them"
    if r <= 2 and 2 <= f <= 3:
        return "At Risk"
    if r == 3 and f <= 2:
        return "Need Attention"
    if r <= 2 and f <= 2 and m <= 2 and (r + f + m) >= 4:
        return "Hibernating"
    if r == 1 and f == 1:
        return "Lost Customers"
    return "Need Attention"


def compute_clv(rfm: pd.DataFrame, lifespan_years: float = 3.0, margin: float = 0.5) -> pd.DataFrame:
    """Add Historical and Predictive CLV columns (Phase 7 logic).

    Args:
        rfm: customer-level RFM DataFrame.
        lifespan_years: assumed average remaining customer lifespan.
        margin: assumed gross margin.

    Returns:
        DataFrame with Historical_CLV and Predictive_CLV added.
    """
    out = rfm.copy()
    out["Historical_CLV"] = out["Monetary"]
    tenure_years = (out["TenureDays"].clip(lower=30) / 365.25)
    purchase_freq_per_year = out["Frequency"] / tenure_years
    avg_order_value = out["Monetary"] / out["Frequency"]
    out["Predictive_CLV"] = (avg_order_value * purchase_freq_per_year * lifespan_years * margin).round(2)
    return out
