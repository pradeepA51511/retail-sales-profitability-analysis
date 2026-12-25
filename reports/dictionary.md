# Quality, grain and metrics

## Observed data

See [field profile and balances](profile.txt). Orders covers 2016-01-03 through 2019-12-30. All geography is United States. USD is a working assumption because the workbook uses General numeric formatting. No conversion. People has four regional contacts and adds no required measure. Returns has 800 rows but 296 distinct order IDs. A direct join could multiply sales. No line-level refund amounts are available, so totals are as recorded on Orders with no return adjustments.

One FactSales row is one source order line. All 9,994 RowIDs are unique. No rejections or financial adjustments. 349 distinct lines have flags, with overlap.

- 11 missing postal codes remain blank. Preserve five-digit text elsewhere. Geography uses the full location tuple so missing postcodes do not remove sales.
- 32 product IDs each have two names across 337 lines. Category and subcategory are stable within each ID. Keep all distinct attribute combinations as 1,894 products. A rename could split one item. Seek a product master before merging.
- RowIDs 3406 and 3407 match apart from their IDs. Retain both pending invoice confirmation.
- Each CustomerID maps to one name and segment. Names are omitted from the model. Each OrderID maps to one customer and order date.

Strip punctuation from headers, trim text, treat whitespace-only fields as missing, parse dates at day precision and coerce numeric fields. Quarantine all members of repeated RowIDs, missing required values, invalid required numbers or dates, nonpositive or fractional quantities and RowIDs, reversed shipping dates and discount fractions outside [0,1]. Postal code is optional. Negative profits stay. Flag suspicious lines in flags.csv and quarantine in rejected.csv with Reason. Customer and order conflicts stop the build for review. Surrogate keys can change between extracts. Refresh all tables together.

## Data dictionary

|Table|Fields and meaning|
|---|---|
|FactSales|RowID integer line key, OrderID text basket, OrderDate and ShipDate calendar dates, ShipMode service, Quantity units, Sales and Profit source amounts, Discount fraction, Band discount range. ProductKey, CustomerKey and GeographyKey are integer links.|
|DimProduct|ProductKey identifies ProductID, ProductName, Category and SubCategory together. Names alone can repeat.|
|DimCustomer|CustomerKey identifies CustomerID and Segment. Segment describes buyer group.|
|DimGeography|GeographyKey identifies CountryRegion, Region, State, City and PostalCode. This describes order location, which can vary by customer.|
|DimDate|OrderDate unique day across complete calendar years, Year integer, Month sortable YYYY-MM, Interior 1 outside the two boundary months within coverage.|
|Refresh|FirstOrder and LastOrder are observed dates. BuiltUTC records extract creation time.|

## Metric dictionary

Measures use visible lines after slicers and chart filters unless noted. SQL reports start unfiltered. Blank ratios indicate zero or missing denominators.

|Metric|Calculation and interpretation|
|---|---|
|Total Sales and Total Profit|Sum recorded Sales or Profit in source money units. Use recorded sales directly. Do not subtract Discount again or infer costs.|
|Margin|Total Profit / Total Sales, percent of revenue retained. Summing first weights by revenue.|
|Lines and Orders|Count rows and distinct OrderID respectively. Orders can span products or bands, so subgroup counts may overlap.|
|AOV|Visible sales / visible orders, money per order. A category filter gives the category portion per participating order.|
|Customers|Distinct fact CustomerKey, count of participating buyers.|
|Repeat Customers and Repeat Rate|Buyers with at least two distinct orders / visible buyers. Count the numerator separately. Default window is the full observed period, narrowed by selections. This is not lifetime retention.|
|Sales MoM and YoY|Current month sales / sales 1 or 12 calendar months earlier minus one, percent. Require a single full current month, look outside date slicer for comparison, preserve other filters. Calendar gaps remain blank. January 2016 and December 2019 are potentially partial, excluded on either side. Interior coverage is assumed, not independently certified.|
|Sales and profit shares|Group amount / corresponding selected total, percent. Remove only the visual grouping on Category, Region or CustomerID while preserving slicers. Use at that level alone. Profit shares can be negative or exceed 100%.|
|Band|Zero, (0,10%], (10,20%], (20,30%], above 30%. Right endpoint included. Count transaction lines and distinct baskets separately.|
|Loss Amount|Sum of negative profit lines in the current selection, in source units. Excludes profitable lines and can differ from net profit.|


## Input fingerprint

SHA-256 of the original workbook is `DBC634A4E5D521E8DDFAB2487C8D5CA6DDABDCA6139726F8241BA780F7356766`. In PowerShell run `Get-FileHash data/raw/sample_-_superstore.xls` to compare.
