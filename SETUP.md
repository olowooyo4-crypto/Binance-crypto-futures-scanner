# Futures Scanner – Android Setup (No PC Needed)

## What you need
- An Android phone with internet
- About 5 minutes

---

## Step 1: Install Termux
1. Go to **https://f-droid.org** in your phone's browser
2. Download and install **F-Droid**
3. Open F-Droid, search for **"Termux"**, install it
4. Open Termux (it looks like a black terminal screen)

---

## Step 2: Install Node.js
In Termux, type each line and press Enter:

```
pkg update && pkg upgrade -y
pkg install nodejs-lts -y
node --version
```

You should see something like `v20.x.x` or `v18.x.x` — that means Node.js is installed.

---

## Step 3: Download the scanner files

Create a folder and download the 3 files:
```
mkdir ~/scanner && cd ~/scanner
termux-setup-storage
```

This gives Termux access to your phone's storage. Now download these 3 files using any browser on your phone:
- Open Chrome and go to a file sharing service (like Google Drive, Dropbox, or WeTransfer)
- Upload the 3 files from this project:
  - `package.json`
  - `server.js`
  - `index.html`
- Download them to your phone's **Downloads** folder
- In Termux, copy them:
```
cp /sdcard/Download/package.json .
cp /sdcard/Download/server.js .
cp /sdcard/Download/index.html .
```

---

## Step 4: Install dependencies and start the scanner
```
npm install
node server.js
```

You should see: `Scanner running on port 3000`

---

## Step 5: Open the scanner in your browser
- Open Chrome on your phone
- Go to: **http://localhost:3000**
- Tap **Scan Now**

---

## Keep it running
- The scanner runs in Termux as long as the app is open
- Tap **Auto: ON** to scan every 60 seconds automatically
- To stop it: go back to Termux and press `Ctrl + C`

---

## Tip: Make Termux run in background
1. In Termux, swipe down from the top to see notifications
2. Long-press the Termux notification
3. Tap **"Settings"** → **"Battery"** → **"Unrestricted"**
4. Now the scanner keeps running even when you close Termux
