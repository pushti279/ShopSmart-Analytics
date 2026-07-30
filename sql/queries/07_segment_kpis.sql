-- Business Question: What are the core KPIs (size, revenue, CLV, churn risk)
-- for each RFM segment?
-- Used by: Power BI segment KPI table, executive report segment appendix.

SELECT
    r.Segment,
    COUNT(*)                                            AS Customers,
    ROUND(AVG(r.Recency), 1)                             AS AvgRecencyDays,
    ROUND(AVG(r.Frequency), 1)                           AS AvgFrequency,
    ROUND(AVG(r.Monetary), 2)                            AS AvgMonetary,
    ROUND(SUM(r.Monetary), 2)                            AS TotalMonetary,
    ROUND(AVG(c.Historical_CLV), 2)                      AS AvgHistoricalCLV,
    ROUND(AVG(ch.Churn_Probability), 3)                  AS AvgChurnProbability,
    SUM(CASE WHEN ch.Churn_Risk_Tier = 'High Risk' THEN 1 ELSE 0 END) AS HighRiskCustomers
FROM rfm_segments r
LEFT JOIN customer_clv c   ON r.CustomerID = c.CustomerID
LEFT JOIN churn_scores ch  ON r.CustomerID = ch.CustomerID
GROUP BY r.Segment
ORDER BY TotalMonetary DESC;
