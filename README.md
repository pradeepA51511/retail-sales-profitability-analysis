# Retail Sales & Profitability Analytics

**Why did Furniture earn so little when it accounted for nearly a third of sales?**

In this U.S. Superstore sample, Furniture brought in 741,999.80 in sales and earned 18,451.27 in profit. That works out to a 2.49% margin, well below the 12.47% across all categories.

|Order lines|Orders|Customers|Sales|Profit|Margin|Average order|
|---:|---:|---:|---:|---:|---:|---:|
|9,994|5,009|793|2,297,200.86|286,397.02|12.47%|458.61|

[Findings](reports/findings.md) · [Executed notebook](notebooks/retail.ipynb) · [SQL](sql/analysis.sql) · [Data quality and definitions](reports/dictionary.md) · [Desktop guide](powerbi/README.md)

## Power BI report

![Business Overview in Power BI Desktop](reports/screenshots/overview.png)

[Profitability Investigation](reports/screenshots/profit.png) · [Customer and Regional Analysis](reports/screenshots/customer.png) · [Power BI project](powerbi/project/Retail.pbip)

Desktop screenshots use Indian digit grouping. Amounts are unchanged source units, assumed USD. The sample covers 3 January 2016 through 30 December 2019. Scroll horizontally on trend charts for later months. Detail rows are excluded from public screenshots.

## A closer look at Furniture

Chairs alone earned more profit than the entire category. Breaking Furniture into its four subcategories explains how that happened.

|Subcategory|Sales|Profit|
|---|---:|---:|
|Chairs|328,449.10|26,590.17|
|Furnishings|91,705.16|13,059.14|
|Bookcases|114,880.00|−3,472.56|
|Tables|206,965.53|−17,725.48|

Tables lost money in three regions. The East recorded the largest loss at 11,025.38, while the West earned 1,482.61. A useful first step would be to compare the same table models in those two regions and check the discounts on each order.

The 122 table lines discounted above 30% lost 27,295.90 in total. Other sales offset some of that loss. The workbook does not say why a discount was offered, so this comparison alone cannot tell us what would happen if discounts changed.

[Run the three follow-up queries](sql/furniture.sql) against the SQLite database after building the project.

## Two decisions that affect the numbers

- **Counting orders.** The workbook has 9,994 lines and 5,009 orders. Removing repeated order IDs would discard products from the same basket. Row ID identifies a line, while distinct Order IDs give the order count.
- **Handling returns.** The Returns sheet lists 800 entries for 296 orders. Joining it directly could count the same sale several times. Reported profit comes from Orders without an extra refund adjustment.

## Reproduce on Windows

Place an authorized copy of `sample_-_superstore.xls` in `data/raw/` as the only workbook. [Check the file hash](reports/dictionary.md) if your results differ. Orders must contain the 21 headers in [profile.txt](reports/profile.txt). Other Superstore versions may differ.

From the repository root using Python 3.13 in PowerShell, set up once.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Run or refresh with one command.

```powershell
.\.venv\Scripts\python run.py
```

The [pipeline](src/build.py) validates the workbook, rebuilds the CSVs and SQLite database, and runs 12 core queries. The command also runs the tests and regenerates the notebook. Follow the [Desktop guide](powerbi/README.md) to connect the report to the CSVs.

## How the numbers were checked

The original workbook verification recorded five passing tests. Python, SQLite and Power BI agreed on the [full sample, February 2016 and Furniture in the South](reports/reconciliation.csv). The [monthly DAX query](powerbi/growth.dax) also matched SQLite for all 48 months, including the months where growth is blank. The [verification record](powerbi/README.md#verification-record) lists the remaining interaction checks.

## About this sample

This is an educational project. The original download link and redistribution terms were unavailable. The repository includes the report definition and aggregate results. The workbook, customer-level exports and populated Power BI file stay local.


## Run the automated checks without the workbook

```bash
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```

The regression suite creates six invented order lines in temporary directories. It checks schema rejection, duplicate-line quarantine, dimension keys, conflicting customers, missing postal codes, negative profit, invalid discounts, CSV/SQLite reconciliation and a one-month input. No private workbook or existing processed exports are required, and the tests do not overwrite published analysis results. GitHub Actions runs the same checks.

These synthetic tests validate pipeline behavior. Reproducing the published sample totals still requires the authorized workbook described above; the Power BI interaction checks remain separate.
