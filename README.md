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
   Server runs on `http://localhost:5000`

### 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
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
