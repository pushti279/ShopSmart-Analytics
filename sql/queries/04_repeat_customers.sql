-- Business Question: What share of customers are repeat buyers (2+ orders)
-- vs one-time buyers, and how much revenue does each group drive?
-- Used by: Retention KPI, executive report "funnel" narrative.

WITH customer_orders AS (
    SELECT
        CustomerID,
        COUNT(DISTINCT Invoice) AS OrderCount,
        SUM(TotalAmount)        AS TotalRevenue
    FROM transactions
    WHERE IsCancelled = 0
    GROUP BY CustomerID
)
SELECT
    CASE WHEN OrderCount = 1 THEN 'One-Time Buyer' ELSE 'Repeat Buyer' END AS CustomerType,
    COUNT(*)                           AS CustomerCount,
    ROUND(SUM(TotalRevenue), 2)        AS TotalRevenue,
    ROUND(AVG(TotalRevenue), 2)        AS AvgRevenuePerCustomer,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customer_orders), 1) AS PctOfCustomers
FROM customer_orders
GROUP BY CustomerType;
