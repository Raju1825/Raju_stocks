#!/usr/bin/env python3
"""
Stock News Tracker MCP Server (HTTP-based)
Exposes stock news tracking functionality via HTTP REST API
"""

import json
import logging
import math
import os
from calendar import monthrange
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

import requests
from flask import Flask, abort, jsonify, make_response, render_template, request

from bhel_history import fetch_bhel_history
from published_targets import PUBLISHED_TARGETS, TARGET_COLUMNS
from valuation import scenario_valuation
from stock_news_tracker import StockNewsTracker, fetch_watchlist_news, watchlist_cell

app = Flask(__name__)
app.logger.setLevel(logging.WARNING)
tracker = StockNewsTracker()
WATCHLIST_BUY_PRICES = {
    'BHEL': 414, 'ITC': 354, 'ANTHEM': 570, 'IEX': 166,
    'INFY': 1425, 'IOB': 40, 'KIMS': 254,
    'BAJAJHIND': 13, 'BALRAMCHIN': 377, 'CROMPTON': 353, 'CYIENTDLM': 265,
    'DEVYANI': 170, 'ETERNAL': 284, 'GMRAIRPORT': 88, 'GVT&D': 138,
    'HAPPSTMNDS': 584, 'HCL-INSYS': 14, 'HDFCBANK': 860, 'HERITGFOOD': 417,
    'IDFCFIRSTB': 76, 'ITBEES': 45, 'ITCHOTELS': 595, 'JIOFIN': 295,
}
NSE_MCP_URL = 'https://mcp.nseindia.in/cmmkt/mcp'
NSE_HISTORY_MCP_URL = 'https://mcp.nseindia.in/bhavcopy/cm/mcp'


def call_nse_tool(url, tool, arguments):
    with requests.Session() as session:
        session.headers.update({'Accept': 'application/json, text/event-stream'})

        def post(method, params, request_id=None):
            message = {'jsonrpc': '2.0', 'method': method, 'params': params}
            if request_id is not None:
                message['id'] = request_id
            response = session.post(url, json=message, timeout=6)
            response.raise_for_status()
            if request_id is None:
                return
            envelope = response.json()
            if envelope.get('id') != request_id or 'error' in envelope:
                raise ValueError(f'NSE MCP {method} failed: {envelope.get("error")}')
            if method == 'initialize' and 'Mcp-Session-Id' in response.headers:
                session.headers['Mcp-Session-Id'] = response.headers['Mcp-Session-Id']
            return envelope['result']

        version = '2025-03-26'
        init = post('initialize', {'protocolVersion': version, 'capabilities': {},
                                   'clientInfo': {'name': 'stock-tracker', 'version': '1.0'}}, 1)
        if init['protocolVersion'] != version:
            raise ValueError('Unsupported NSE MCP protocol version')
        session.headers['MCP-Protocol-Version'] = version
        post('notifications/initialized', {})
        result = post('tools/call', {'name': tool, 'arguments': arguments}, 2)

    if result.get('isError'):
        raise ValueError(f'NSE MCP tool {tool} returned an error')
    text = next((item['text'] for item in result['content'] if item['type'] == 'text'), None)
    if not text:
        raise ValueError('NSE MCP returned no quote content')
    return json.loads(text)


def fetch_nse_quote(symbol):
    stock = call_nse_tool(NSE_MCP_URL, 'cm_get_stock_quote', {'symbol': symbol})['stock']
    if stock['symbol'] != symbol or stock['series'] != 'EQ':
        raise ValueError('NSE returned a different stock')
    values = (stock['lastTradedPrice'], stock['fiftyTwoWeekLow'], stock['fiftyTwoWeekHigh'])
    if not all(type(value) in (int, float) and math.isfinite(value) and value > 0 for value in values):
        raise ValueError('Incomplete NSE price data')
    previous_close = stock.get('preClosePrice')
    if not (type(previous_close) in (int, float) and math.isfinite(previous_close) and previous_close > 0):
        app.logger.warning('%s previous close unavailable from NSE', symbol)
        previous_close = None
    return {
        'symbol': symbol, 'last_price': values[0], 'low_52w': values[1],
        'previous_close': previous_close,
        'high_52w': values[2], 'as_of': stock['latestTimestamp'],
    }


def load_nse_quote(symbol):
    try:
        return fetch_nse_quote(symbol)
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        app.logger.warning('%s quote unavailable: %s', symbol, exc)
        return None


