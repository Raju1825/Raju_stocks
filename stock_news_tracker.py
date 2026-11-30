#!/usr/bin/env python3
"""
Stock News Tracker
Fetches and displays latest news about stocks using various sources
"""

import requests
import feedparser
import pandas as pd
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from collections import defaultdict
import json
import os
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timezone
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

WATCHLIST_FEEDS = (
    ('Mint Markets', 'livemint.com', 'https://www.livemint.com/rss/markets'),
    ('Investing.com', 'investing.com', 'https://in.investing.com/rss/news_25.rss'),
    ('The Economic Times', 'economictimes.indiatimes.com',
     'https://economictimes.indiatimes.com/markets/stocks/rssfeeds/2146842.cms'),
    ('CNBC-TV18', 'cnbctv18.com', 'https://www.cnbctv18.com/commonfeeds/v1/cne/rss/market.xml'),
)
WATCHLIST_NAMES = {
    'BHEL': re.compile(r'\b(?:BHEL|Bharat Heavy Electricals)\b', re.I),
    'ITC': re.compile(r'\bITC\b(?!\s+Hotels?\b)', re.I),
    'ANTHEM': re.compile(r'\b(?:ANTHEM|(?i:Anthem Biosciences))\b'),
    'IEX': re.compile(r'\b(?:IEX|Indian Energy Exchange)\b', re.I),
    'INFY': re.compile(r'\b(?:INFY|Infosys)\b', re.I),
    'IOB': re.compile(r'\b(?:IOB|Indian Overseas Bank)\b', re.I),
    'KIMS': re.compile(r'\b(?:KIMS|Krishna Institute of Medical Sciences)\b', re.I),
    'BAJAJHIND': re.compile(r'\b(?:BAJAJHIND|Bajaj Hindusthan Sugar)\b', re.I),
    'BALRAMCHIN': re.compile(r'\b(?:BALRAMCHIN|Balrampur Chini)\b', re.I),
    'CROMPTON': re.compile(r'\bCrompton\b', re.I),
    'CYIENTDLM': re.compile(r'\bCyient\s*DLM\b', re.I),
    'DEVYANI': re.compile(r'\b(?:DEVYANI|(?i:Devyani International))\b'),
    'ETERNAL': re.compile(r'\b(?:ETERNAL|Eternal(?=\s+(?i:Ltd|Limited|shares|stock|Q[1-4]|results|earnings)\b))\b'),
    'GMRAIRPORT': re.compile(r'\b(?:GMRAIRPORT|GMR Airports)\b', re.I),
    'GVT&D': re.compile(r'\b(?:GVT&D|GE Vernova T&D)\b', re.I),
    'HAPPSTMNDS': re.compile(r'\b(?:HAPPSTMNDS|Happiest Minds)\b', re.I),
    'HCL-INSYS': re.compile(r'\b(?:HCL-INSYS|HCL Infosystems)\b', re.I),
    'HDFCBANK': re.compile(r'\bHDFC\s*Bank\b', re.I),
    'HERITGFOOD': re.compile(r'\b(?:HERITGFOOD|Heritage Foods)\b', re.I),
    'IDFCFIRSTB': re.compile(r'\b(?:IDFCFIRSTB|IDFC First Bank)\b', re.I),
    'ITBEES': re.compile(r'\b(?:ITBEES|Nippon India ETF Nifty IT)\b', re.I),
    'ITCHOTELS': re.compile(r'\bITC\s*Hotels\b', re.I),
    'JIOFIN': re.compile(r'\b(?:JIOFIN|Jio Financial Services)\b', re.I),
}
IST = ZoneInfo('Asia/Kolkata')


def watchlist_cell(symbol, articles):
    """Pick the newest headline led by this company, not a market roundup."""
    for article in articles:
        title = article['title']
        match = WATCHLIST_NAMES[symbol].match(title)
        if not match:
            continue
        detail = title[match.end():].strip()
        if not detail or re.match(r'^(?:[,/&+]|\band\b|\bvs\.?\b|\bamong\b)', detail, re.I):
            continue
        detail = re.sub(r"^(?:['’]s\b|\b(?:Limited|Ltd)\b\.?)\s*", '', detail, flags=re.I)
        for pattern, label in (
            (r'\bexplore setting up (?:a )?mineral exchange\b', 'Mineral exchange proposal'),
            (r'\bblock (?:deal|trade|window)\b', 'Block trade'),
            (r'\b(?:orders?|contracts?)\b', 'Order update'),
            (r'\bdividends?\b', 'Dividend update'),
            (r'\b(?:earnings|results|profit|profits)\b', 'Earnings update'),
            (r'\b(?:share price|shares|stock price)\b', 'Share price update'),
        ):
            if re.search(pattern, detail, re.I):
                break
        else:
            label = f'{symbol} company update'
        return dict(article, label=label)
    return None


