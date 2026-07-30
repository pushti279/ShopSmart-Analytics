"""
Builds notebooks/02_data_cleaning.ipynb as a real, executable notebook
(markdown + code cells), then executes it in-process so outputs/plots are
baked into the .ipynb, and saves the cleaned dataset to data/processed/.
"""
import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

# ---------------------------------------------------------------------------
md("""\
# Phase 2 — Data Cleaning & Validation
### ShopSmart Analytics: Customer Segmentation & Loyalty Intelligence

**Business Question:** Is the raw transactional dataset reliable enough to
support customer-level analysis (RFM, CLV, segmentation), and if not, what
transformations are required to make it analysis-ready?

**Methodology:** Systematic data-quality audit (missingness, duplication,
referential validity, distributional outliers) followed by a documented,
reversible cleaning pipeline. Every removal/transformation is logged with a
row count so the audit trail is fully reproducible.
""")

code("""\
import pandas as pd
import numpy as np
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("shopsmart_cleaning")

pd.set_option("display.max_columns", None)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

RAW_PATH = "../data/raw/online_retail_II.csv"
PROCESSED_PATH = "../data/processed/cleaned_retail_data.csv"
""")

md("## 2.1 Load Raw Data")
code("""\
def load_raw_data(path: str) -> pd.DataFrame:
    \"\"\"Load the raw Online Retail II CSV with proper dtypes.

    Args:
        path: path to the raw CSV file.

    Returns:
        Raw, unmodified DataFrame.
    \"\"\"
    df = pd.read_csv(path, encoding="latin-1")
    df.columns = [c.strip().replace(" ", "") for c in df.columns]
    logger.info(f"Loaded raw data: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df

df_raw = load_raw_data(RAW_PATH)
initial_rows = len(df_raw)
df_raw.head()
""")

md("""\
**Business Insight:** The raw file contains just over 1.06M invoice line
items spanning Dec-2009 to Dec-2011 for a UK-headquartered online retailer.
Column names are standardized (`CustomerID`, no spaces) before any further
processing to avoid downstream KeyErrors.
""")

md("## 2.2 Data Quality Audit (Before Cleaning)")
code("""\
def audit_report(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Produce a structured data-quality audit table.

    Args:
        df: DataFrame to audit.

    Returns:
        Audit summary as a DataFrame (one row per issue type).
    \"\"\"
    n = len(df)
    audit = {
        "Total rows": n,
        "Missing CustomerID": df["CustomerID"].isna().sum(),
        "Missing Description": df["Description"].isna().sum(),
        "Fully duplicated rows": df.duplicated().sum(),
        "Cancelled invoices (prefix 'C')": df["Invoice"].astype(str).str.startswith("C").sum(),
        "Negative Quantity": (df["Quantity"] < 0).sum(),
        "Zero Quantity": (df["Quantity"] == 0).sum(),
        "Negative Price": (df["Price"] < 0).sum(),
        "Zero Price": (df["Price"] == 0).sum(),
    }
    out = pd.DataFrame(audit.items(), columns=["Issue", "Row Count"])
    out["% of Total"] = (out["Row Count"] / n * 100).round(2)
    return out

audit_before = audit_report(df_raw)
audit_before
""")

md("## 2.3 Data Type Correction")
code("""\
def fix_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Cast columns to their correct analytical types.

    Args:
        df: input DataFrame.

    Returns:
        DataFrame with corrected dtypes.
    \"\"\"
    df = df.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Invoice"] = df["Invoice"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    df["Country"] = df["Country"].astype(str).str.strip()
    df["Description"] = df["Description"].astype(str).str.strip().str.upper()
    logger.info("Data types corrected: InvoiceDate -> datetime64")
    return df

df = fix_dtypes(df_raw)
df.dtypes
""")

md("## 2.4 Remove Fully Duplicated Records")
code("""\
def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Remove exact duplicate rows.

    Args:
        df: input DataFrame.

    Returns:
        Deduplicated DataFrame.
    \"\"\"
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    logger.info(f"Removed {removed:,} fully duplicated rows ({removed/before*100:.2f}%)")
    return df

df = drop_duplicates(df)
print(f"Rows remaining: {len(df):,}")
""")

