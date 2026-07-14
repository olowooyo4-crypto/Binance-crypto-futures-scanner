# Futures Signal Scanner

One file. No server. No installation. Just open on your phone.

## How to use

1. Open `index.html` in Chrome on your Android phone
2. Tap **Start Scanner**
3. Wait a few minutes for candles to close
4. Signals appear automatically when 1H and 4H move in the same direction

## How it works

- Uses Binance WebSocket (no CORS, no server needed)
- Scans ~120 popular USDT futures pairs
- Signals fire only when **both 1H and 4H** move together
- y=2 bars lookback (your exact setting)

## Add to home screen

1. Open `index.html` in Chrome
2. Tap the 3-dot menu
3. Tap **"Add to Home screen"**
4. Now it works like an app

## Notes

- First signals appear after 2 candles close (1-2 hours for 1H, 4-8 hours for 4H)
- Keep the page open for auto-refresh
- Tap **Auto: ON** to scan every 60 seconds
