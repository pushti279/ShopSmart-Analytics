-- Business Question: Which products lead by revenue vs by units sold,
-- and where do the two rankings diverge (bundling opportunity)?
-- Used by: Power BI top-products panel, merchandising recommendations.

SELECT
    Description,
    SUM(Quantity)                                    AS UnitsSold,
    ROUND(SUM(TotalAmount), 2)                       AS Revenue,
    COUNT(DISTINCT Invoice)                          AS OrdersContaining,
    RANK() OVER (ORDER BY SUM(TotalAmount) DESC)     AS RevenueRank,
    RANK() OVER (ORDER BY SUM(Quantity) DESC)        AS UnitsRank
FROM transactions
WHERE IsCancelled = 0
GROUP BY Description
ORDER BY Revenue DESC
LIMIT 20;
