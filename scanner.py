#!/usr/bin/env python3
# Crypto Futures Scanner – Binance USDT-Margined Futures
# Logic: Price Change Ratio over y=2 bars on 1h and 4h timeframes.
# Alert fires only when BOTH 1h and 4h move in the SAME direction (both up or both down).
# No delay – uses latest closed bar.

import requests
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

BINANCE_FUTURES_BASE = "https://fapi.binance.com"
KLINES_ENDPOINT = f"{BINANCE_FUTURES_BASE}/fapi/v1/klines"
EXCHANGE_INFO_ENDPOINT = f"{BINANCE_FUTURES_BASE}/fapi/v1/exchangeInfo"

LOOKBACK_Y = 2
TIMEFRAMES = ["1h", "4h"]
ALERT_THRESHOLD = 0.0  # any non-zero move qualifies


def get_usdt_futures_symbols():
    """Return list of active USDT-margined futures trading symbols."""
    try:
        resp = requests.get(EXCHANGE_INFO_ENDPOINT, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        symbols = []
        for s in data.get("symbols", []):
            if (
                s.get("quoteAsset") == "USDT"
                and s.get("status") == "TRADING"
                and s.get("contractType") == "PERPETUAL"
            ):
                symbols.append(s["symbol"])
        return symbols
    except Exception as e:
        print(f"Error fetching exchange info: {e}", file=sys.stderr)
        return []


def fetch_klines(symbol, interval, limit=50):
    """Fetch klines for a symbol. Returns list of [open, high, low, close, ...]"""
    try:
        params = {
            "symbol": symbol,
            "interval": interval,
            "limit": limit,
        }
        resp = requests.get(KLINES_ENDPOINT, params=params, timeout=10)
        resp.raise_for_status()
        raw = resp.json()
        # Binance klines: [open_time, open, high, low, close, volume, ...]
        closes = [float(k[4]) for k in raw]
        return closes
    except Exception as e:
        return None


def compute_price_change_ratio(closes, y=LOOKBACK_Y):
    """
    Replicates Pine Script v6 indicator logic.
    modeInput == "Exact % change"
    ratio = close / close[y]
    change = ratio - 1
    """
    if len(closes) < y + 1:
        return None
    ref_close = closes[-y - 1]  # close y bars ago
    if ref_close <= 0:
        return None
    ratio = closes[-1] / ref_close
    change = ratio - 1.0
    return change


def scan_symbol(symbol):
    """Scan one symbol across 1h and 4h. Returns signal string or None."""
    results = {}
    for tf in TIMEFRAMES:
        closes = fetch_klines(symbol, tf, limit=LOOKBACK_Y + 5)
        if closes is None or len(closes) < LOOKBACK_Y + 1:
            continue
        change = compute_price_change_ratio(closes, LOOKBACK_Y)
        if change is None:
            continue
        results[tf] = change

    if len(results) != len(TIMEFRAMES):
        return None

    tf1_change = results["1h"]
    tf2_change = results["4h"]

    same_direction_up = tf1_change > ALERT_THRESHOLD and tf2_change > ALERT_THRESHOLD
    same_direction_down = tf1_change < -ALERT_THRESHOLD and tf2_change < -ALERT_THRESHOLD

    if same_direction_up:
        return (symbol, "BULLISH", tf1_change, tf2_change)
    if same_direction_down:
        return (symbol, "BEARISH", tf1_change, tf2_change)
    return None


def main():
    print(f"Fetching Binance USDT-Margined Futures symbols...")
    symbols = get_usdt_futures_symbols()
    if not symbols:
        print("No symbols found. Exiting.", file=sys.stderr)
        sys.exit(1)

    print(f"Scanning {len(symbols)} symbols across {TIMEFRAMES} timeframes (y={LOOKBACK_Y})...")
    print()

    signals = []
    workers = min(20, len(symbols))

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(scan_symbol, s): s for s in symbols}
        for future in as_completed(futures):
            result = future.result()
            if result:
                signals.append(result)

    if not signals:
        print("No signals detected at this time.")
        return

    print("=" * 90)
    print(f"{'SYMBOL':<12} {'SIGNAL':<10} {'1H CHANGE':>12} {'4H CHANGE':>12}")
    print("-" * 90)
    for symbol, direction, c1h, c4h in sorted(signals, key=lambda x: x[0]):
        print(f"{symbol:<12} {direction:<10} {c1h:>+10.4f} {c4h:>+10.4f}")
    print("=" * 90)
    print(f"Total signals: {len(signals)}")


if __name__ == "__main__":
    main()
