import unittest

from valuation import scenario_valuation


class ScenarioTests(unittest.TestCase):
    def test_infosys_uses_four_quarters_and_industry_multiple(self):
        result = scenario_valuation('INFY', None)
        self.assertEqual(result['eps'], 75.80)
        self.assertEqual(result['scenarios']['base']['fair_price'], 1464.46)

    def test_unavailable_models_explain_why(self):
        for symbol, reason in [('ITBEES', 'ETF'), ('CROMPTON', 'not positive'),
                               ('NO-DATA', 'Missing verified')]:
            with self.subTest(symbol=symbol):
                result = scenario_valuation(symbol, None)
                self.assertIsNone(result['scenarios'])
                self.assertIn(reason, result['reason'])

    def test_itc_sensitivity_and_signed_upside(self):
        rows = scenario_valuation('ITC', {'last_price': 300, 'as_of': 'test'})['scenarios']
        self.assertEqual([(r['fair_price'], r['upside_pct']) for r in rows.values()],
                         [(226.80, -24.40), (283.50, -5.50), (340.20, 13.40)])

    def test_missing_quote_keeps_prices_without_upside(self):
        result = scenario_valuation('BHEL', None)
        self.assertIsNone(result['market_price'])
        self.assertEqual(result['scenarios']['base']['fair_price'], 202.12)
        self.assertTrue(all(s['upside_pct'] is None for s in result['scenarios'].values()))
