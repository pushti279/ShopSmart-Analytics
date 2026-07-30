-- Business Question: Who are ShopSmart's top 20 customers by net revenue,
-- and what is each one worth in historical CLV?
-- Used by: Executive dashboard "Top Customers" panel.

SELECT
    t.CustomerID,
    r.Segment,
    COUNT(DISTINCT t.Invoice)              AS TotalOrders,
    ROUND(SUM(t.TotalAmount), 2)           AS TotalRevenue,
    ROUND(c.Historical_CLV, 2)             AS HistoricalCLV
FROM transactions t
JOIN rfm_segments r  ON t.CustomerID = r.CustomerID
JOIN customer_clv c  ON t.CustomerID = c.CustomerID
WHERE t.IsCancelled = 0
GROUP BY t.CustomerID, r.Segment, c.Historical_CLV
ORDER BY TotalRevenue DESC
LIMIT 20;
