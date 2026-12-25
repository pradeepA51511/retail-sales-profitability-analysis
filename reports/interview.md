# Portfolio talking points

## Two-minute walkthrough

**0:00–0:25 | Open the README.** I wanted to know where strong sales might hide weak profits. I used a U.S. Superstore sample spanning January 2016 to December 2019. Across 5,009 orders I found about 2.30 million in sales and 286 thousand in profit. That gives a 12.47% margin.

**0:25–0:55 | Show the profile.** First I checked what one row meant. Each row represents an order line. Deleting repeated order numbers would remove legitimate purchases. I found another problem with product IDs. Thirty-two mapped to two names each. I kept the variants separate and flagged them so a reviewer can decide whether they represent different products.

**0:55–1:25 | Show the notebook.** Furniture contributed nearly a third of revenue but only about six percent of profit. I would start by examining its subcategories. The discount table gives another lead. The 1,166 lines discounted above thirty percent lost about 125 thousand. Clearance products might receive larger discounts, so I would compare similar items before recommending a policy change.

**1:25–2:00 | Show SQL, reconciliation and the model diagram.** I built a continuous calendar so a missing month cannot turn January into the previous month for March. I checked Python against SQLite for the whole sample, one month and one category-region combination. I built a three-page Power BI report. The live DAX measures matched those same three slices. The investigation page lets me trace losses down to an individual order line.

## Resume bullets

- Built a reproducible Python and SQLite workflow for 9,994 retail order lines, implemented 12 analytical queries and reconciled three reporting slices.
- Built a three-page Power BI report with 19 DAX measures, validated sales and growth over 48 months and identified a 2.49% Furniture margin.

## Interview questions

1. **What decision did you support?** Where to start a profitability review, especially Furniture and deeply discounted transactions.
2. **Why use Python and SQL?** Pandas handles workbook validation. SQLite makes the business calculations easy to inspect and repeat.
3. **What is the grain?** One order line per unique RowID. One order may contain several lines.
4. **How did you handle possible duplicates?** I retained two identical-looking lines with different RowIDs and flagged both for invoice review.
5. **Why use a product key?** Thirty-two IDs had two names each. A key for the full combination avoids merging them.
6. **Why keep missing postal codes?** All 11 lines still had financial values and regions. Removing them would change totals.
7. **Why exclude Returns?** Its 800 rows cover only 296 order IDs. Joining by order could multiply line values.
8. **How do you calculate margin?** Divide total profit by total sales. Averaging percentages gives a small line the same weight as a large one.
9. **What does filtered AOV mean?** With Furniture selected it counts only Furniture revenue per order containing Furniture.
10. **Why use a calendar?** LAG moves by row. Calendar rows keep the prior month correct even if transactions are missing.
11. **How did you check accuracy?** I balanced source totals and compared pandas with joined SQLite results for all data, February 2016 and Furniture in South.
12. **How did you define repeat purchasing?** At least two distinct orders in the chosen window. Across the sample 781 of 793 customers qualified.
13. **Did discounts cause losses?** The groups differ in profitability. Product mix and clearance decisions could also explain the gap.
14. **Why one-way relationships?** Dimensions filter lines predictably. Counting customers in the fact table then reflects sales filters.
15. **What remains unverified?** I checked the live DAX results. I still need to test slicer synchronization, reset and product drill-through end to end.
