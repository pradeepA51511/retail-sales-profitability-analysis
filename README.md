# Retail Sales & Profitability Analytics

Where does high sales volume hide weak profits? In this U.S. Superstore sample, Furniture represents 32.30% of sales but only 6.44% of profit.

|Order lines|Orders|Customers|Sales|Profit|Margin|Average order|
|---:|---:|---:|---:|---:|---:|---:|
|9,994|5,009|793|2,297,200.86|286,397.02|12.47%|458.61|

[Findings](reports/findings.md) · [Executed notebook](notebooks/retail.ipynb) · [SQL](sql/analysis.sql) · [Data quality and definitions](reports/dictionary.md) · [Desktop guide](powerbi/README.md) · [Interview notes](reports/interview.md)

## Power BI report

![Business Overview in Power BI Desktop](reports/screenshots/overview.png)

[Profitability Investigation](reports/screenshots/profit.png) · [Customer and Regional Analysis](reports/screenshots/customer.png) · [Power BI project](powerbi/project/Retail.pbip)

Desktop screenshots use Indian digit grouping. Amounts are unchanged source units, assumed USD. The sample covers 3 January 2016 through 30 December 2019. Scroll horizontally on trend charts for later months. Detail rows are excluded from public screenshots.

## Reproduce on Windows

The input is a user-supplied sample_-_superstore.xls, SHA-256 DBC634A4E5D521E8DDFAB2487C8D5CA6DDABDCA6139726F8241BA780F7356766. The original in the project root was copied unchanged into data/raw. For a fresh checkout, obtain an authorized copy of this version and place just that workbook there. Orders must contain the 21 headers in [profile.txt](reports/profile.txt). Other Superstore versions may differ.

From the repository root using Python 3.13 in PowerShell, set up once.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Run or refresh with one command.

```powershell
.\.venv\Scripts\python run.py
```

[src/build.py](src/build.py) reads Excel, validates lines, replaces CSVs and SQLite tables in data/processed, runs 12 queries into reports/results and compares the joined view with pandas. run.py saves the profile, runs tests and regenerates the notebook with a local Python kernel. Close open output files first. After a successful build, open powerbi/project/Retail.pbip in Desktop. Set DataFolder to the absolute data/processed directory under Transform data > Edit parameters, then refresh. Findings and interview notes describe this snapshot and need review if data changes.

**Verified locally** | Five tests passed. Two full data builds retained identical totals. Python and SQLite agree on counts, sales and profit for [three slices](reports/reconciliation.csv). Margin and average order follow from those totals. The notebook includes two rendered charts. The report was opened, refreshed and saved in Power BI Desktop with 3 pages, 36 visual containers and 19 measures. DAX matched [all seven metrics](powerbi/verify.dax) across three slices and [sales and growth](powerbi/growth.dax) for all 48 months within 0.000001. Slicer synchronization, reset and drill-through are configured but were not tested end to end. The published project uses a placeholder folder and excludes the local cache and PBIX.

## Attribution and sharing

Educational sample, no client engagement. Workbook origin, publisher, currency metadata and redistribution rights were not supplied. Credit the supplied Superstore sample and add the original provider, link and required licence notice once verified. Obtain permission or check licence terms before sharing source or derived data. Raw files, processed exports, database, detailed results and PBIX are ignored by Git. Review aggregate outputs and notebook before publishing. Keep identifiers, local paths and credentials private.