def _read_watchlist_feed(feed):
    source, domain, url = feed
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
    except requests.RequestException as exc:
        logging.warning('%s news unavailable: %s', source, exc)
        return []
    parsed = feedparser.parse(response.content)
    if parsed.bozo or not parsed.version:
        logging.warning('Invalid news feed from %s', source)
        return []
    articles = []
    for entry in parsed.entries:
        title = entry.get('title', '').strip()
        published = entry.get('published_parsed')
        link = entry.get('link', '')
        try:
            parts = urlsplit(link)
        except ValueError:
            continue
        host = parts.hostname or ''
        if not (title and published and parts.scheme == 'https' and parts.path.strip('/')
                and (host == domain or host.endswith('.' + domain))):
            continue
        stamp = datetime(*published[:6], tzinfo=timezone.utc)
        articles.append({'title': title, 'source': source, 'date': stamp.isoformat(), 'link': link})
    return articles


def fetch_watchlist_news():
    now = datetime.now(IST)
    news = {symbol: [] for symbol in WATCHLIST_NAMES}
    seen = set()
    with ThreadPoolExecutor(max_workers=len(WATCHLIST_FEEDS)) as pool:
        for articles in pool.map(_read_watchlist_feed, WATCHLIST_FEEDS):
            for article in articles:
                stamp = datetime.fromisoformat(article['date']).astimezone(IST)
                if stamp.date() != now.date() or stamp > now or article['link'] in seen:
                    continue
                seen.add(article['link'])
                for symbol, pattern in WATCHLIST_NAMES.items():
                    if pattern.search(article['title']):
                        news[symbol].append(dict(article, symbol=symbol))
    for articles in news.values():
        articles.sort(key=lambda item: item['date'], reverse=True)
    return news

