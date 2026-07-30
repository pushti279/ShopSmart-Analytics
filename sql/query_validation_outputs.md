# SQL Query Validation Outputs

Every query in `sql/queries/` was executed against `shopsmart.db` (built from the real, cleaned ShopSmart dataset) to confirm it runs correctly. First 5 rows of each result are shown below as proof.


## 01_top_customers.sql

**Rows returned:** 20


|   CustomerID | Segment   |   TotalOrders |   TotalRevenue |   HistoricalCLV |
|-------------:|:----------|--------------:|---------------:|----------------:|
|        18102 | Champions |           145 |         580987 |          580987 |
|        14646 | Champions |           151 |         528603 |          528603 |
|        14156 | Champions |           156 |         313438 |          313438 |
|        14911 | Champions |           398 |         291421 |          291421 |
|        17450 | Champions |            51 |         244784 |          244784 |



## 02_monthly_revenue.sql

**Rows returned:** 25


|   InvoiceYear |   InvoiceMonth |   MonthlyRevenue |   Orders |   RevenueChangeVsPriorMonth |
|--------------:|---------------:|-----------------:|---------:|----------------------------:|
|          2009 |             12 |           683504 |     1512 |                       nan   |
|          2010 |              1 |           555803 |     1011 |                   -127701   |
|          2010 |              2 |           504559 |     1104 |                    -51243.7 |
|          2010 |              3 |           696978 |     1524 |                    192420   |
|          2010 |              4 |           591982 |     1329 |                   -104996   |



## 03_average_order_value.sql

**Rows returned:** 25


|   InvoiceYear |   InvoiceMonth |   AverageOrderValue |   Orders |
|--------------:|---------------:|--------------------:|---------:|
|          2009 |             12 |              452.05 |     1512 |
|          2010 |              1 |              549.76 |     1011 |
|          2010 |              2 |              457.03 |     1104 |
|          2010 |              3 |              457.33 |     1524 |
|          2010 |              4 |              445.43 |     1329 |



## 04_repeat_customers.sql

**Rows returned:** 2


| CustomerType   |   CustomerCount |     TotalRevenue |   AvgRevenuePerCustomer |   PctOfCustomers |
|:---------------|----------------:|-----------------:|------------------------:|-----------------:|
| One-Time Buyer |            1623 | 560273           |                  345.21 |             27.6 |
| Repeat Buyer   |            4255 |      1.68145e+07 |                 3951.71 |             72.4 |



## 05_country_revenue.sql

**Rows returned:** 41


| Country        |   Customers |   Orders |          Revenue |   PctOfTotalRevenue |
|:---------------|------------:|---------:|-----------------:|--------------------:|
| United Kingdom |        5350 |    33541 |      1.43892e+07 |               82.82 |
| EIRE           |           5 |      567 | 616571           |                3.55 |
| Netherlands    |          22 |      228 | 554038           |                3.19 |
| Germany        |         107 |      789 | 425020           |                2.45 |
| France         |          95 |      614 | 348769           |                2.01 |



## 06_revenue_contribution_pareto.sql

**Rows returned:** 5


|   RevenueQuintile |   Customers |   QuintileRevenue |   PctOfTotalRevenue |
|------------------:|------------:|------------------:|--------------------:|
|                 1 |        1176 |       1.34218e+07 |               77.25 |
|                 2 |        1176 |       2.22835e+06 |               12.83 |
|                 3 |        1176 |       1.03814e+06 |                5.97 |
|                 4 |        1175 |  496304           |                2.86 |
|                 5 |        1175 |  190235           |                1.09 |



## 07_segment_kpis.sql

**Rows returned:** 10


| Segment          |   Customers |   AvgRecencyDays |   AvgFrequency |   AvgMonetary |    TotalMonetary |   AvgHistoricalCLV |   AvgChurnProbability |   HighRiskCustomers |
|:-----------------|------------:|-----------------:|---------------:|--------------:|-----------------:|-------------------:|----------------------:|--------------------:|
| Champions        |        1289 |             19.7 |           17.1 |       9169.61 |      1.18196e+07 |            9169.61 |                 0.127 |                   1 |
| Loyal Customers  |        1145 |             73.2 |            6   |       2275.64 |      2.60561e+06 |            2275.64 |                 0.32  |                  65 |
| Cannot Lose Them |         617 |            359.2 |            5.6 |       2441.89 |      1.50665e+06 |            2441.89 |                 0.589 |                 145 |
| At Risk          |         891 |            431.2 |            1.8 |        497.83 | 443570           |             497.83 |                 0.751 |                 461 |
| New Customers    |         441 |             28   |            1.5 |        888.52 | 391838           |             888.52 |                 0.593 |                  85 |



## 08_top_products.sql

**Rows returned:** 20


| Description                        |   UnitsSold |   Revenue |   OrdersContaining |   RevenueRank |   UnitsRank |
|:-----------------------------------|------------:|----------:|-------------------:|--------------:|------------:|
| REGENCY CAKESTAND 3 TIER           |       24124 |    277656 |               3317 |             1 |          47 |
| WHITE HANGING HEART T-LIGHT HOLDER |       91757 |    247048 |               4888 |             2 |           2 |
| PAPER CRAFT , LITTLE BIRDIE        |       80995 |    168470 |                  1 |             3 |           3 |
| MANUAL                             |        9384 |    151778 |                620 |             4 |         231 |
| JUMBO BAG RED RETROSPOT            |       74224 |    134307 |               2612 |             5 |           6 |



## 09_purchase_frequency.sql

**Rows returned:** 4


| FrequencyBucket   |   Customers |   PctOfCustomers |
|:------------------|------------:|-----------------:|
| 1 order           |        1623 |             27.6 |
| 2-5 orders        |        2454 |             41.7 |
| 6-10 orders       |         925 |             15.7 |
| 11+ orders        |         876 |             14.9 |



## 10_customer_lifetime_value.sql

**Rows returned:** 25


|   CustomerID | Segment         |   HistoricalCLV |   PredictiveCLV | Churn_Risk_Tier   |   ChurnProbability |
|-------------:|:----------------|----------------:|----------------:|:------------------|-------------------:|
|        15098 | Loyal Customers |         39916.5 |          728975 | High Risk         |              0.703 |
|        16446 | New Customers   |        168472   |          452460 | High Risk         |              0.719 |
|        18102 | Champions       |        580987   |          431312 | Low Risk          |              0.031 |
|        14646 | Champions       |        528603   |          394025 | Low Risk          |              0.034 |
|        14096 | Champions       |         65164.8 |          368064 | Low Risk          |              0.309 |

