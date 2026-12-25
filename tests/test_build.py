import unittest
import tempfile
from pathlib import Path
import pandas as pd
from src import build

class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(setattr,build,'OUT',build.OUT)
        build.OUT = Path(temp.name)
        self.x = pd.read_excel(next((build.ROOT/'data/raw').glob('*.xls')),nrows=6)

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
