"""Standard library regression checks. Run python -m unittest discover -s tests."""
import csv
from decimal import Decimal
from pathlib import Path
import struct
import unittest

from tools.receive import decode

ROOT = Path(__file__).resolve().parents[1]


class Telemetry(unittest.TestCase):
    def test_documented_packet(self):
        self.assertEqual(decode(bytes.fromhex('03 44 d4 08 e8 0f 49')),
                         dict(version=3, battery=68, centiC=2260,
                              millivolts=4072, light=73))

    def test_cold_and_invalid_temperatures(self):
        for value in [-32768, -125]:
            packet = struct.pack('<BBhHB', 3, 100, value, 4200, 0)
            self.assertEqual(decode(packet)['centiC'], value)

    def test_wrong_version_and_out_of_range(self):
        for version, charge, light in [(2, 50, 20), (3, 101, 80), (3, 90, 101)]:
            with self.assertRaises(ValueError):
                decode(struct.pack('<BBhHB', version, charge, 2100, 3950, light))


class Budget(unittest.TestCase):
    def test_consistent_total(self):
        with (ROOT / 'parts.csv').open() as source:
            rows = list(csv.DictReader(source))
        self.assertTrue(rows)
        cost = sum(Decimal(r['eur']) * int(r['qty']) for r in rows)
        self.assertGreater(cost, 0)
        self.assertLessEqual(cost, Decimal('25.00'))
        for name in ['site/index.html', 'BOM.md']:
            text = (ROOT / name).read_text()
            self.assertIn(f'€{cost:.2f}', text)
            for row in rows:
                self.assertIn('https://www.tinytronics.nl/en/' + row['path'], text)
