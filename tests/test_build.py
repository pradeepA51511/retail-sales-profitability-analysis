import unittest
import tempfile
from pathlib import Path
import pandas as pd
from src import build
from fixtures import orders

class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(setattr,build,'OUT',build.OUT)
        build.OUT = Path(temp.name)
        self.x = orders()

    def test_schema(self):
        with self.assertRaises(ValueError):
            build.clean(self.x.drop(columns='Sales'))

    def test_quarantine(self):
        self.x.loc[1,'Row ID']=self.x.loc[0,'Row ID']
        self.x.loc[2,'Profit']=None
        self.x.loc[3,'Order Date']=pd.NaT
        self.assertEqual(len(build.clean(self.x)),2)

    def test_orphan(self):
        with self.assertRaises(ValueError):
            build.verify(pd.DataFrame(dict(k=[3])),pd.DataFrame(dict(k=[1])),'k')

    def test_conflict(self):
        self.x.loc[1,'Segment']='conflict'
        with self.assertRaises(ValueError):
            build.clean(self.x)


    def test_missing_postal_code_is_retained(self):
        self.x.loc[0, 'Postal Code'] = None
        result = build.clean(self.x)
        self.assertEqual(len(result), 6)
        self.assertTrue(pd.isna(result.iloc[0].PostalCode))
        self.assertEqual(result.iloc[1].PostalCode, '01234')

    def test_negative_profit_and_shared_order_lines_are_retained(self):
        result = build.clean(self.x)
        self.assertEqual(len(result), 6)
        self.assertEqual(result.OrderID.nunique(), 5)
        self.assertEqual(result.Profit.sum(), 90.0)

    def test_invalid_discount_is_quarantined(self):
        self.x.loc[0, 'Discount'] = 1.5
        result = build.clean(self.x)
        self.assertEqual(len(result), 5)
        rejected = pd.read_csv(build.OUT / 'rejected.csv')
        self.assertIn('discount outside 0-1', rejected.iloc[0].Reason)
