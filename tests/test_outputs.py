import json
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from fixtures import orders
from src import build

class Outputs(unittest.TestCase):
    def test_pipeline_exports_and_sql_reconciliation(self):
        source_root = build.ROOT
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            out = root / 'data/processed'
            result = root / 'reports/results'
            raw = root / 'data/raw'
            raw.mkdir(parents=True)
            (root / 'sql').mkdir()
            shutil.copy(source_root / 'sql/analysis.sql', root / 'sql/analysis.sql')
            fixture = orders()
            fixture.to_csv(raw / 'synthetic.csv', index=False)
            with patch.multiple(build, ROOT=root, OUT=out, RESULT=result), redirect_stdout(StringIO()):
                build.main()
            fact = pd.read_csv(out / 'FactSales.csv')
            self.assertEqual(len(fact), 6)
            self.assertEqual(fact.OrderID.nunique(), 5)
            self.assertAlmostEqual(fact.Sales.sum(), 2100.0)
            self.assertAlmostEqual(fact.Profit.sum(), 90.0)
            for name, key in [('Product', 'ProductKey'), ('Customer', 'CustomerKey'), ('Geography', 'GeographyKey'), ('Date', 'OrderDate')]:
                build.verify(fact, pd.read_csv(out / f'Dim{name}.csv'), key)
            monthly = pd.read_csv(result / 'monthly.csv')
            self.assertEqual(monthly.Month.tolist(), pd.period_range('2024-01', '2024-12', freq='M').astype(str).tolist())
            expected = fact.groupby(fact.OrderDate.str[:7]).Sales.sum().reindex(monthly.Month).reset_index(drop=True)
            np.testing.assert_allclose(monthly.Sales, expected, equal_nan=True)
            interior = expected.where(monthly.Interior == 1)
            for n, key in [(1, 'MoM'), (12, 'YoY')]:
                previous = interior.shift(n)
                np.testing.assert_allclose(monthly[key], interior / previous.where(previous != 0) - 1, equal_nan=True)
            with sqlite3.connect(out / 'sales.sqlite') as db:
                self.assertEqual(db.execute('SELECT COUNT(*), SUM(Sales), SUM(Profit) FROM detail').fetchone(), (6, 2100.0, 90.0))
            self.assertEqual(len(pd.read_csv(root / 'reports/reconciliation.csv')), 3)
        json.loads((source_root / 'powerbi/theme.json').read_text(encoding='utf-8-sig'))

    def test_one_month_input_can_be_reconciled(self):
        fixture = orders()
        fixture['Order Date'] = pd.Timestamp('2024-02-10')
        fixture['Ship Date'] = pd.Timestamp('2024-02-12')
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            out = root / 'data/processed'
            out.mkdir(parents=True)
            (root / 'reports').mkdir()
            with patch.multiple(build, ROOT=root, OUT=out), redirect_stdout(StringIO()):
                clean = build.clean(fixture)
                detail = clean.copy()
                detail['Month'] = detail.OrderDate.dt.strftime('%Y-%m')
                with sqlite3.connect(':memory:') as db:
                    detail.to_sql('detail', db, index=False)
                    build.reconcile(clean, db)
            self.assertEqual(len(pd.read_csv(root / 'reports/reconciliation.csv')), 3)
