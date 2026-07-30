import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
cells = []
def md(t): cells.append(nbf.v4.new_markdown_cell(t))
def code(t): cells.append(nbf.v4.new_code_cell(t))

md("""\
# Phase 3 — Exploratory Data Analysis
### ShopSmart Analytics

**Business Question:** What does the shape of ShopSmart's revenue, customer
base, and product mix actually look like, and where are the concentration
risks and opportunities?

**Methodology:** Descriptive analysis of the cleaned, customer-attributable
transaction set (797,815 rows, Phase 2 output), covering revenue, customers,
products, geography, seasonality, and purchase behaviour.
""")

code("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110

df = pd.read_csv("../data/processed/cleaned_retail_data.csv", parse_dates=["InvoiceDate"])
sales = df[~df["IsCancelled"]].copy()   # revenue-generating lines only
print(f"Transactions (rows): {len(df):,} | Sales-only rows: {len(sales):,}")
print(f"Unique customers: {df['CustomerID'].nunique():,} | Unique invoices: {df['Invoice'].nunique():,}")
print(f"Date range: {df['InvoiceDate'].min().date()} -> {df['InvoiceDate'].max().date()}")
""")

md("## 3.1 Revenue Overview")
code("""\
total_revenue = sales["TotalAmount"].sum()
n_invoices = sales["Invoice"].nunique()
n_customers = sales["CustomerID"].nunique()
aov = sales.groupby("Invoice")["TotalAmount"].sum().mean()

print(f"Total net revenue: £{total_revenue:,.0f}")
print(f"Total invoices: {n_invoices:,}")
print(f"Total customers: {n_customers:,}")
print(f"Average Order Value: £{aov:,.2f}")
print(f"Revenue per customer (avg): £{total_revenue/n_customers:,.2f}")
""")

md("""\
**Business Insight:** Across two years, ShopSmart generated substantial
revenue from under 6,000 known customers, with an average order value in
the tens of pounds — consistent with a gift/homeware retailer selling
individually priced items in multi-item baskets.
""")

md("## 3.2 Monthly Revenue Trend & Seasonality")
code("""\
monthly = sales.set_index("InvoiceDate").resample("ME")["TotalAmount"].sum()

fig, ax = plt.subplots(figsize=(12, 4.5))
monthly.plot(ax=ax, marker="o", color="#4C72B0", linewidth=2)
ax.set_title("Monthly Net Revenue — Dec 2009 to Dec 2011")
ax.set_ylabel("Revenue (£)")
ax.set_xlabel("")
plt.tight_layout()
plt.savefig("../assets/screenshots/03_monthly_revenue_trend.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("""\
**Interpretation:** Revenue shows a clear seasonal spike heading into
Q4 (Sept-Nov) each year, consistent with Christmas gift-buying, followed by a
sharp January drop. **Executive Recommendation:** front-load inventory,
staffing, and marketing spend into Q3/early-Q4; Q1 is the right window for
retention/win-back campaigns rather than acquisition spend, since demand is
structurally low.
""")

md("## 3.3 Revenue by Country")
code("""\
country_rev = (sales.groupby("Country")["TotalAmount"].sum()
               .sort_values(ascending=False).head(10))
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(x=country_rev.values, y=country_rev.index, ax=ax, palette="Blues_r")
ax.set_title("Top 10 Countries by Net Revenue")
ax.set_xlabel("Revenue (£)")
plt.tight_layout()
plt.savefig("../assets/screenshots/03_top_countries_revenue.png", dpi=120, bbox_inches="tight")
plt.show()

uk_share = sales.loc[sales["Country"]=="United Kingdom", "TotalAmount"].sum() / total_revenue * 100
print(f"UK share of total revenue: {uk_share:.1f}%")
""")

md("""\
**Business Insight:** The UK dominates revenue, with a long tail of
international markets. **Recommendation:** international markets (Netherlands,
Germany, France, EIRE typically lead the non-UK pack) represent a
under-penetrated growth opportunity relative to their small current base —
worth a dedicated localization/marketing pilot.
""")

md("## 3.4 Top Customers by Revenue")
code("""\
top_customers = (sales.groupby("CustomerID")["TotalAmount"].sum()
                  .sort_values(ascending=False).head(10))
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(x=top_customers.values, y=top_customers.index.astype(str), ax=ax, palette="Oranges_r")
ax.set_title("Top 10 Customers by Net Revenue")
ax.set_xlabel("Revenue (£)")
ax.set_ylabel("Customer ID")
plt.tight_layout()
plt.savefig("../assets/screenshots/03_top_customers_revenue.png", dpi=120, bbox_inches="tight")
plt.show()

cust_rev = sales.groupby("CustomerID")["TotalAmount"].sum().sort_values(ascending=False)
top1pct_share = cust_rev.head(int(len(cust_rev)*0.01)).sum() / cust_rev.sum() * 100
top20pct_share = cust_rev.head(int(len(cust_rev)*0.20)).sum() / cust_rev.sum() * 100
print(f"Top 1% of customers generate {top1pct_share:.1f}% of revenue")
print(f"Top 20% of customers generate {top20pct_share:.1f}% of revenue")
""")

md("""\
**Business Insight:** Revenue concentration among a small group of customers
means the loyalty/retention program (Phase 5-8) is not a nice-to-have — a
small amount of churn in the top decile has an outsized revenue impact.
This is the core justification for RFM segmentation and CLV analysis.
""")

md("## 3.5 Top Products")
code("""\
top_products_qty = (sales.groupby("Description")["Quantity"].sum()
                     .sort_values(ascending=False).head(10))
top_products_rev = (sales.groupby("Description")["TotalAmount"].sum()
                     .sort_values(ascending=False).head(10))

fig, axes = plt.subplots(1, 2, figsize=(15, 5))
sns.barplot(x=top_products_qty.values, y=top_products_qty.index, ax=axes[0], palette="Greens_r")
axes[0].set_title("Top 10 Products by Units Sold")
sns.barplot(x=top_products_rev.values, y=top_products_rev.index, ax=axes[1], palette="Purples_r")
axes[1].set_title("Top 10 Products by Revenue")
plt.tight_layout()
plt.savefig("../assets/screenshots/03_top_products.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("**Business Insight:** The best-selling products by *volume* are not always the best by *revenue* — a merchandising and bundling opportunity: pair high-volume, low-price items with high-revenue items in promotions.")

md("## 3.6 Basket Size & Purchase Frequency")
code("""\
basket_size = sales.groupby("Invoice")["Quantity"].sum()
items_per_basket = sales.groupby("Invoice")["StockCode"].nunique()
purchase_freq = sales.groupby("CustomerID")["Invoice"].nunique()

fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
sns.histplot(basket_size.clip(upper=basket_size.quantile(0.95)), bins=40, ax=axes[0], color="#4C72B0")
axes[0].set_title("Basket Size (units/invoice, 95th pct capped)")
sns.histplot(items_per_basket.clip(upper=items_per_basket.quantile(0.95)), bins=30, ax=axes[1], color="#DD8452")
axes[1].set_title("Distinct Items per Invoice (95th pct capped)")
sns.histplot(purchase_freq.clip(upper=purchase_freq.quantile(0.95)), bins=30, ax=axes[2], color="#55A868")
axes[2].set_title("Purchase Frequency (invoices/customer, 95th pct capped)")
plt.tight_layout()
plt.savefig("../assets/screenshots/03_basket_frequency.png", dpi=120, bbox_inches="tight")
plt.show()

print(f"Median basket size: {basket_size.median():.0f} units")
print(f"Median distinct items/invoice: {items_per_basket.median():.0f}")
print(f"Median purchase frequency: {purchase_freq.median():.0f} orders/customer")
print(f"% of customers who are one-time buyers: {(purchase_freq==1).mean()*100:.1f}%")
""")

md("""\
**Business Insight:** A meaningful share of customers are one-time buyers —
this is the pool RFM will label "New Customers" or "Lost Customers"
depending on recency, and is the single biggest lever for lifetime-value
growth if even a modest share can be converted to repeat buyers.
""")

md("## 3.7 Day-of-Week Pattern")
code("""\
weekday_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
weekday_rev = sales.groupby("Weekday")["TotalAmount"].sum().reindex(weekday_order)

fig, ax = plt.subplots(figsize=(10, 4.5))
sns.barplot(x=weekday_rev.index, y=weekday_rev.values, ax=ax, palette="viridis")
ax.set_title("Revenue by Day of Week")
ax.set_ylabel("Revenue (£)")
plt.tight_layout()
plt.savefig("../assets/screenshots/03_weekday_revenue.png", dpi=120, bbox_inches="tight")
plt.show()
""")

md("""\
**Business Insight:** Note there is no Saturday trading in this dataset (0 or
near-0 revenue) — consistent with a B2B-leaning wholesale operation that
doesn't process weekend orders. **Recommendation:** confirm whether this is
an operational cutoff (warehouse/fulfilment) that could be relaxed to
capture weekend demand from individual consumers.

## 3.8 Summary of EDA Findings
| Finding | Business Implication |
|---|---|
| Strong Q4 seasonality | Plan inventory/staffing/marketing calendar around it |
| Revenue highly concentrated in top customers | Retention > acquisition for revenue protection |
| UK dominates revenue | International expansion is a growth lever |
| High share of one-time buyers | Second-purchase conversion is the highest-leverage funnel stage |
| Volume leaders ≠ revenue leaders | Bundling/promotion opportunity |
| No weekend trading | Investigate fulfilment constraint |

This sets up the need for **customer-level RFM segmentation** (Phase 5),
which formalizes "who are the best/at-risk customers" beyond simple
top-N lists.
""")

nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
                   "language_info": {"name":"python","version":"3.12"}}
with open("notebooks/03_eda.ipynb","w") as f: nbf.write(nb, f)
client = NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata":{"path":"notebooks/"}})
client.execute()
with open("notebooks/03_eda.ipynb","w") as f: nbf.write(nb, f)
print("Phase 3 notebook built & executed.")
