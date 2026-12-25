# Analysis decisions and checks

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
15. **What remains unverified?** Live DAX checks passed. The remaining checks cover slicer synchronization, reset and product drill-through end to end.

