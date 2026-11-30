# Raju_stocks - Stock News Tracker MCP Server

A Python-based stock news tracker that fetches real-time financial news from multiple sources via MCP (Model Context Protocol) API.

## 🎯 Features

- **Multi-source News Aggregation**: BBC/Bloomberg, CNBC, Seeking Alpha, Yahoo Finance
- **Stock-specific News**: Track news for 7 major stocks (AAPL, GOOGL, MSFT, AMZN, TSLA, META, NVDA)
- **REST API**: HTTP endpoints for easy integration
- **MCP Server**: Model Context Protocol server for AI integration
- **Multiple Formats**: CSV and JSON output for data analysis

## 🚀 Quick Start

### Local Development

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the tracker**:
   ```bash
   python3 stock_news_tracker.py
   ```
   This generates `stock_news.csv` and `stock_news.json`

3. **Start MCP Server**:
   ```bash
   python3 stock_news_mcp_server.py
   ```
   Open `http://localhost:5000/` for the watchlist, sorted alphabetically by stock symbol. Buy prices are displayed as
   fixed INR values for each stock in `WATCHLIST_BUY_PRICES` in
   [stock_news_mcp_server.py](./stock_news_mcp_server.py). Refreshing requests the latest last-traded price from
   the [NSE cash-market MCP service](https://www.nseindia.com/nse-mcp) using
   `cm_get_stock_quote`. The watchlist displays the last price in bold without a
   timestamp. Last Price is green above that stock's buy
   price, red at or below it, and uncolored when the quote is unavailable.
   Historical charts use a separate NSE feed.
   The fair price estimate multiplies the sum of four reported quarterly EPS
   figures by an assumed fair P/E (the cited sector benchmark). Its dated inputs
   are maintained in [valuation.py](./valuation.py); it is not a live quote or broker target.
   The additional equities use Screener's quarterly EPS through September 2026 and
   Groww's industry P/E observed on November 30, 2026. GVT&D uses the standalone
   quarters flagged by Screener. Nonpositive trailing EPS, missing verified inputs,
   and ETFs without company earnings produce no estimate.
   The watchlist shows only the base estimate in the fair price column. In the
   valuation API, conservative, base, and optimistic scenarios hold EPS constant and use 80%, 100%,
   and 120% of that sector P/E. Upside is `(fair price - last price) / last price * 100`,
   using the unrounded estimate. When NSE is unavailable the estimates remain visible,
   but the JSON API returns `null` for the market price, timestamp, and upside.
   The watchlist includes the NSE 52-week high and low. Select any watchlist stock
   to see that stock's closing prices for the last 12 completed calendar months
   (oldest first, excluding the current month in India).
   Each month uses the last available equity trading session's close from NSE
   Bhavcopy MCP, not its intraday last traded price.
   Each stock's News cell shows one 2–3 word link for the latest qualifying
   headline led by that company today (India time), or stay blank. Hover for the full
   headline and publisher. The stock-news API still returns up to five matching
   headlines from Mint Markets, Investing.com, The Economic Times and CNBC-TV18.
   The three target columns (events, brokers, results) show
   manually curated INR targets from [published_targets.py](./published_targets.py).
   Each entry cites a dated source that explicitly names the stock and target.
   The November 30, 2026 review covers all 23 watchlist symbols. Events require
   an explicit link to a named catalyst; Results require an earnings review.
   Brokers shows a selected dated brokerage call, not a consensus. When the same
   report qualifies for two columns, it is one opinion, not independent confirmation.
   These entries do not refresh with NSE quotes. A blank category displays
   “No published target”; no target is inferred from headlines or earnings.
   Select **BHEL** (`/stocks/BHEL`) for its last traded price and
   52-week low/high in INR. Refresh to request a new quote from NSE; if NSE
   cannot supply it, the table shows an unavailable message.
   The page also charts daily NSE closing prices and traded share volume over the
   past 180 calendar days. The 20- and 50-session simple moving averages start
   only when enough observations exist. Historical data is requested separately
   so an NSE outage does not hide the company profile or the dated financial
   highlights and links to BHEL's full annual statements.
   The root URL returns the endpoint directory to JSON clients; `/api/` endpoints still return JSON.

### 📡 API Endpoints

**OpenBB Workspace:** In [OpenBB Workspace](https://pro.openbb.co), choose **Add data**
and connect a custom backend using this server's reachable HTTPS base URL (not
`/widgets.json`). Add **BHEL NSE Quote** to your dashboard. The widget and BHEL detail page
both request quotes directly from NSE. If NSE is unavailable, the widget endpoint
returns HTTP 503 rather than substituting another provider's price.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/widgets.json` | GET | OpenBB Workspace widget definitions |
| `/api/bhel/quote` | GET | One BHEL quote row for OpenBB, with INR prices and NSE timestamp |
| `/api/valuation/<symbol>` | GET | Watchlist valuation inputs, sources and scenarios, or an unavailable reason |
| `/api/bhel/history` | GET | Chronological BHEL sessions for the charts and OpenBB Trading History widget; HTTP 503 if unavailable |
| `/api/tools` | GET | List available tools |
| `/api/fetch_all_news` | GET | Fetch news from all sources |
| `/api/fetch_bbc_news` | GET | Fetch BBC/Bloomberg news |
| `/api/fetch_cnbc_news` | GET | Fetch CNBC news |
| `/api/fetch_stock_news/<symbol>` | GET | Fetch news for stock (e.g., AAPL) |
| `/api/symbols` | GET | Get tracked symbols |

### 💻 Example Usage

```bash
# Health check
curl http://localhost:5000/health

# Fetch Apple news
curl http://localhost:5000/api/fetch_stock_news/AAPL

# Get all tracked symbols
curl http://localhost:5000/api/symbols
```

## 🌐 Cloud Deployment

### Deploy to Render

See [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md) for step-by-step deployment guide.

**Live URL**: `https://stock-news-tracker-mcp1.onrender.com` (after deployment)

## 📂 Project Structure

```
├── stock_news_tracker.py      # Main tracker class
├── stock_news_mcp_server.py   # MCP server (Flask)
├── requirements.txt            # Python dependencies
├── Procfile                     # Render deployment config
├── runtime.txt                  # Python version
├── RENDER_DEPLOYMENT.md         # Deployment guide
└── stock_news.{csv,json}       # Generated output
```

## 🔧 Configuration

### Tracked Symbols

Edit `stock_news_tracker.py` line 18:
```python
self.stock_symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA']
```

## 📊 Output Formats

### CSV
Tabular format suitable for Excel/Sheets analysis
```
title,source,date,link,summary,symbol
```

### JSON
Structured format for programmatic access
```json
[
  {
    "title": "...",
    "source": "BBC/Bloomberg",
    "date": "...",
    "link": "...",
    "symbol": "AAPL"
  }
]
```

## 🛠️ Tech Stack

- **Python 3.11+**
- **Flask**: Web framework
- **Feedparser**: RSS feed parsing
- **Requests**: HTTP requests
- **BeautifulSoup**: HTML parsing
- **Gunicorn**: WSGI server
- **Render**: Cloud hosting

## 📝 License

MIT License

## 👨‍💻 Author

Raju1825
