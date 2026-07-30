-- Business Question: How is revenue distributed across countries,
-- and what % of total revenue does each represent?
-- Used by: Power BI country map/bar chart.

SELECT
    Country,
    COUNT(DISTINCT CustomerID)                                       AS Customers,
    COUNT(DISTINCT Invoice)                                          AS Orders,
    ROUND(SUM(TotalAmount), 2)                                       AS Revenue,
    ROUND(100.0 * SUM(TotalAmount) / SUM(SUM(TotalAmount)) OVER (), 2) AS PctOfTotalRevenue
FROM transactions
WHERE IsCancelled = 0
GROUP BY Country
ORDER BY Revenue DESC;
