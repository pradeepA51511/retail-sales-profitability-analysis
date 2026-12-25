-- Run against data/processed/sales.sqlite after run.py.
-- Which parts of Furniture account for the thin margin?
SELECT SubCategory, COUNT(*) AS Lines, SUM(Sales) AS Sales, SUM(Profit) AS Profit
FROM detail
WHERE Category = 'Furniture'
GROUP BY SubCategory
ORDER BY Profit;

-- Is the loss on Tables common to all regions?
SELECT Region, COUNT(*) AS Lines, SUM(Sales) AS Sales, SUM(Profit) AS Profit
FROM detail
WHERE Category = 'Furniture' AND SubCategory = 'Tables'
GROUP BY Region
ORDER BY Profit;

-- Compare discounts within Tables. Product mix can still differ across bands.
SELECT Band, COUNT(*) AS Lines, SUM(Sales) AS Sales, SUM(Profit) AS Profit
FROM detail
WHERE Category = 'Furniture' AND SubCategory = 'Tables'
GROUP BY Band
ORDER BY Band;
