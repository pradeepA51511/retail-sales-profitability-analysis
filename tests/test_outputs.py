import json
import unittest
import pandas as pd
import numpy as np
from src.build import ROOT, OUT, RESULT, verify

class Outputs(unittest.TestCase):
    def test_exports(self):
        f=pd.read_csv(OUT/'FactSales.csv')
        for name,key in [('Product','ProductKey'),('Customer','CustomerKey'),('Geography','GeographyKey'),('Date','OrderDate')]:
            verify(f,pd.read_csv(OUT/f'Dim{name}.csv'),key)
        m=pd.read_csv(RESULT/'monthly.csv')
        months=pd.period_range(m.Month.min(),m.Month.max(),freq='M')
        self.assertEqual(list(months.astype(str)),m.Month.tolist())
        sales=f.groupby(f.OrderDate.str[:7]).Sales.sum().reindex(m.Month).reset_index(drop=True)
        np.testing.assert_allclose(m.Sales,sales)
        sales=sales.where(m.Interior==1)
        for n,k in [(1,'MoM'),(12,'YoY')]:
            prev=sales.shift(n)
            np.testing.assert_allclose(m[k],sales/prev.where(prev!=0)-1,atol=1e-10)
        json.loads((ROOT/'powerbi/theme.json').read_text(encoding='utf-8-sig'))
