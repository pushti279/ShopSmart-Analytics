-- ============================================================================
-- ShopSmart Analytics — Database Schema
-- ============================================================================
-- This schema documents the four tables used by all queries in sql/queries/.
-- The tables are populated from the Phase 2-8 notebook outputs
-- (see scripts/build_sqlite_db.py to reproduce shopsmart.db from scratch).
--
-- Tested against: SQLite 3 (queries use only ANSI-standard SQL constructs —
-- window functions, CTEs, standard aggregates — so they port to
-- PostgreSQL / SQL Server / MySQL 8+ with at most minor date-function edits).
-- ============================================================================

CREATE TABLE transactions (
    Invoice         TEXT,       -- Invoice number; prefix 'C' = cancellation
    StockCode       TEXT,
    Description     TEXT,
    Quantity        INTEGER,
    InvoiceDate     TIMESTAMP,
    Price           REAL,
    CustomerID      INTEGER,
    Country         TEXT,
    IsCancelled     BOOLEAN,
    TotalAmount     REAL,       -- Quantity * Price
    InvoiceYear     INTEGER,
    InvoiceMonth    INTEGER,
    InvoiceDay      INTEGER,
    Weekday         TEXT,
    Quarter         INTEGER,
    IsWeekend       BOOLEAN
);

CREATE TABLE rfm_segments (
    CustomerID       INTEGER PRIMARY KEY,
    Recency          INTEGER,
    Frequency        INTEGER,
    Monetary         REAL,
    R_Score          INTEGER,
    F_Score          INTEGER,
    M_Score          INTEGER,
    RFM_Score        INTEGER,
    RFM_Segment_Code TEXT,
    Segment          TEXT,       -- Champions, Loyal Customers, At Risk, ...
    Cluster          INTEGER,     -- K-Means cluster id (Phase 6)
    Cluster_Label    TEXT
);

CREATE TABLE customer_clv (
    CustomerID       INTEGER PRIMARY KEY,
    Historical_CLV   REAL,
    Predictive_CLV   REAL
);

CREATE TABLE churn_scores (
    CustomerID         INTEGER PRIMARY KEY,
    Churn_Probability REAL,
    Churn_Risk_Tier    TEXT       -- High Risk / Medium Risk / Low Risk
);

CREATE INDEX idx_txn_customer ON transactions(CustomerID);
CREATE INDEX idx_txn_invoice  ON transactions(Invoice);
CREATE INDEX idx_txn_date     ON transactions(InvoiceDate);