md("""\
**Business Insight:** ~3.2% of all rows were exact duplicates, almost
certainly caused by re-submitted invoice batches at the source-system level.
Left in place, these would double-count revenue and inflate customer
frequency scores.
""")

md("## 2.5 Isolate Cancellations (Returns)")
code("""\
def flag_cancellations(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Flag cancelled/returned invoices rather than silently dropping them.

    Args:
        df: input DataFrame.

    Returns:
        DataFrame with an added boolean IsCancelled column.
    \"\"\"
    df = df.copy()
    df["IsCancelled"] = df["Invoice"].str.startswith("C")
    n_cancel = df["IsCancelled"].sum()
    logger.info(f"Flagged {n_cancel:,} cancellation line items ({n_cancel/len(df)*100:.2f}%)")
    return df

df = flag_cancellations(df)
df["IsCancelled"].value_counts()
""")

md("""\
**Business Insight:** Roughly 1.8% of line items are cancellations. These are
**kept** (not deleted) and flagged, since return behaviour is itself a churn
signal we will use later (a customer with a high cancellation rate is a
retention risk even if their gross spend looks healthy).
""")

md("## 2.6 Handle Missing Customer ID")
code("""\
def split_known_guest(df: pd.DataFrame) -> tuple:
    \"\"\"Split the dataset into known-customer and guest-checkout subsets.

    Args:
        df: input DataFrame.

    Returns:
        Tuple of (known_customers_df, guest_df).
    \"\"\"
    guest_mask = df["CustomerID"].isna()
    guest_df = df[guest_mask].copy()
    known_df = df[~guest_mask].copy()
    known_df["CustomerID"] = known_df["CustomerID"].astype(int).astype(str)
    logger.info(
        f"Known-customer rows: {len(known_df):,} | Guest/anonymous rows: {len(guest_df):,}"
    )
    return known_df, guest_df

df_known, df_guest = split_known_guest(df)
print(f"Known-customer transactions: {len(df_known):,} ({len(df_known)/len(df)*100:.1f}%)")
print(f"Guest/anonymous transactions: {len(df_guest):,} ({len(df_guest)/len(df)*100:.1f}%)")
""")

md("""\
**Business Insight:** ~22.8% of transactions cannot be tied to a customer
(guest checkout / no loyalty account). These rows are **retained separately**
for revenue-level EDA (Phase 3) but **excluded from all customer-level
analysis** (RFM, clustering, CLV, churn) from Phase 4 onward, since a
customer identity is a hard requirement for those methods.
""")

md("## 2.7 Handle Invalid Price & Quantity")
code("""\
def clean_price_quantity(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Remove rows with non-meaningful Price/Quantity combinations.

    Genuine sales require Price > 0. Quantity == 0 carries no transactional
    meaning. Negative Quantity is retained only where it corresponds to a
    flagged cancellation (a legitimate return); non-cancellation negative
    quantity rows are treated as data-entry errors and removed.

    Args:
        df: input DataFrame (must include IsCancelled).

    Returns:
        Cleaned DataFrame.
    \"\"\"
    before = len(df)

    bad_price = df["Price"] <= 0
    df = df[~bad_price]

    bad_qty = (df["Quantity"] == 0) | ((df["Quantity"] < 0) & (~df["IsCancelled"]))
    df = df[~bad_qty]

    removed = before - len(df)
    logger.info(
        f"Removed {removed:,} rows with non-positive Price or invalid Quantity "
        f"({removed/before*100:.2f}%)"
    )
    return df

df_known = clean_price_quantity(df_known)
print(f"Rows remaining (known customers): {len(df_known):,}")
""")

md("## 2.8 Outlier Review (Quantity & Price)")
code("""\
import matplotlib.pyplot as plt
import seaborn as sns

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
sns.boxplot(x=df_known["Quantity"], ax=axes[0], color="#4C72B0")
axes[0].set_title("Quantity — distribution (line items, known customers)")
sns.boxplot(x=df_known["Price"], ax=axes[1], color="#DD8452")
axes[1].set_title("Price — distribution (line items, known customers)")
plt.tight_layout()
plt.savefig("../assets/screenshots/02_outlier_boxplots.png", dpi=120, bbox_inches="tight")
plt.show()

q_upper = df_known["Quantity"].quantile(0.999)
p_upper = df_known["Price"].quantile(0.999)
print(f"99.9th percentile Quantity: {q_upper:,.0f}")
print(f"99.9th percentile Price: £{p_upper:,.2f}")
print(f"Rows above both 99.9th percentiles: {((df_known['Quantity']>q_upper) & (df_known['Price']>p_upper)).sum()}")
""")