class StockNewsTracker:
    """Track and fetch news related to stocks"""
    
    def __init__(self):
        self.news_sources = []
        self.stock_symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA']
        
    def fetch_bbc_financial_news(self):
        """Fetch financial news from BBC"""
        print("\n📰 Fetching BBC Financial News...")
        try:
            feed = feedparser.parse('https://feeds.bloomberg.com/markets/news.rss')
            news_items = []
            
            for entry in feed.entries[:10]:
                news_items.append({
                    'title': entry.get('title', 'N/A'),
                    'source': 'BBC/Bloomberg',
                    'date': entry.get('published', 'N/A'),
                    'link': entry.get('link', 'N/A'),
                    'summary': entry.get('summary', 'N/A')[:200]
                })
            
            return news_items
        except Exception as e:
            print(f"⚠️ Error fetching BBC news: {e}")
            return []
    
    def fetch_cnbc_news(self):
        """Fetch CNBC news"""
        print("\n📺 Fetching CNBC News...")
        try:
            feed = feedparser.parse('https://www.cnbc.com/id/100003114/device/rss/rss.html')
            news_items = []
            
            for entry in feed.entries[:10]:
                news_items.append({
                    'title': entry.get('title', 'N/A'),
                    'source': 'CNBC',
                    'date': entry.get('published', 'N/A'),
                    'link': entry.get('link', 'N/A'),
                    'summary': entry.get('summary', 'N/A')[:200]
                })
            
            return news_items
        except Exception as e:
            print(f"⚠️ Error fetching CNBC news: {e}")
            return []
    
    def fetch_seeking_alpha_news(self):
        """Fetch Seeking Alpha news"""
        print("\n📊 Fetching Seeking Alpha News...")
        try:
            feed = feedparser.parse('https://feeds.seekingalpha.com/feed/latest-news-headlines.xml')
            news_items = []
            
            for entry in feed.entries[:10]:
                news_items.append({
                    'title': entry.get('title', 'N/A'),
                    'source': 'Seeking Alpha',
                    'date': entry.get('published', 'N/A'),
                    'link': entry.get('link', 'N/A'),
                    'summary': entry.get('summary', 'N/A')[:200]
                })
            
            return news_items
        except Exception as e:
            print(f"⚠️ Error fetching Seeking Alpha news: {e}")
            return []
    
    def fetch_stock_specific_news(self, symbol):
        """Fetch news specific to a stock symbol using RSS feeds"""
        if symbol in WATCHLIST_NAMES:
            return fetch_watchlist_news()[symbol][:5]
        print(f"\n🔍 Searching news for {symbol}...")
        try:
            # Using Yahoo Finance RSS feed for stock-specific news
            feed = feedparser.parse(f'https://feeds.finance.yahoo.com/rss/2.0/headline?s={symbol}')
            news_items = []
            
            for entry in feed.entries[:5]:
                news_items.append({
                    'title': entry.get('title', 'N/A'),
                    'source': 'Yahoo Finance',
                    'symbol': symbol,
                    'date': entry.get('published', 'N/A'),
                    'link': entry.get('link', 'N/A'),
                    'summary': entry.get('summary', 'N/A')[:200]
                })
            
            return news_items
        except Exception as e:
            print(f"⚠️ Error fetching news for {symbol}: {e}")
            return []
    
    def fetch_all_news(self):
        """Fetch news from all sources"""
        all_news = []
        
        print("=" * 70)
        print("🚀 STOCK NEWS TRACKER - Fetching Latest News")
        print("=" * 70)
        
        # Fetch general financial news
        all_news.extend(self.fetch_bbc_financial_news())
        all_news.extend(self.fetch_cnbc_news())
        all_news.extend(self.fetch_seeking_alpha_news())
        
        # Fetch stock-specific news
        for symbol in self.stock_symbols[:3]:  # Fetch for top 3 symbols
            all_news.extend(self.fetch_stock_specific_news(symbol))
        
        return all_news
    
    def display_news(self, news_items):
        """Display news in a formatted table"""
        if not news_items:
            print("\n❌ No news items found")
            return
        
        print("\n" + "=" * 70)
        print("📰 LATEST STOCK NEWS")
        print("=" * 70)
        
        # Group by source
        news_by_source = defaultdict(list)
        for item in news_items:
            source = item.get('source', 'Unknown')
            news_by_source[source].append(item)
        
        # Display grouped news
        for source, items in news_by_source.items():
            print(f"\n📌 {source} ({len(items)} articles)")
            print("-" * 70)
            
            for idx, item in enumerate(items, 1):
                print(f"\n  {idx}. {item.get('title', 'N/A')[:60]}...")
                if 'symbol' in item:
                    print(f"     Stock: {item['symbol']}")
                print(f"     Date: {item.get('date', 'N/A')[:16]}")
                print(f"     Link: {item.get('link', 'N/A')[:60]}...")
        
        print("\n" + "=" * 70)
    
    def save_to_csv(self, news_items, filename='stock_news.csv'):
        """Save news to CSV file"""
        if not news_items:
            print("\n❌ No news to save")
            return
        
        try:
            df = pd.DataFrame(news_items)
            df.to_csv(filename, index=False)
            print(f"\n✅ News saved to {filename}")
        except Exception as e:
            print(f"\n❌ Error saving to CSV: {e}")
    
    def save_to_json(self, news_items, filename='stock_news.json'):
        """Save news to JSON file"""
        if not news_items:
            print("\n❌ No news to save")
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(news_items, f, indent=2, ensure_ascii=False)
            print(f"✅ News saved to {filename}")
        except Exception as e:
            print(f"❌ Error saving to JSON: {e}")


def main():
    """Main function to run the stock news tracker"""
    tracker = StockNewsTracker()
    
    # Fetch all news
    news_items = tracker.fetch_all_news()
    
    # Display results
    tracker.display_news(news_items)
    
    # Save results
    if news_items:
        tracker.save_to_csv(news_items)
        tracker.save_to_json(news_items)
        print(f"\n📊 Total news items fetched: {len(news_items)}")
    
    return news_items


if __name__ == "__main__":
    main()
