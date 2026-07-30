-- Business Question: What is the ranked list of customers by predicted CLV,
-- alongside their current churn risk — i.e. the prioritized retention list?
-- Used by: Power BI "Priority Retention List" drill-through, CRM export.

SELECT
    c.CustomerID,
    r.Segment,
    ROUND(c.Historical_CLV, 2)   AS HistoricalCLV,
    ROUND(c.Predictive_CLV, 2)   AS PredictiveCLV,
    ch.Churn_Risk_Tier,
    ROUND(ch.Churn_Probability, 3) AS ChurnProbability
FROM customer_clv c
JOIN rfm_segments r  ON c.CustomerID = r.CustomerID
LEFT JOIN churn_scores ch ON c.CustomerID = ch.CustomerID
ORDER BY c.Predictive_CLV DESC
LIMIT 25;
