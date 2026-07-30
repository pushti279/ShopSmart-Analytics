-- Business Question: Does ShopSmart follow an 80/20 pattern —
-- what % of customers generate what % of revenue? (Pareto / concentration check)
-- Used by: Executive report "revenue concentration risk" section.

WITH customer_revenue AS (
    SELECT CustomerID, SUM(TotalAmount) AS Revenue
    FROM transactions
    WHERE IsCancelled = 0
    GROUP BY CustomerID
),
ranked AS (
    SELECT
        CustomerID,
        Revenue,
        NTILE(5) OVER (ORDER BY Revenue DESC) AS RevenueQuintile  -- 1 = top 20%
    FROM customer_revenue
)
SELECT
    RevenueQuintile,
    COUNT(*)                    AS Customers,
    ROUND(SUM(Revenue), 2)      AS QuintileRevenue,
    ROUND(100.0 * SUM(Revenue) / (SELECT SUM(Revenue) FROM customer_revenue), 2) AS PctOfTotalRevenue
FROM ranked
GROUP BY RevenueQuintile
ORDER BY RevenueQuintile;
