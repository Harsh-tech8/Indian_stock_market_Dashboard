# 🇮🇳 Indian Stock Market Analytics Dashboard

A Streamlit-based dashboard for exploring Indian equities and market indices using Python, Yahoo Finance (`yfinance`), Pandas and Plotly.

## Features

- Market overview: NIFTY 50, SENSEX, BANK NIFTY and NIFTY IT.
- NSE stock explorer with candlestick and volume charts.
- Technical indicators: SMA 20, SMA 50, RSI 14, MACD and signal line.
- Basic NSE screener with daily change, approximate 1-month return and volume.
- Session-only paper portfolio with unrealised P/L.
- Editable watchlist and CSV exports.
- Dark financial-terminal interface.

## Project structure

```text
Indian_Stock_Market_Dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── src/
│   ├── __init__.py
│   ├── market_data.py
│   └── portfolio.py
├── tests/
│   └── test_indicators.py
└── data/
    └── README.md
```

## Requirements

- Python 3.10 or newer
- Internet connection for Yahoo Finance data
- Windows, macOS or Linux

## Run on Windows

Open Command Prompt or PowerShell inside this project folder:

```bash
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Your browser should open the dashboard. If it does not, visit `http://localhost:8501`.

## Run on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Data and symbols

- NSE equity symbols use Yahoo Finance's `.NS` suffix (for example `RELIANCE.NS`).
- The index symbols are `^NSEI`, `^BSESN`, `^NSEBANK` and `^CNXIT`.
- The screener is based on the curated symbol universe in `src/market_data.py`.
- Data is fetched when needed and cached briefly by Streamlit to reduce repeated requests.

Yahoo Finance is an unofficial data source for Indian exchanges. Its data can be delayed, incomplete, rate-limited or unavailable. The dashboard does not claim to provide an exchange-certified real-time feed.

## Technical indicators

- **SMA 20 / SMA 50:** rolling averages of adjusted daily closing prices.
- **RSI 14:** rolling average gains and losses over 14 periods.
- **MACD:** EMA(12) minus EMA(26); signal is EMA(9) of MACD.

Indicators are informational and should not be used as standalone trading signals.

## Portfolio tracker

The portfolio is a session-only paper tracker. Holdings are lost when the Streamlit session resets. It does not connect to a broker, store personal financial data, or place orders.

## Tests

```bash
pytest -q
```

## Troubleshooting

1. **No data shown:** confirm internet access and retry. Yahoo Finance may temporarily block or fail requests.
2. **Unknown ticker:** check the symbol in Yahoo Finance and verify its exchange suffix.
3. **Package issue:** use a fresh virtual environment and install `requirements.txt`.
4. **Port already in use:** run `streamlit run app.py --server.port 8502`.

## Responsible use

This is an educational data-visualization project, not investment advice. Verify all prices and corporate actions with official exchange/broker sources before making financial decisions. No trade execution is implemented.

## Suggested future upgrades

- NSE official data provider integration (subject to provider terms and access).
- Persistent portfolio storage with authentication.
- More advanced screening and sector-wise analytics.
- Backtesting with transaction costs and survivorship-bias controls.
- Deployment to Streamlit Community Cloud or another hosting platform.
