import unittest
from datetime import date, timedelta
from unittest.mock import patch

import requests

from bhel_history import trading_history
from stock_news_mcp_server import app


class BhelHistoryTests(unittest.TestCase):
    def test_windows_use_ordered_unique_sessions_not_calendar_days(self):
        sessions = [
            {'CH_TIMESTAMP': (date(2025, 1, 1) + timedelta(days=2 * i)).isoformat(),
             'CH_SYMBOL': 'BHEL', 'CH_SERIES': 'EQ', 'CH_CLOSING_PRICE': i + 1,
             'CH_TOT_TRADED_QTY': i * 10}
            for i in range(51)
        ]
        rows = trading_history([*reversed(sessions), sessions[0]])
        self.assertEqual(len(rows), 51)
        self.assertIsNone(rows[18]['sma20'])
        self.assertEqual(rows[19]['sma20'], 10.5)
        self.assertIsNone(rows[48]['sma50'])
        self.assertEqual(rows[49]['sma50'], 25.5)
        self.assertEqual((rows[50]['sma20'], rows[50]['sma50'], rows[50]['volume']),
                         (41.5, 26.5, 500))

    @patch('stock_news_mcp_server.fetch_bhel_history', side_effect=requests.Timeout)
    def test_unavailable_history_is_not_an_empty_success(self, _fetch):
        response = app.test_client().get('/api/bhel/history')
        self.assertEqual(response.status_code, 503)
        self.assertIn('NSE', response.json['error'])
