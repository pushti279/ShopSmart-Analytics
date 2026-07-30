-- Business Question: What is the Average Order Value (AOV) overall,
-- and how does it trend month over month?
-- Used by: Power BI KPI card + trend line.

SELECT
    InvoiceYear,
    InvoiceMonth,
    ROUND(SUM(TotalAmount) / COUNT(DISTINCT Invoice), 2) AS AverageOrderValue,
    COUNT(DISTINCT Invoice) AS Orders
FROM transactions
WHERE IsCancelled = 0
GROUP BY InvoiceYear, InvoiceMonth
ORDER BY InvoiceYear, InvoiceMonth;
