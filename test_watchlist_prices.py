import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

from stock_news_mcp_server import app


class WatchlistPriceTests(unittest.TestCase):
    def test_last_price_color_compares_each_stocks_buy_price(self):
        buys = {'BHEL': 99, 'ITC': 100, 'INFY': 101, 'IEX': 50}

        def quote(symbol):
            if symbol != 'IEX':
                return {'last_price': 100, 'previous_close': 110, 'low_52w': 90,
                        'high_52w': 120, 'as_of': 'test'}

        with patch('stock_news_mcp_server.WATCHLIST_BUY_PRICES', buys), \
                patch('stock_news_mcp_server.load_nse_quote', side_effect=quote), \
                patch('stock_news_mcp_server.fetch_watchlist_news', return_value=dict.fromkeys(buys, [])):
            page = app.test_client().get('/', headers={'Accept': 'text/html'})
        rows = BeautifulSoup(page.data, 'html.parser').select('tbody tr')
        cells = {row.th.a.text: row.select('td')[2] for row in rows}
        self.assertEqual(cells['BHEL'].get_text(strip=True), '100.00')
        classes = {symbol: [s['class'][0] for s in cell.select('strong[class]')]
                   for symbol, cell in cells.items()}
        self.assertEqual(classes, {'BHEL': ['above-buy'], 'ITC': ['at-or-below-buy'],
                                   'INFY': ['at-or-below-buy'], 'IEX': []})
