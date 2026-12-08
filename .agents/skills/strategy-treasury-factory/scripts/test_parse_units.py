# design-owner: client:Strategy because this tests extraction of its treasury filings.
"""Unit test: weekly BTC tables printed '(in billions)' are stored in millions like every other week."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_8k import holdings

BLOCK = ('BTC Update On {d}, Strategy announced updates with respect to its bitcoin holdings: During Period {p} As of {a} '
         'BTC Acquired (1) Aggregate Purchase Price (in {u}) (2) Average Purchase Price (2) Aggregate BTC Holdings '
         'Aggregate Purchase Price (in billions) (2) Average Purchase Price (2) {vals} (1) The bitcoin purchases were made.')

class Units(unittest.TestCase):
    def row(self, u, vals):
        text = BLOCK.format(d='March 9, 2026', p='March 2, 2026 to March 8, 2026', a='March 8, 2026', u=u, vals=vals)
        rows, problems = holdings(text, 'https://example.test/8k')
        self.assertEqual(problems, []); return rows[0]

    def test_billions_week_is_stored_in_millions(self):  # Strategy 8-K filed Mar 9, 2026
        r = self.row('billions', '17,994 $1.28 $70,946 738,731 $56.04 $75,862')
        self.assertEqual(r['purchase_usd_m'], 1280.0)
        self.assertEqual(r['cost_usd_b'], 56.04)

    def test_millions_week_unchanged(self):  # Strategy 8-K filed Nov 30, 2026
        r = self.row('millions', '1,195 $ 71.5 $ 59,842 852,500 $ 64.30 $ 75,424')
        self.assertEqual(r['purchase_usd_m'], 71.5)

if __name__ == '__main__':
    unittest.main()
