-- Business Question: What is the month-over-month net revenue trend,
-- and how does it grow/decline vs the prior month?
-- Used by: Power BI revenue trend chart, executive report.

SELECT
    InvoiceYear,
    InvoiceMonth,
    ROUND(SUM(TotalAmount), 2) AS MonthlyRevenue,
    COUNT(DISTINCT Invoice)    AS Orders,
    ROUND(
        SUM(TotalAmount) - LAG(SUM(TotalAmount)) OVER (ORDER BY InvoiceYear, InvoiceMonth),
    2) AS RevenueChangeVsPriorMonth
FROM transactions
WHERE IsCancelled = 0
GROUP BY InvoiceYear, InvoiceMonth
ORDER BY InvoiceYear, InvoiceMonth;
