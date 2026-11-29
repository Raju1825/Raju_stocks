# Stock News Tracker MCP Server - Render Deployment Guide

## 🚀 Deploy to Render

### Prerequisites:
1. GitHub account with this repository pushed
2. Render account (https://render.com)

### Deployment Steps:

1. **Push code to GitHub**
   ```bash
   git add .
   git commit -m "Add MCP server and deployment files"
   git push origin main
   ```

2. **Go to Render Dashboard**
   - Visit https://render.com
   - Click "New +"
   - Select "Web Service"

3. **Connect GitHub Repository**
   - Select your GitHub repository
   - Connect your GitHub account if needed

4. **Configure Deployment**
   - **Name**: `stock-news-tracker-mcp1`
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn -w 4 -b 0.0.0.0:$PORT stock_news_mcp_server:app`
   - **Plan**: Free (or paid as needed)

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (2-3 minutes)

### 📡 After Deployment:

Your server will be available at:
```
https://stock-news-tracker-mcp1.onrender.com
```

### 🔗 API Endpoints (Render):

```bash
# Health Check
curl https://stock-news-tracker-mcp1.onrender.com/health

# List Tools
curl https://stock-news-tracker-mcp1.onrender.com/api/tools

# Fetch All News
curl https://stock-news-tracker-mcp1.onrender.com/api/fetch_all_news

# Fetch BBC News
curl https://stock-news-tracker-mcp1.onrender.com/api/fetch_bbc_news

# Fetch CNBC News
curl https://stock-news-tracker-mcp1.onrender.com/api/fetch_cnbc_news

# Fetch Stock News
curl https://stock-news-tracker-mcp1.onrender.com/api/fetch_stock_news/AAPL

# Get Symbols
curl https://stock-news-tracker-mcp1.onrender.com/api/symbols
```

### 📊 Monitoring:

- View logs in Render dashboard
- Monitor performance metrics
- Set up alerts for downtime

### 💡 Notes:

- Free tier on Render includes 750 hours/month
- Server will sleep after 15 mins of inactivity (free tier)
- Upgrade to Paid plan for 24/7 uptime
- Logs available in real-time in dashboard

### 🔄 Auto-Deploy:

Enable auto-deploy in Render settings to automatically deploy on GitHub push!
