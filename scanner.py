"""XT public market scanner. Signal-only; never places orders."""
from __future__ import annotations
import json
import logging
import time
from datetime import datetime, timezone
from typing import Any

import ccxt
import numpy as np
import pandas as pd

EXCHANGE_ID = "xt"
TIMEFRAME = "5m"
TOP_MARKETS = 25
MIN_QUOTE_VOLUME = 100_000.0
CANDLE_LIMIT = 180
MIN_SCORE = 4
PAUSE_SECONDS = 0.25

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("xt-scanner")


def make_exchange():
    return getattr(ccxt, EXCHANGE_ID)({
        "enableRateLimit": True, "timeout": 20000,
        "options": {"defaultType": "spot"},
    })


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def rsi(s: pd.Series, n: int = 14) -> pd.Series:
    delta = s.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/n, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def indicators(candles: list[list[float]]) -> pd.DataFrame:
    df = pd.DataFrame(candles, columns=["timestamp","open","high","low","close","volume"])
    for c in ["open","high","low","close","volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["ema9"], df["ema21"], df["ema50"] = ema(df.close,9), ema(df.close,21), ema(df.close,50)
    df["rsi"] = rsi(df.close)
    macd = ema(df.close,12) - ema(df.close,26)
    df["macd_hist"] = macd - ema(macd,9)
    prev = df.close.shift(1)
    tr = pd.concat([df.high-df.low, (df.high-prev).abs(), (df.low-prev).abs()], axis=1).max(axis=1)
    df["atr"] = tr.rolling(14).mean()
    df["volume_avg"] = df.volume.rolling(20).mean()
    return df.dropna().reset_index(drop=True)


def score_setup(symbol: str, df: pd.DataFrame) -> dict[str, Any] | None:
    if len(df) < 60:
        return None
    x, p = df.iloc[-1], df.iloc[-2]
    price = float(x.close)
    if price <= 0:
        return None
    bullish = {
        "EMA 9 > EMA 21 > EMA 50": x.ema9 > x.ema21 > x.ema50,
        "RSI 50–70": 50 <= x.rsi <= 70,
        "MACD histogram rising": x.macd_hist > p.macd_hist,
        "Price above EMA 21": price > x.ema21,
        "Volume above 20-candle average": x.volume > x.volume_avg,
    }
    bearish = {
        "EMA 9 < EMA 21 < EMA 50": x.ema9 < x.ema21 < x.ema50,
        "RSI 30–50": 30 <= x.rsi <= 50,
        "MACD histogram falling": x.macd_hist < p.macd_hist,
        "Price below EMA 21": price < x.ema21,
        "Volume above 20-candle average": x.volume > x.volume_avg,
    }
    up, down = sum(map(bool, bullish.values())), sum(map(bool, bearish.values()))
    if max(up, down) < MIN_SCORE or up == down:
        return None
    bias, points, checks = ("LONG BIAS", up, bullish) if up > down else ("SHORT BIAS", down, bearish)
    return {
        "symbol": symbol, "timeframe": TIMEFRAME, "bias": bias,
        "score": points, "max_score": 5, "price": price,
        "rsi": round(float(x.rsi), 2),
        "atr_percent": round(float(x.atr / price * 100), 3),
        "volume_ratio": round(float(x.volume / x.volume_avg), 2) if x.volume_avg else None,
        "checks": [k for k,v in checks.items() if v],
        "candle_utc": datetime.fromtimestamp(float(x.timestamp)/1000, tz=timezone.utc).isoformat(),
    }


def liquid_usdt_symbols(exchange) -> list[str]:
    markets = exchange.load_markets()
    tickers = exchange.fetch_tickers()
    ranked = []
    for symbol, market in markets.items():
        if not market.get("active", True) or market.get("spot") is False or market.get("quote") != "USDT":
            continue
        ticker = tickers.get(symbol) or {}
        qv = ticker.get("quoteVolume")
        if qv is None and ticker.get("baseVolume") is not None and ticker.get("last") is not None:
            qv = float(ticker["baseVolume"]) * float(ticker["last"])
        if qv is not None and float(qv) >= MIN_QUOTE_VOLUME:
            ranked.append((symbol, float(qv)))
    ranked.sort(key=lambda z: z[1], reverse=True)
    return [s for s,_ in ranked[:TOP_MARKETS]]


def scan() -> list[dict[str, Any]]:
    exchange = make_exchange()
    symbols = liquid_usdt_symbols(exchange)
    log.info("Scanning %d XT spot USDT markets on %s", len(symbols), TIMEFRAME)
    found = []
    for i, symbol in enumerate(symbols, 1):
        try:
            candles = exchange.fetch_ohlcv(symbol, timeframe=TIMEFRAME, limit=CANDLE_LIMIT)
            if candles:
                result = score_setup(symbol, indicators(candles))
                if result:
                    found.append(result)
            log.info("%d/%d checked: %s", i, len(symbols), symbol)
        except (ccxt.BaseError, ValueError, KeyError) as exc:
            log.warning("Skipped %s: %s", symbol, exc)
        time.sleep(PAUSE_SECONDS)
    return sorted(found, key=lambda x: x["score"], reverse=True)


def main():
    try:
        signals = scan()
    except Exception as exc:
        log.exception("Scan failed: %s", exc)
        raise SystemExit(1)
    print(f"\nXT SCAN | {TIMEFRAME} | {datetime.now(timezone.utc).isoformat()}")
    if not signals:
        print("No setups passed the filters. This is normal.")
    for s in signals:
        print(f"{s['symbol']:<18} {s['bias']:<10} score={s['score']}/5 "
              f"RSI={s['rsi']} ATR={s['atr_percent']}%")
        for check in s["checks"]:
            print("  +", check)
    with open("signals.json", "w", encoding="utf-8") as f:
        json.dump(signals, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(signals)} candidate(s) to signals.json. No orders placed.")


if __name__ == "__main__":
    main()
