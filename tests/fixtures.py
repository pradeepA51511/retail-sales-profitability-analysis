"""Small, invented records for regression tests; no source workbook required."""
import pandas as pd

def orders():
    rows = []
    for i, month in enumerate([1, 1, 2, 3, 3, 3]):
        rows.append({
            'Row ID': i + 1, 'Order ID': 'O1' if i < 2 else f'O{i + 1}',
            'Order Date': pd.Timestamp(2024, month, 10), 'Ship Date': pd.Timestamp(2024, month, 12),
            'Ship Mode': 'Standard', 'Customer ID': 'C1' if i < 2 else f'C{i + 1}',
            'Customer Name': 'Sample customer' if i < 2 else f'Sample {i + 1}',
            'Segment': 'Consumer', 'Country/Region': 'United States',
            'City': 'Sample City', 'State': 'Sample State', 'Postal Code': '01234',
            'Region': 'South', 'Product ID': f'P{i + 1}', 'Category': 'Furniture',
            'Sub-Category': 'Chairs', 'Product Name': f'Sample product {i + 1}',
            'Sales': 100.0 * (i + 1), 'Quantity': 1, 'Discount': 0.0,
            'Profit': -10.0 if i == 5 else 20.0,
        })
    return pd.DataFrame(rows)
