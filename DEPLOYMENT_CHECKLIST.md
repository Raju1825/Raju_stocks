📋 RENDER DEPLOYMENT CHECKLIST
══════════════════════════════════════════════════════════════════════════

🔄 PRE-DEPLOYMENT
  ☐ Have GitHub account
  ☐ Have Render account (https://render.com)
  ☐ GitHub connected to Render
  ☐ Repository pushed to GitHub (Raju1825/Raju_stocks)

🌐 DEPLOYMENT STEPS
  ☐ Go to https://render.com/dashboard
  ☐ Click "New +" button
  ☐ Select "Web Service"
  ☐ Click "Connect" for Raju1825/Raju_stocks
  ☐ Authorize Render access to GitHub
  ☐ Fill in service configuration:
    ☐ Name: stock-news-tracker-mcp1
    ☐ Environment: Python 3
    ☐ Build: pip install -r requirements.txt
    ☐ Start: gunicorn -w 4 -b 0.0.0.0:$PORT stock_news_mcp_server:app
    ☐ Plan: Free or Starter Pro
    ☐ Branch: main
  ☐ Click "Create Web Service"
  ☐ Wait for deployment (2-3 minutes)
  ☐ Check status is "Live"

✅ POST-DEPLOYMENT
  ☐ Note your service URL
  ☐ Test /health endpoint
  ☐ Test /api/tools endpoint
  ☐ Test /api/fetch_stock_news/AAPL endpoint
  ☐ Check logs for errors
  ☐ Enable auto-deploy (optional)
  ☐ Monitor performance metrics

══════════════════════════════════════════════════════════════════════════

🎯 CONFIGURATION REFERENCE
══════════════════════════════════════════════════════════════════════════

Service Name:         stock-news-tracker-mcp1
Environment:          Python 3
Build Command:        pip install -r requirements.txt
Start Command:        gunicorn -w 4 -b 0.0.0.0:$PORT stock_news_mcp_server:app
GitHub Repo:          Raju1825/Raju_stocks
Branch:               main
Plan:                 Free (750 hrs/month) or Starter Pro ($7/month)
Auto-deploy:          Recommended (enabled)

Python Version:       3.11 (from runtime.txt)
Framework:            Flask 3.0.0
Server:               Gunicorn 21.2.0
Workers:              4

══════════════════════════════════════════════════════════════════════════

🔗 AFTER DEPLOYMENT - YOUR URLS
══════════════════════════════════════════════════════════════════════════

Base URL:
  https://stock-news-tracker-mcp1.onrender.com

API Endpoints:
  Health:              /health
  Tools:               /api/tools
  Symbols:             /api/symbols
  All News:            /api/fetch_all_news
  BBC News:            /api/fetch_bbc_news
  CNBC News:           /api/fetch_cnbc_news
  Stock News:          /api/fetch_stock_news/{SYMBOL}

Example Requests:
  curl https://stock-news-tracker-mcp1.onrender.com/health
  curl https://stock-news-tracker-mcp1.onrender.com/api/symbols
  curl https://stock-news-tracker-mcp1.onrender.com/api/fetch_stock_news/AAPL

══════════════════════════════════════════════════════════════════════════

🐛 TROUBLESHOOTING GUIDE
══════════════════════════════════════════════════════════════════════════

Issue: Deployment Failed
  ✓ Check Build Logs tab
  ✓ Verify requirements.txt is valid
  ✓ Check Python version compatibility
  → Solution: Fix issues and re-deploy

Issue: API Returns 404 Error
  ✓ Check endpoint URL is correct
  ✓ Verify server is running (not sleeping)
  ✓ Check service logs
  → Solution: Wait if sleeping, check logs for errors

Issue: Server Keeps Sleeping (Free Tier)
  ✓ This is normal - free tier sleeps after 15 mins
  ✓ First request wakes it (takes 10-30 seconds)
  → Solution: Upgrade to Starter Pro for 24/7 uptime

Issue: Slow Response Times
  ✓ Check if server is waking up from sleep
  ✓ Monitor CPU/Memory in Metrics tab
  ✓ Check database/API calls in logs
  → Solution: Upgrade plan or optimize code

══════════════════════════════════════════════════════════════════════════

💡 TIPS FOR SUCCESS
══════════════════════════════════════════════════════════════════════════

1. Enable Auto-Deploy
   • Go to Service Settings
   • Enable "Auto-deploy on push"
   • Future updates deploy automatically

2. Set Environment Variables (if needed)
   • Go to Environment tab
   • Add FLASK_ENV=production
   • Add LOG_LEVEL=INFO

3. Monitor Regularly
   • Check logs daily for errors
   • Monitor Metrics tab for performance
   • Set up alerts for failures

4. Keep Code Updated
   • Push changes to GitHub
   • Auto-deploy will handle the rest
   • No manual deployments needed

5. Test Before Production
   • Use Render free tier for testing
   • Test all endpoints thoroughly
   • Monitor for 24 hours before scaling

══════════════════════════════════════════════════════════════════════════

📞 SUPPORT
══════════════════════════════════════════════════════════════════════════

Render Documentation:
  https://docs.render.com

Flask Documentation:
  https://flask.palletsprojects.com

Python Documentation:
  https://python.org

GitHub:
  https://github.com/Raju1825/Raju_stocks

══════════════════════════════════════════════════════════════════════════

✨ DEPLOYMENT STARTED!

Your Stock News Tracker MCP1 is ready to deploy. Follow the steps above
to get your application live on Render.

Good luck! 🚀

══════════════════════════════════════════════════════════════════════════
