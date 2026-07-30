-- Business Question: What is the distribution of purchase frequency across
-- the customer base (how many customers ordered 1x, 2x, 3-5x, 6+x)?
-- Used by: Executive report retention funnel, Power BI histogram.

WITH customer_orders AS (
    SELECT CustomerID, COUNT(DISTINCT Invoice) AS OrderCount
    FROM transactions
    WHERE IsCancelled = 0
    GROUP BY CustomerID
)
SELECT
    CASE
        WHEN OrderCount = 1 THEN '1 order'
        WHEN OrderCount BETWEEN 2 AND 5 THEN '2-5 orders'
        WHEN OrderCount BETWEEN 6 AND 10 THEN '6-10 orders'
        ELSE '11+ orders'
    END AS FrequencyBucket,
    COUNT(*) AS Customers,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customer_orders), 1) AS PctOfCustomers
FROM customer_orders
GROUP BY FrequencyBucket
ORDER BY MIN(OrderCount);
