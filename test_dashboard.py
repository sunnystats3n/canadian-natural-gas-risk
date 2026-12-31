import math
import statistics
import unittest
from dashboard import analyze, portfolio, read
from refresh_storage import extract


class Markets(unittest.TestCase):
    def setUp(self):
        self.prices = read('prices.csv')
        self.stocks = read('storage.csv')
        self.rows = analyze(self.prices, self.stocks)['prices']

    def test_basis(self):
        for r in self.rows:
            self.assertAlmostEqual(r['basis'], r['aeco'] - r['henry'])

    def test_long_short(self):
        for row in portfolio(self.rows):
            self.assertAlmostEqual(row['cumulative'], 10000*(row['basis']-self.rows[0]['basis']))
            self.assertLessEqual(row['drawdown'], 0)

    def test_flat(self):
        self.assertTrue(all(r['pnl'] == 0 for r in portfolio(self.rows, 0, 0)))

    def test_window(self):
        self.assertIsNone(self.rows[5]['henry6'])
        moves = [math.log(b['henry']/a['henry']) for a, b in zip(self.rows, self.rows[1:7])]
        self.assertAlmostEqual(self.rows[6]['henry6'], statistics.stdev(moves)*math.sqrt(12)*100)

    def test_missing_month(self):
        with self.assertRaises(ValueError):
            analyze(self.prices[:2]+self.prices[3:], self.stocks)

    def test_invalid_price(self):
        self.prices[1]['aeco'] = 'nan'
        with self.assertRaises(ValueError):
            analyze(self.prices, self.stocks)

    def test_storage(self):
        records = [dict(GEO=geo, REF_DATE=r['month'], VALUE=r['thousand_m3'],
                        UOM='Cubic metres', SCALAR_FACTOR='thousands',
                        series='Closing inventory, storage')
                   for r in self.stocks for geo in ('Canada', 'Alberta')]
        result = extract(records, self.stocks[0]['month'])
        self.assertEqual(result, self.stocks)
        self.assertAlmostEqual(analyze(self.prices, result)['storage'][0]['bcm'],
                               float(result[0]['thousand_m3'])/1e6)
