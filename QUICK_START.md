# One-Command Setup

Copy the ENTIRE block below, paste it into Termux, and press Enter:

```bash
mkdir -p ~/futures-bot && cd ~/futures-bot && cat > package.json << 'EOF'
{
  "name": "futures-signal-bot",
  "version": "1.0.0",
  "main": "bot.js",
  "scripts": {
    "start": "node bot.js"
  },
  "dependencies": {
    "node-telegram-bot-api": "^0.66.0",
    "ws": "^8.16.0"
  }
}
EOF
cat > bot.js << 'EOF'
const TelegramBot = require('node-telegram-bot-api');
const WebSocket = require('ws');

const SYMBOLS = [
  "BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","DOTUSDT","MATICUSDT","SHIBUSDT",
  "AVAXUSDT","LINKUSDT","UNIUSDT","ATOMUSDT","LTCUSDT","BCHUSDT","ALGOUSDT","VETUSDT","FILUSDT","XLMUSDT",
  "TRXUSDT","EOSUSDT","THETAUSDT","AAVEUSDT","ETCUSDT","XTZUSDT","COMPUSDT","ZECUSDT","DASHUSDT","YFIUSDT",
  "SNXUSDT","MKRUSDT","SUSHIUSDT","CRVUSDT","BALUSDT","RENUSDT","KSMUSDT","MANAUSDT","SANDUSDT","GALAUSDT",
  "ENJUSDT","AXSUSDT","FLOWUSDT","CHZUSDT","ONEUSDT","HNTUSDT","ICPUSDT","NEARUSDT","GRTUSDT","ROSEUSDT",
  "SKLUSDT","CTKUSDT","CELRUSDT","SXPUSDT","OMGUSDT","ANKRUSDT","CVCUSDT","IOSTUSDT","NKNUSDT","JSTUSDT",
  "BANDUSDT","LRCUSDT","KAVAUSDT","RUNEUSDT","ZRXUSDT","REPUSDT","KNCUSDT","COTIUSDT","MASKUSDT","ALPHAUSDT",
  "FTMUSDT","SRMUSDT","CVXUSDT","DYDXUSDT","ENSUSDT","GMTUSDT","APEUSDT","OPUSDT","ARBUSDT","BLURUSDT",
  "WLDUSDT","PEPEUSDT","BONKUSDT","FLOKIUSDT","TIAUSDT","SEIUSDT","SUIUSDT","ORDIUSDT","MEMEUSDT","PIXELUSDT",
  "ARKMUSDT","WIFUSDT","BOMEUSDT","EIGENUSDT","REZUSDT","BBUSDT","1000PEPEUSDT","1000FLOKIUSDT","NEIROUSDT"
];

const LOOKBACK_Y = 2;
const TIMEFRAMES = ["1h", "4h"];
const ALERT_THRESHOLD = 0.0;

const BOT_TOKEN = process.env.BOT_TOKEN;
const CHAT_ID = process.env.CHAT_ID;

if (!BOT_TOKEN || !CHAT_ID) {
  console.error("ERROR: BOT_TOKEN and CHAT_ID environment variables are required");
  process.exit(1);
}

const bot = new TelegramBot(BOT_TOKEN, { polling: true });
let ws = null;
let candleBuffer = {};
let lastSignals = new Set();
let reconnectTimeout = null;

function initBuffer() {
  SYMBOLS.forEach(sym => {
    TIMEFRAMES.forEach(tf => {
      candleBuffer[sym + "_" + tf] = [];
    });
  });
}

function computeChange(closes) {
  if (!closes || closes.length < LOOKBACK_Y + 1) return null;
  const ref = closes[closes.length - LOOKBACK_Y - 1];
  if (ref <= 0) return null;
  return closes[closes.length - 1] / ref - 1;
}

function checkSignals() {
  const results = [];
  SYMBOLS.forEach(symbol => {
    const ch1h = computeChange(candleBuffer[symbol + "_1h"]);
    const ch4h = computeChange(candleBuffer[symbol + "_4h"]);
    if (ch1h === null || ch4h === null) return;
    if (ch1h > ALERT_THRESHOLD && ch4h > ALERT_THRESHOLD) {
      results.push({ symbol, dir: "bull", ch1h, ch4h });
    } else if (ch1h < -ALERT_THRESHOLD && ch4h < -ALERT_THRESHOLD) {
      results.push({ symbol, dir: "bear", ch1h, ch4h });
    }
  });

  if (results.length > 0) {
    const newSignals = new Set(results.map(r => r.symbol + r.dir));
    const trulyNew = results.filter(r => !lastSignals.has(r.symbol + r.dir));
    if (trulyNew.length > 0) {
      const messages = trulyNew.map(r => {
        const emoji = r.dir === "bull" ? "🟢" : "🔴";
        const dir = r.dir === "bull" ? "BULLISH" : "BEARISH";
        return `${emoji} <b>${r.symbol}</b> - ${dir}\n1H: ${(r.ch1h * 100).toFixed(3)}% | 4H: ${(r.ch4h * 100).toFixed(3)}%`;
      });
      bot.sendMessage(CHAT_ID, "⚡ <b>Futures Signal Alert</b>\n\n" + messages.join("\n\n"), {
        parse_mode: "HTML",
        disable_web_page_preview: true
      }).catch(err => console.error("Send error:", err.message));
      lastSignals = newSignals;
      setTimeout(() => { lastSignals.clear(); }, 300000);
    }
  }
}

function connectWS() {
  if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) return;
  const streams = [];
  SYMBOLS.forEach(s => {
    streams.push(s.toLowerCase() + "@kline_1h");
    streams.push(s.toLowerCase() + "@kline_4h");
  });
  const url = "wss://fstream.binance.com/ws/" + streams.join("/");
  ws = new WebSocket(url);
  ws.onopen = () => { console.log("WebSocket connected"); initBuffer(); };
  ws.onmessage = (event) => {
    try {
      const msg = JSON.parse(event.data);
      if (msg.k) {
        const symbol = msg.s.toUpperCase();
        const tf = msg.k.i;
        const close = parseFloat(msg.k.c);
        const key = symbol + "_" + tf;
        if (!candleBuffer[key]) candleBuffer[key] = [];
        candleBuffer[key].push(close);
        if (candleBuffer[key].length > LOOKBACK_Y + 1) candleBuffer[key].shift();
        checkSignals();
      }
    } catch (e) { console.error("WS parse error:", e); }
  };
  ws.onerror = (err) => console.error("WebSocket error:", err.message);
  ws.onclose = () => {
    console.log("WebSocket closed, reconnecting in 3s...");
    clearTimeout(reconnectTimeout);
    reconnectTimeout = setTimeout(connectWS, 3000);
  };
}

bot.onText(/\/start/, (msg) => {
  bot.sendMessage(msg.chat.id, 
    "⚡ <b>Futures Scanner Started</b>\n\n" +
    "Scanning " + SYMBOLS.length + " Binance USDT futures pairs\n" +
    "Timeframes: 1H + 4H (y=2)\n" +
    "Alerts fire when both TFs move in same direction\n\n" +
    "You'll receive signals here automatically.",
    { parse_mode: "HTML" }
  ).then(() => connectWS());
});

bot.onText(/\/stop/, (msg) => {
  if (ws) { ws.close(); ws = null; }
  bot.sendMessage(msg.chat.id, "⏸ Scanner stopped. Send /start to resume.");
});

bot.onText(/\/status/, (msg) => {
  const status = ws && ws.readyState === WebSocket.OPEN ? "🟢 Live" : "🔴 Disconnected";
  bot.sendMessage(msg.chat.id, 
    "📊 <b>Scanner Status</b>\n" +
    "Status: " + status + "\n" +
    "Symbols: " + SYMBOLS.length,
    { parse_mode: "HTML" }
  );
});

process.on('SIGINT', () => {
  console.log('Shutting down...');
  if (ws) ws.close();
  bot.stopPolling();
  process.exit(0);
});

console.log("Bot initialized. Waiting for /start command...");
EOF
echo "Files created successfully!"
```

---

## Then install and run:

```bash
npm install
BOT_TOKEN=YOUR_TOKEN_HERE CHAT_ID=YOUR_CHAT_ID_HERE node bot.js
```

Replace `YOUR_TOKEN_HERE` and `YOUR_CHAT_ID_HERE` with the values from BotFather.

---

## That's it! 🎉

After running the command:
1. Open Telegram
2. Find your bot
3. Send `/start`
4. You'll get signals automatically
