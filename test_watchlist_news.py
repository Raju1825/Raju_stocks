import unittest
from datetime import datetime, timezone
from email.utils import format_datetime
from unittest.mock import patch

from bs4 import BeautifulSoup

from stock_news_mcp_server import app


class WatchlistNewsTests(unittest.TestCase):
    @patch('stock_news_mcp_server.load_nse_quote', return_value=None)
    @patch('stock_news_tracker.requests.get')
    def test_cells_only_show_current_stock_articles_from_the_publisher(self, get, _quote):
        today = format_datetime(datetime.now(timezone.utc))
        items = [
            ('ITC, BHEL and others in focus today', 'www.livemint.com/list', today),
            ('Market movers include BHEL and ITC', 'www.livemint.com/movers', today),
            ('Bharat Heavy Electricals wins order', 'www.livemint.com/order', today),
            ('IEX board votes to explore setting up mineral exchange', 'www.livemint.com/proposal', today),
            ('ITC Hotels results', 'www.livemint.com/hotels', today),
            ('ITC earnings', 'www.livemint.com.example.org/results', today),
            ('ITC outlook', 'www.livemint.com/outlook', 'Sat, 01 Jan 2000 12:00:00 GMT'),
        ]
        get.return_value.content = ('<rss version="2.0"><channel>' + ''.join(
            f'<item><title>{title}</title><link>https://{url}</link><pubDate>{date}</pubDate></item>'
            for title, url, date in items) + '</channel></rss>').encode()
        client = app.test_client()
        page = client.get('/', headers={'Accept': 'text/html'})
        rows = BeautifulSoup(page.data, 'html.parser').select('tbody tr')
        symbols = [row.th.a.text for row in rows]
        self.assertEqual(symbols, sorted(symbols))
        by_symbol = dict(zip(symbols, rows))
        self.assertEqual(get.call_count, 4)
        link = by_symbol['BHEL'].select('td')[5].find('a')
        self.assertEqual(link['href'], 'https://www.livemint.com/order')
        self.assertEqual(by_symbol['BHEL'].select('td')[5].get_text(strip=True), 'Order update')
        self.assertEqual(by_symbol['ITC'].select('td')[5].get_text(strip=True), '')
        self.assertEqual(by_symbol['IEX'].select('td')[5].get_text(strip=True), 'Mineral exchange proposal')
        hotels = by_symbol['ITCHOTELS']
        self.assertEqual(hotels.select('td')[5].a['href'], 'https://www.livemint.com/hotels')
        payload = client.get('/api/fetch_stock_news/itc').get_json()
        self.assertEqual(payload['count'], 2)
