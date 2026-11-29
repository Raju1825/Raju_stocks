#!/usr/bin/env python3
"""
Stock News Tracker MCP Server (HTTP-based)
Exposes stock news tracking functionality via HTTP REST API
"""

from flask import Flask, jsonify, request
from stock_news_tracker import StockNewsTracker
import logging

# Initialize Flask app
app = Flask(__name__)
app.logger.setLevel(logging.WARNING)

# Initialize tracker
tracker = StockNewsTracker()

@app.route('/', methods=['GET'])
def home():
    """Home endpoint - redirect to API info"""
    return jsonify({
        "message": "🚀 Stock News Tracker MCP Server",
        "status": "🟢 Running",
        "endpoints": {
            "health": "/health",
            "tools": "/api/tools",
            "symbols": "/api/symbols",
            "fetch_all_news": "/api/fetch_all_news",
            "fetch_bbc_news": "/api/fetch_bbc_news",
            "fetch_cnbc_news": "/api/fetch_cnbc_news",
            "fetch_stock_news": "/api/fetch_stock_news/<symbol>"
        }
    }), 200

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "🟢 MCP Server is running"}), 200

@app.route('/api/tools', methods=['GET'])
def list_tools():
    """List available tools"""
    return jsonify({
        "tools": [
            {
                "name": "fetch_all_news",
                "description": "Fetch the latest stock market news from multiple sources"
            },
            {
                "name": "fetch_bbc_news",
                "description": "Fetch BBC/Bloomberg financial news"
            },
            {
                "name": "fetch_cnbc_news",
                "description": "Fetch CNBC market news"
            },
            {
                "name": "fetch_stock_news",
                "description": "Fetch news for a specific stock symbol",
                "params": {"symbol": "Stock ticker symbol (e.g., AAPL)"}
            },
            {
                "name": "get_tracked_symbols",
                "description": "Get list of stock symbols being tracked"
            }
        ]
    }), 200

@app.route('/api/fetch_all_news', methods=['GET'])
def fetch_all_news():
    """Fetch all news"""
    print("📡 MCP: Fetching all news...")
    news = tracker.fetch_all_news()
    return jsonify({
        "status": "success",
        "count": len(news),
        "articles": [{k: v for k, v in article.items() if k != 'summary'} for article in news[:10]]
    }), 200

@app.route('/api/fetch_bbc_news', methods=['GET'])
def fetch_bbc_news():
    """Fetch BBC news"""
    print("📡 MCP: Fetching BBC news...")
    news = tracker.fetch_bbc_financial_news()
    return jsonify({
        "status": "success",
        "count": len(news),
        "articles": [{k: v for k, v in article.items() if k != 'summary'} for article in news]
    }), 200

@app.route('/api/fetch_cnbc_news', methods=['GET'])
def fetch_cnbc_news():
    """Fetch CNBC news"""
    print("📡 MCP: Fetching CNBC news...")
    news = tracker.fetch_cnbc_news()
    return jsonify({
        "status": "success",
        "count": len(news),
        "articles": [{k: v for k, v in article.items() if k != 'summary'} for article in news]
    }), 200

@app.route('/api/fetch_stock_news/<symbol>', methods=['GET'])
def fetch_stock_news(symbol):
    """Fetch news for a stock symbol"""
    symbol = symbol.upper()
    print(f"📡 MCP: Fetching news for {symbol}...")
    news = tracker.fetch_stock_specific_news(symbol)
    return jsonify({
        "status": "success",
        "symbol": symbol,
        "count": len(news),
        "articles": [{k: v for k, v in article.items() if k != 'summary'} for article in news]
    }), 200

@app.route('/api/symbols', methods=['GET'])
def get_symbols():
    """Get tracked symbols"""
    print("📡 MCP: Getting tracked symbols...")
    symbols = tracker.stock_symbols
    return jsonify({
        "status": "success",
        "count": len(symbols),
        "symbols": symbols
    }), 200

if __name__ == '__main__':
    import os
    
    port = int(os.environ.get('PORT', 5000))
    
    print("🚀 Starting Stock News Tracker MCP Server")
    print(f"📡 Listening on http://0.0.0.0:{port}")
    print("🔧 Available endpoints:")
    print("   GET /health - Health check")
    print("   GET /api/tools - List available tools")
    print("   GET /api/fetch_all_news - Fetch all news")
    print("   GET /api/fetch_bbc_news - Fetch BBC news")
    print("   GET /api/fetch_cnbc_news - Fetch CNBC news")
    print("   GET /api/fetch_stock_news/<symbol> - Fetch news for stock")
    print("   GET /api/symbols - Get tracked symbols")
    print("-" * 60)
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
