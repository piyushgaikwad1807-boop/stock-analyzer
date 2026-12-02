# Intraday Stock Analyzer

A Streamlit-based intraday trading analysis dashboard for stocks. It provides:

- configurable intraday charting
- VWAP, EMAs, RSI, MACD, and ATR indicators
- rule-based trade setup and risk/reward calculations
- session high/low and opening-range tracking
- paper-trading mode and CSV export
- rate-limited public Yahoo Finance data via `yfinance`

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the URL shown by Streamlit (normally `http://localhost:8501`).

## Supported usage

Enter a ticker such as `AAPL`, `MSFT`, or `RELIANCE.NS`. Intraday history availability depends on the source and market. For US equities, minute data is usually limited to the recent 7–30 days depending on interval and Yahoo Finance restrictions.

## Risk notice

This project is an educational analysis tool, not financial advice. Intraday trading has substantial risk and no setup or signal is guaranteed. Always validate data, use paper trading, and apply appropriate position and loss limits.

## License

MIT