def completed_months(today):
    current = today.year * 12 + today.month - 1
    return [date(i // 12, i % 12 + 1, 1) for i in range(current - 12, current)]


@lru_cache(maxsize=48)
def quarter_closes(symbol, months):
    last = months[-1]
    end = last.replace(day=monthrange(last.year, last.month)[1])
    history = call_nse_tool(NSE_HISTORY_MCP_URL, 'get_stock_history', {
        'symbol': symbol, 'months': 3, 'endDate': end.isoformat(),
    })
    latest = {}
    for row in history['data']:
        if row['symbol'] != symbol or row['series'] != 'EQ':
            continue
        day = date.fromisoformat(row['date'])
        month = day.replace(day=1)
        if month in months and (month not in latest or day > latest[month][0]):
            latest[month] = (day, row['close'])
    closes = {}
    for month, (_, price) in latest.items():
        if type(price) not in (int, float) or not math.isfinite(price) or price <= 0:
            raise ValueError(f'Invalid {symbol} closing price for {month}')
        closes[month] = price
    if len(closes) != len(months):
        raise ValueError(f'Incomplete monthly history for {symbol} through {end}')
    return closes


def monthly_history(symbol, months):
    prices = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(quarter_closes, symbol, tuple(months[i:i + 3]))
                for i in range(0, len(months), 3)]
        for job in jobs:
            try:
                prices.update(job.result())
            except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
                app.logger.warning('%s month-end closes unavailable: %s', symbol, exc)
    return prices


@app.get('/widgets.json')
def workspace_widgets():
    return app.send_static_file('widgets.json')


@app.get('/api/bhel/quote')
def workspace_bhel_quote():
    quote = load_nse_quote('BHEL')
    if quote is None:
        return jsonify(error='Quote unavailable from NSE.'), 503
    return jsonify([quote])


@app.after_request
def allow_workspace_reads(response):
    if request.endpoint in {'workspace_widgets', 'workspace_bhel_quote', 'bhel_history'}:
        response.headers['Access-Control-Allow-Origin'] = 'https://pro.openbb.co'
        response.headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Accept'
    return response


@app.get('/api/bhel/history')
def bhel_history():
    try:
        return jsonify(fetch_bhel_history())
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        app.logger.warning('BHEL history unavailable: %s', exc)
        return jsonify(error='BHEL trading history unavailable from NSE.'), 503


@app.get('/api/valuation/<symbol>')
def stock_valuation(symbol):
    if symbol not in WATCHLIST_BUY_PRICES:
        abort(404)
    return jsonify(scenario_valuation(symbol, load_nse_quote(symbol)))


@app.get('/')
def home():
    """Show the welcome heading in browsers and the endpoint directory to API clients."""
    info = {
        "message": "🚀 Stock News Tracker MCP Server",
        "status": "🟢 Running",
        "endpoints": {
            "health": "/health",
            "bhel_quote": "/api/bhel/quote",
            "bhel_history": "/api/bhel/history",
            "valuation": "/api/valuation/<symbol>",
            "openbb_widgets": "/widgets.json",
            "tools": "/api/tools",
            "symbols": "/api/symbols",
            "fetch_all_news": "/api/fetch_all_news",
            "fetch_bbc_news": "/api/fetch_bbc_news",
            "fetch_cnbc_news": "/api/fetch_cnbc_news",
            "fetch_stock_news": "/api/fetch_stock_news/<symbol>"
        }
    }
    preferred = request.accept_mimetypes.best_match(['application/json', 'text/html'])
    if preferred == 'text/html':
        with ThreadPoolExecutor(max_workers=4) as pool:
            quotes = dict(zip(WATCHLIST_BUY_PRICES, pool.map(load_nse_quote, WATCHLIST_BUY_PRICES)))
        news = fetch_watchlist_news()
        response = make_response(render_template(
            'home.html', quotes=quotes, buy_prices=WATCHLIST_BUY_PRICES,
            news={s: watchlist_cell(s, news[s]) for s in quotes},
            valuations={s: scenario_valuation(s, q) for s, q in quotes.items()},
            target_columns=TARGET_COLUMNS, targets=PUBLISHED_TARGETS
        ))
    else:
        response = jsonify(info)
    response.vary.add('Accept')
    return response


@app.get('/stocks/<symbol>')
def stock_dashboard(symbol):
    if symbol not in WATCHLIST_BUY_PRICES:
        abort(404)
    months = completed_months(datetime.now(ZoneInfo('Asia/Kolkata')).date())
    return render_template('stock.html', symbol=symbol, quote=load_nse_quote(symbol),
                           months=months, closes=monthly_history(symbol, months))


@app.get('/health')
def health():
    """Health check endpoint"""
    return jsonify({"status": "🟢 MCP Server is running"})


@app.get('/api/tools')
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
    })


def _news_response(news, *, limit=None, symbol=None):
    articles = news if limit is None else news[:limit]
    payload = {
        "status": "success",
        "count": len(news),
        "articles": [
            {key: value for key, value in article.items() if key != 'summary'}
            for article in articles
        ],
    }
    if symbol is not None:
        payload["symbol"] = symbol
    return jsonify(payload)


@app.get('/api/fetch_all_news')
def fetch_all_news():
    return _news_response(tracker.fetch_all_news(), limit=10)


@app.get('/api/fetch_bbc_news')
def fetch_bbc_news():
    return _news_response(tracker.fetch_bbc_financial_news())


@app.get('/api/fetch_cnbc_news')
def fetch_cnbc_news():
    return _news_response(tracker.fetch_cnbc_news())


@app.get('/api/fetch_stock_news/<symbol>')
def fetch_stock_news(symbol):
    symbol = symbol.upper()
    return _news_response(tracker.fetch_stock_specific_news(symbol), symbol=symbol)


@app.get('/api/symbols')
def get_symbols():
    symbols = tracker.stock_symbols
    return jsonify(status="success", count=len(symbols), symbols=symbols)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
