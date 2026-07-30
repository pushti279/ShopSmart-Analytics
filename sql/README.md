# SQL Business Analysis Layer

10 business-question SQL scripts (`queries/`) covering the KPIs an
analytics/BI team would be asked for, plus a validated proof-of-execution
run against a real SQLite database built from ShopSmart's cleaned data.

## Files
- `schema.sql` — table definitions for `transactions`, `rfm_segments`, `customer_clv`, `churn_scores`
- `queries/*.sql` — the 10 required business queries, each with a business-question comment header
- `query_validation_outputs.md` — every query executed against real data, first 5 rows shown as proof
- `shopsmart.db` — **not committed** (gitignored, ~140MB); rebuild it with `python scripts/build_sqlite_db.py`

## Queries
| # | File | Business Question |
|---|---|---|
| 1 | `01_top_customers.sql` | Who are the top 20 customers by revenue and CLV? |
| 2 | `02_monthly_revenue.sql` | What's the month-over-month revenue trend? |
| 3 | `03_average_order_value.sql` | How does AOV trend over time? |
| 4 | `04_repeat_customers.sql` | Repeat vs one-time buyers — count & revenue split |
| 5 | `05_country_revenue.sql` | Revenue and % share by country |
| 6 | `06_revenue_contribution_pareto.sql` | Does an 80/20 revenue concentration pattern hold? |
| 7 | `07_segment_kpis.sql` | Size, revenue, CLV, churn risk per RFM segment |
| 8 | `08_top_products.sql` | Top products by revenue vs by units (bundling gaps) |
| 9 | `09_purchase_frequency.sql` | Distribution of orders-per-customer |
| 10 | `10_customer_lifetime_value.sql` | Ranked retention priority list (CLV x churn risk) |

## Run it yourself
```bash
python scripts/build_sqlite_db.py     # rebuilds sql/shopsmart.db
sqlite3 sql/shopsmart.db < sql/queries/07_segment_kpis.sql
```
Queries use only ANSI-standard SQL (CTEs, window functions, standard
aggregates), so they port to PostgreSQL / SQL Server / MySQL 8+ with at
most minor date-function adjustments.
