# XT Futures Signal Scanner

A free, **signal-only** scanner for XT USDT-M linear perpetual futures using public market data through CCXT.

## Latest reports

- [آخرین سیگنال‌ها و سطوح ورود/خروج](latest_signals.md)
- [داشبورد نمودار کندلی، EMAها و سطوح ورود/حدضرر/اهداف](latest_report.html)

The GitHub Actions workflow runs every four hours or can be started manually. It scans up to 25 liquid USDT-margined perpetual contracts on the 5-minute timeframe. Signals use EMA 9/21/50, RSI, MACD histogram, ATR and relative volume. Only setups scoring at least 4/5 are reported.

## Entry and exit reference levels

The dashboard calculates reference levels from the last fully closed candle using ATR:
- Entry: close of the last fully closed candle.
- Stop loss: 1.5 × ATR away from entry.
- TP1: 1.5 × ATR in the favorable direction (nominal 1:1 risk/reward).
- TP2: 3 × ATR in the favorable direction (nominal 1:2 risk/reward).

These are mechanical research levels, not guarantees, exchange orders, or personalized trading advice. The market can move before an entry is reached. Funding, fees, slippage, liquidation price and position sizing are not included.

## Important risk note

This repository never places orders and does not request private API keys. XT does not provide a CCXT sandbox/testnet endpoint, so validate signals with paper trading and historical testing first. Leveraged derivatives can cause rapid loss of the entire margin.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python scanner.py
python report.py
```

The scanner writes `signals.json`; the report generator writes `latest_report.html`.
