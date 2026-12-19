# XT Crypto Market Scanner

A free, **signal-only** scanner for public XT market data. It scans liquid USDT spot pairs on the 5-minute timeframe using EMA 9/21/50, RSI, MACD histogram, ATR and relative volume.

> No orders are placed. No private account access or API keys are needed. Signals are research prompts, not guarantees or financial advice. Crypto derivatives and leverage can cause rapid loss of the entire margin.

## Latest scan
After each successful scan, the workflow updates [آخرین خروجی اسکنر XT](latest_signals.md) with the latest symbol table. The report is refreshed automatically every four hours or when manually started.

## Requirements
- Python 3.10+
- Internet access to public market-data endpoints

## Run
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python scanner.py
```

The scanner uses XT public market data through CCXT. Unsupported symbols/timeframes are skipped and logged.

## Settings
Edit constants at the top of `scanner.py`: `TIMEFRAME`, `TOP_MARKETS`, `MIN_QUOTE_VOLUME`, `CANDLE_LIMIT`, and `MIN_SCORE`.

Results are printed and saved to `signals.json`. Backtest and paper-trade independently before relying on any signal. Never commit API keys or secrets.
