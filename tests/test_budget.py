import csv
import sys
import unittest
from pathlib import Path
from decimal import Decimal

repo = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo / 'site'))
from budget import check_budget


class WingBudget(unittest.TestCase):
    def setUp(self):
        with (repo / 'parts.csv').open() as source:
            self.rows = list(csv.DictReader(source))

    def test_base_preserved(self):
        total, addon = check_budget(self.rows)
        self.assertEqual(total - addon, Decimal('17.50'))
        self.assertEqual(addon, Decimal('5.90'))

    def test_base_overrun_inside_wing_limit(self):
        with self.assertRaisesRegex(ValueError, 'Base'):
            check_budget([dict(item='Other', qty='1', eur='20.01')])

    def test_over_limit(self):
        self.rows[-1]['eur'] = '2.00'
        with self.assertRaisesRegex(ValueError, '€25'):
            check_budget(self.rows)

    def test_incomplete_kit(self):
        with self.assertRaisesRegex(ValueError, 'two panels'):
            check_budget(self.rows[:-1])
