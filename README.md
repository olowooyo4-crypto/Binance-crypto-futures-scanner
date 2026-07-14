# Futures Signal Scanner

Mobile-ready crypto futures scanner for Binance USDT-margined perpetual contracts.

## How it works

- Scans all active Binance USDT futures pairs
- Uses your Pine Script logic: `y=2` bars on **1H** and **4H** timeframes
- Fires signal only when **both** timeframes move in the **same direction**
- No delay — uses latest closed bar data

## Files

- `index.html` — Mobile-friendly web app
- `server.js` — Node.js proxy server (bypasses browser CORS)
- `package.json` — Dependencies

## Quick start (no Python needed)

### Option 1: Free hosting (recommended for phone)

1. Create a free account on [Railway.app](https://railway.app) or [Render.com](https://render.com)
2. Create a new project and connect your GitHub repo (or upload these files)
3. Deploy — you'll get a public URL
4. Open that URL on your phone's Chrome browser
5. Tap **Scan Now**

### Option 2: Run on your PC/laptop

```bash
npm install
npm start
# Open http://localhost:3000 on your phone (same WiFi)
```

## Why a server is needed

Browsers block direct requests from a webpage to Binance (CORS policy). The Node.js server acts as a proxy, fetching data from Binance and serving it to the app without CORS errors.

## Auto-refresh

Tap **Auto: ON** to scan automatically every 60 seconds.
