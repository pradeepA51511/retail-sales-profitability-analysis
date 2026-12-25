# Retail report in Power BI Desktop

## Open and validate

1. On the original computer open **local/Retail.pbix** for the populated report. The editable project is local/Retail.pbip. Both are excluded from Git.
2. From a clone run the [pipeline](../README.md) and open [project/Retail.pbip](project/Retail.pbip) in Desktop. Keep the two sibling folders together. Use Home > Transform data > Edit parameters to replace DataFolder with the full path to data/processed. Omit the trailing backslash. Apply and Refresh. The source project contains no data cache.
3. Business Overview shows five KPIs and monthly trends. Use the scrollbars to see later months. Profitability Investigation sorts all products in both directions. The total is the full selection. Loss Amount includes only negative profit lines. Customer and Regional Analysis compares repeat buying, segments, regions and buyers.
4. Select a month, category or region. Ctrl-click Clear all slicers in Desktop to reset slicers. To inspect a product, right-click ProductKey on page 3 and choose Drill through > Profitability Investigation. This page has a ProductKey drill-through filter. Clear that filter separately if needed.
5. In DAX query view run [verify.dax](verify.dax) and [growth.dax](growth.dax) separately. Compare with reports/reconciliation.csv and reports/results/monthly.csv. Sales and profit are in source units, USD assumed. Growth and margin are decimal ratios.

## Verification record

Desktop 2.161.851.0 opened the generated project, refreshed all tables and rendered all three pages. Live DAX results agreed with pandas and SQLite across 21 values and all 48 monthly rows including blank comparisons. The saved PBIX passed ZIP integrity checks and contains a DataModel and three report pages. Screenshots show the actual Desktop report. Slicer synchronization, clear button and drill-through navigation still need manual interaction checks. The source-only clone with a changed DataFolder has not been separately refreshed.

## Optional rebuild from scratch

The generator in src/powerbi.py created the initial report. Run it only in a fresh checkout after generating CSVs because it writes to powerbi/local. Use the following manual specification as a reference for rebuilding or customizing it. The saved report uses sorted tables, native Clear all slicers buttons and a product table on page 3. Top-five filters, bookmarks and alternate placements below are optional manual variations.

1. In Power BI Desktop create a blank report. Disable auto date/time for this file. Choose Transform data > Manage Parameters > New. Name it DataFolder, type Text, current value the absolute path of data\processed without a trailing slash.
2. Create a Blank Query named LoadTable. In Advanced Editor replace everything with [LoadTable.m](LoadTable.m). Keep the function unloaded.
3. Add six blank queries. Use each exact name below and paste the matching expression into its formula bar. Close & Apply.

|Name|Expression|
|---|---|
|FactSales|= LoadTable("FactSales")|
|DimProduct|= LoadTable("DimProduct")|
|DimGeography|= LoadTable("DimGeography")|
|DimCustomer|= LoadTable("DimCustomer")|
|DimDate|= LoadTable("DimDate")|
|Refresh|= LoadTable("Refresh")|

4. In Model view remove any extra inferred relationships. Create these active single-direction relationships, one on the left and many on the right. Refresh stays disconnected. ShipDate is descriptive only.

```text
DimDate.OrderDate         1 ----> * FactSales.OrderDate
DimProduct.ProductKey     1 ----> * FactSales.ProductKey
DimCustomer.CustomerKey   1 ----> * FactSales.CustomerKey
DimGeography.GeographyKey 1 ----> * FactSales.GeographyKey
```

5. Select DimDate > Table tools > Mark as date table > OrderDate. Ensure Month is text. Set RowID, ProductKey and PostalCode to Don't summarize. Under Modeling > New measure add each block from [measures.dax](measures.dax) separately under FactSales. Use decimal numbers with thousands separators and two decimals for amounts, whole counts, percentages with two decimals for ratios and growth. Use no currency symbol.
6. View > Themes > Browse for themes > theme.json. Create three 1280 by 720 pages. Reserve 100 px for title and synced dropdown slicers on DimDate Month, DimProduct Category and DimGeography Region. Reserve 48 px for a Source Window card and the label "Sample | USD assumed | edge months may be partial". Use white backgrounds, 18 pt headings, 12 pt labels, signed values and text labels alongside colour. Blue indicates sales, teal profit, orange losses.
7. Add the following native visuals. Sales and profit below mean Total Sales and Total Profit. Use dimension fields for all grouping except Band and transaction detail. Default tooltips include sales, profit, Margin and Lines. Set chart selections to filter other visuals on the page via Edit interactions. Exclude the source card. Use View > Sync slicers across all three pages.

|Page and position|Visual and fields|Sort and behaviour|
|---|---|---|
|1 Business Overview, top|Five cards for sales, profit, Margin, Orders, AOV|Full values without scaling|
|Middle|Two side-by-side line charts with Month on X, sales and profit respectively on Y|Month ascending, sales tooltip adds Sales MoM and Sales YoY|
|Bottom|Two matrices by Category and Region respectively with sales, profit, Margin and corresponding sales and profit shares|Profit descending, data bars on sales|
|2 Profitability Investigation, upper left|Two tables with ProductKey, ProductName, profit|Top 5 and bottom 5 ProductKey by profit, descending and ascending respectively|
|Upper right|Matrix by Band with Lines, Orders, sales, profit, Margin|Band ascending, show signs|
|Lower left|Matrix by Category then SubCategory with sales and Margin|Sales descending, highlight margins below overall benchmark 12.47% labelled as fixed|
|Lower right|Table of RowID, OrderID, OrderDate, ProductName, Discount, sales and profit|Visual filter profit below zero, lowest first, show Discount as percentage without summarizing|
|3 Customer and Regional Analysis, top|Cards for Customers, Repeat Customers and Repeat Rate|Use visible dates|
|Middle|Clustered bar chart of Segment by profit and matrix of Region by sales, profit and Margin|Profit descending|
|Bottom|Table with CustomerID, Orders, sales, profit, CustomerID Sales Share and CustomerID Profit Share|Sales descending, omit customer names|

8. On page 2 add DimProduct ProductKey to Drill-through filters, keep all filters and add a Back button. On page 1 add a compact product table below the category matrix with ProductKey, ProductName and profit descending. Right-click a key to drill through to page 2. Return with Back.
9. With filters cleared on each page create a separate bookmark capturing Data and Current page, all visuals. Insert a Reset button on each and assign its bookmark. Ctrl-click to test in edit mode.
10. Add a temporary table of Lines, sales, profit, Orders, Customers, Margin and AOV. Compare with [reconciliation](../reports/reconciliation.csv) for all, February 2016 only, then Furniture and South together with dates reset. Compare unrounded numbers within 0.000001, converting ratios to percent for display. Check monthly growth against monthly.csv including blank boundary comparisons. Check 781 repeat customers at reset. Test all slicers, reset and drill-through. Remove temporary table and save as Retail.pbix locally.
11. After rerunning Python, use Home > Refresh, confirm extract time and repeat step 10. Update DataFolder if moved. BuiltUTC is pipeline time, independent of Desktop refresh.

## Screenshot checklist after acceptance

- [ ] Overview at reset with dates and KPIs visible
- [ ] Investigation showing negative bands and line counts
- [ ] Customer page with a region selected and identifiers masked
- [ ] Model view with cardinalities and arrows
- [ ] Reconciliation before removing the temporary table

Review screenshots for paths and identifiers before sharing.
