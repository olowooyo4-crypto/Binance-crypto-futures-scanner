# Futures Signal Bot – Telegram Setup

## What you need
- 5 minutes
- Your Android phone
- Internet connection

---

## STEP 1: Create Your Telegram Bot (2 minutes)

1. Open Telegram on your phone
2. Search for **@BotFather** (it has a blue checkmark)
3. Tap **Start** or send `/start`
4. Send the message: `/newbot`
5. BotFather asks: *"Alright, a new bot. How are we going to call it?"*
   - Type a name, e.g., `My Futures Scanner`
   - Send it
6. BotFather asks: *"Good. Now let's choose a username for your bot."*
   - Type a username, e.g., `my_futures_scanner_bot` (must end with `bot`)
   - Send it
7. BotFather replies with something like:

   ```
   Done! Congratulations on your new bot. You will find it at t.me/my_futures_scanner_bot.
   Use this token to access the HTTP API:
   123456789:ABCdefGhIJKlmNoPQRstUvWxYz123456
   ```

8. **COPY THE TOKEN** (the long string with numbers and letters, like `123456789:ABC...`)
   - Long-press it → Copy

---

## STEP 2: Get Your Telegram Chat ID (1 minute)

1. In Telegram, search for **@userinfobot**
2. Tap **Start**
3. It will reply with your **Chat ID** (usually just a number, like `123456789`)
4. **COPY YOUR CHAT ID**

---

## STEP 3: Install Termux (1 minute)

1. Open Chrome on your phone
2. Go to: **https://f-droid.org**
3. Download and install **F-Droid** (free app store)
4. Open F-Droid app
5. Search for **"Termux"**
6. Tap **Install**
7. Open Termux (it looks like a black terminal screen)

---

## STEP 4: Set Up the Bot in Termux

**Step 4a: Update Termux**
Type this line, then tap the **keyboard Enter/return** key:
```
pkg update && pkg upgrade -y
```
Wait for it to finish (1-2 minutes).

**Step 4b: Install Node.js**
Type this line, press Enter:
```
pkg install nodejs-lts -y
```
Wait for it to finish (2-3 minutes).

**Step 4c: Create a folder for the bot**
Type this, press Enter:
```
mkdir ~/futures-bot && cd ~/futures-bot
```

**Step 4d: Download the files**

You need to get 3 files onto your phone:
- `package.json`
- `bot.js`
- `render.yaml` (optional, for deployment)

**Easiest way:** Use the Files app on your phone to create these 3 text files in the **Downloads** folder with the exact contents below. Then in Termux:

```
cp /sdcard/Download/package.json .
cp /sdcard/Download/bot.js .
```

**Step 4e: Install the bot dependencies**
Type this, press Enter:
```
npm install
```
Wait 30 seconds.

---

## STEP 5: Start the Bot

Type this (replace the placeholders with your actual values):
```
BOT_TOKEN=your_token_here CHAT_ID=your_chat_id_here node bot.js
```

Example:
```
BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRstUvWxYz123456 CHAT_ID=123456789 node bot.js
```

You should see: `Bot initialized. Waiting for /start command...`

---

## STEP 6: Activate the Bot

1. Open Telegram
2. Find your bot (search for the username you chose, e.g., `my_futures_scanner_bot`)
3. Tap **Start** or send `/start`
4. The bot will reply: *"⚡ Futures Scanner Started"*

**That's it!** The bot is now running and will send you signals automatically.

---

## How to Keep It Running

### Option A: Keep Termux open
- Just leave Termux open in the background
- The bot will keep running

### Option B: Run in background (recommended)
1. In Termux, press the **volume down + power** buttons together to see running apps
2. Find Termux and tap it
3. Or use: `termux-wake-lock` to prevent sleep

### Option C: Auto-start on boot (advanced)
Install Termux:Boot app from F-Droid and add the command to startup.

---

## Bot Commands

- `/start` - Start the scanner
- `/stop` - Stop the scanner  
- `/status` - Check if scanner is running

---

## What to Expect

- **First 2 hours:** No signals (1H and 4H candles need to close)
- **After that:** Instant alerts when both timeframes move in the same direction
- **Alerts look like:**
  ```
  ⚡ Futures Signal Alert
  
  🟢 BTCUSDT - BULLISH
  1H: +2.345% | 4H: +1.234%
  
  🔴 ETHUSDT - BEARISH
  1H: -1.567% | 4H: -2.890%
  ```

---

## Troubleshooting

**"Nothing happens"**
- Make sure Termux is still running
- Check that you copied the bot token correctly
- Make sure you sent `/start` to the bot

**"Bot says it's not running"**
- Go back to Termux and check if it shows `Bot initialized...`
- If it crashed, restart it with the command from Step 5

**"No signals"**
- Normal! It takes 1-2 hours for 1H candles and 4-8 hours for 4H candles to close
- After that, signals will appear when markets move

---

## Need Help?

If you get stuck:
1. Screenshot the Termux screen
2. Screenshot the error message
3. Ask for help with those screenshots
