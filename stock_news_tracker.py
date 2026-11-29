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