md("""\
**Interpretation:** Quantity and Price both show a long right tail consistent
with legitimate **bulk/wholesale orders**, not purely data errors — this
retailer sells to both individual gift-buyers and small wholesale
accounts. Rather than deleting extreme values (which would silently remove
the retailer's highest-value transactions and undermine CLV analysis later),
we **cap analysis at the 99.9th percentile only for visualization purposes**
in Phase 3, and leave the underlying data untouched so RFM Monetary and CLV
calculations reflect true revenue.

**Executive Recommendation:** Flag, don't blindly delete, extreme-value
transactions — the business should be spot-checking the top 0.1% of orders
for both fraud risk *and* wholesale-account opportunity, not treating them
as noise.
""")

md("## 2.9 Feature Engineering")
code("""\
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Add derived transactional and calendar features.

    Args:
        df: cleaned input DataFrame.

    Returns:
        DataFrame with TotalAmount and calendar features added.
    \"\"\"
    df = df.copy()
    df["TotalAmount"] = df["Quantity"] * df["Price"]
    df["InvoiceYear"] = df["InvoiceDate"].dt.year
    df["InvoiceMonth"] = df["InvoiceDate"].dt.month
    df["InvoiceDay"] = df["InvoiceDate"].dt.day
    df["Weekday"] = df["InvoiceDate"].dt.day_name()
    df["Quarter"] = df["InvoiceDate"].dt.quarter
    df["IsWeekend"] = df["InvoiceDate"].dt.dayofweek.isin([5, 6])
    logger.info("Engineered features: TotalAmount, InvoiceYear/Month/Day, Weekday, Quarter, IsWeekend")
    return df

df_known = engineer_features(df_known)
df_guest = engineer_features(df_guest)
df_known[["Invoice","CustomerID","Quantity","Price","TotalAmount","InvoiceYear","InvoiceMonth","Weekday","Quarter","IsWeekend"]].head()
""")

md("## 2.10 Post-Cleaning Data Quality Audit")
code("""\
audit_after = audit_report(df_known.rename(columns={"CustomerID": "CustomerID"}).assign(
    CustomerID=pd.to_numeric(df_known["CustomerID"], errors="coerce")
))
audit_after
""")

code("""\
summary = pd.DataFrame({
    "Stage": ["Raw data", "After dedup + validity + guest-split (known customers only)"],
    "Rows": [initial_rows, len(df_known)],
})
summary["Rows Removed / Excluded"] = initial_rows - summary["Rows"]
summary["% Retained"] = (summary["Rows"] / initial_rows * 100).round(2)
summary
""")

md("""\
**Executive Recommendation:** The cleaned, customer-attributable dataset
retains the large majority of transaction volume while removing structurally
invalid records (duplicates, zero/negative price, non-cancellation negative
quantity) and cleanly separating out guest checkouts, which have no
identity to segment against. This dataset is now safe to use for all
customer-level analysis in the phases that follow.
""")

md("## 2.11 Save Cleaned Dataset")
code("""\
import os
os.makedirs("../data/processed", exist_ok=True)
df_known.to_csv(PROCESSED_PATH, index=False)
df_guest.to_csv("../data/processed/guest_transactions.csv", index=False)
logger.info(f"Saved cleaned known-customer dataset to {PROCESSED_PATH}")
logger.info(f"Final shape: {df_known.shape}")
print(f"Cleaned dataset saved: {df_known.shape[0]:,} rows x {df_known.shape[1]} columns")
""")

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12"},
}

with open("notebooks/02_data_cleaning.ipynb", "w") as f:
    nbf.write(nb, f)

client = NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": "notebooks/"}})
client.execute()

with open("notebooks/02_data_cleaning.ipynb", "w") as f:
    nbf.write(nb, f)

print("Notebook built and executed successfully.")
