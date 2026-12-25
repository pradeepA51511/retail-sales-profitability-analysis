DROP VIEW IF EXISTS detail;
CREATE VIEW detail AS SELECT * FROM FactSales
JOIN DimDate USING(OrderDate) JOIN DimProduct USING(ProductKey)
JOIN DimCustomer USING(CustomerKey) JOIN DimGeography USING(GeographyKey);

-- monthly Compare only interior calendar months with observed sales
WITH m AS (
 SELECT Month,Interior,sum(Sales) Sales,sum(Profit) Profit
 FROM DimDate LEFT JOIN FactSales USING(OrderDate) GROUP BY Month,Interior
), w AS (
 SELECT *, lag(CASE WHEN Interior THEN Sales END) OVER(ORDER BY Month) pm,
 lag(CASE WHEN Interior THEN Sales END,12) OVER(ORDER BY Month) py FROM m
)
SELECT Month,Interior,Sales,Profit,CASE WHEN Interior THEN Sales/nullif(pm,0)-1 END MoM,
 CASE WHEN Interior THEN Sales/nullif(py,0)-1 END YoY FROM w ORDER BY Month;

-- Category Compare profitability, scale and share by Category
SELECT Category,count(*) Lines,count(distinct OrderID) Orders,sum(Sales) Sales,sum(Profit) Profit,
 sum(Profit)/nullif(sum(Sales),0) Margin,
 sum(Sales)/nullif(sum(sum(Sales)) over(),0) SalesShare,
 sum(Profit)/nullif(sum(sum(Profit)) over(),0) ProfitShare
FROM detail GROUP BY Category ORDER BY Profit DESC;

-- Region Compare profitability, scale and share by Region
SELECT Region,count(*) Lines,count(distinct OrderID) Orders,sum(Sales) Sales,sum(Profit) Profit,
 sum(Profit)/nullif(sum(Sales),0) Margin,
 sum(Sales)/nullif(sum(sum(Sales)) over(),0) SalesShare,
 sum(Profit)/nullif(sum(sum(Profit)) over(),0) ProfitShare
FROM detail GROUP BY Region ORDER BY Profit DESC;

-- Segment Compare profitability, scale and share by Segment
SELECT Segment,count(*) Lines,count(distinct OrderID) Orders,sum(Sales) Sales,sum(Profit) Profit,
 sum(Profit)/nullif(sum(Sales),0) Margin,
 sum(Sales)/nullif(sum(sum(Sales)) over(),0) SalesShare,
 sum(Profit)/nullif(sum(sum(Profit)) over(),0) ProfitShare
FROM detail GROUP BY Segment ORDER BY Profit DESC;

-- CustomerID Compare profitability, scale and share by CustomerID
SELECT CustomerID,count(*) Lines,count(distinct OrderID) Orders,sum(Sales) Sales,sum(Profit) Profit,
 sum(Profit)/nullif(sum(Sales),0) Margin,
 sum(Sales)/nullif(sum(sum(Sales)) over(),0) SalesShare,
 sum(Profit)/nullif(sum(sum(Profit)) over(),0) ProfitShare
FROM detail GROUP BY CustomerID ORDER BY Profit DESC;

-- SubCategory Compare profitability, scale and share by SubCategory
SELECT SubCategory,count(*) Lines,count(distinct OrderID) Orders,sum(Sales) Sales,sum(Profit) Profit,
 sum(Profit)/nullif(sum(Sales),0) Margin,
 sum(Sales)/nullif(sum(sum(Sales)) over(),0) SalesShare,
 sum(Profit)/nullif(sum(sum(Profit)) over(),0) ProfitShare
FROM detail GROUP BY SubCategory ORDER BY Profit DESC;

-- Band Compare profitability, scale and share by Band
SELECT Band,count(*) Lines,count(distinct OrderID) Orders,sum(Sales) Sales,sum(Profit) Profit,
 sum(Profit)/nullif(sum(Sales),0) Margin,
 sum(Sales)/nullif(sum(sum(Sales)) over(),0) SalesShare,
 sum(Profit)/nullif(sum(sum(Profit)) over(),0) ProfitShare
FROM detail GROUP BY Band ORDER BY Band;

-- products Rank both ends of the product portfolio
SELECT ProductKey,ProductID,ProductName,sum(Sales) Sales,sum(Profit) Profit,
 dense_rank() over(order by sum(Profit) desc) Best,
 dense_rank() over(order by sum(Profit)) Worst
FROM detail GROUP BY ProductKey,ProductID,ProductName ORDER BY Best;

-- losses Trace negative lines to source
SELECT RowID,OrderID,OrderDate,Region,ProductName,Band,Sales,Profit
FROM detail WHERE Profit<0 ORDER BY Profit;

-- exposure Separate gross losses from net performance
SELECT Region,Category,sum(CASE WHEN Profit<0 THEN Profit ELSE 0 END) GrossLoss,
 sum(Profit) NetProfit FROM detail GROUP BY Region,Category ORDER BY GrossLoss;

-- annual Compare reported years including partial endpoints
SELECT Year,sum(Sales) Sales,sum(Profit) Profit FROM detail GROUP BY Year;

-- repeat Count customers with multiple orders across observed dates
WITH c AS (SELECT CustomerID,count(distinct OrderID) n FROM detail GROUP BY CustomerID)
SELECT count(*) Customers,sum(n>=2) RepeatCustomers FROM c;
