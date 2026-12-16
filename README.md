<div align="center">

# 🇮🇳 India Market Terminal

### Indian Stock Market Analytics Dashboard

<a href="https://git.io/typing-svg">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=18&pause=1100&color=38BDF8&center=true&vCenter=true&width=700&lines=Explore+NSE+%26+BSE+market+trends;Compare+prices+with+technical+indicators;Screen+stocks+and+track+a+paper+portfolio" alt="Animated introduction: explore Indian markets, compare indicators, screen stocks, and track a paper portfolio" />
</a>

<br />

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Charts-Plotly-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)
[![Market data](https://img.shields.io/badge/Data-Yahoo%20Finance-6001D2?logo=yahoo&logoColor=white)](https://finance.yahoo.com/)

<br />

**A dark, interactive dashboard for exploring Indian equities and market indices.**

[Features](#-dashboard-at-a-glance) · [Quick start](#-get-started) · [Data notes](#-data--responsible-use)

</div>

---

## 📊 Dashboard at a glance

| 🧭 Market overview | 🔎 Stock explorer | ⚡ Market screener |
|:--|:--|:--|
| Follow NIFTY 50, SENSEX, BANK NIFTY and NIFTY IT, alongside a quick watch of popular stocks. | Explore candlesticks and volume with SMA 20, SMA 50, RSI 14 and MACD. Choose a history period and export price history to CSV. | Filter the curated NSE universe by daily change, sort by price, volume or approximate one-month return, and export results. |

| 💼 Paper portfolio | 👀 Watchlist | 🌙 Interface |
|:--|:--|:--|
| Track session-only holdings and unrealised profit/loss without connecting to a broker. | Keep an editable list of stocks and review their latest available quotes. | A dark financial-terminal layout with interactive Plotly charts. |

## 🧩 How the dashboard works

```mermaid
flowchart LR
    A[Yahoo Finance<br/>market data] --> B[yfinance + Pandas<br/>fetch and prepare]
    B --> C[Indicators<br/>SMA · RSI · MACD]
    C --> D[Plotly charts<br/>interactive views]
    D --> E[Streamlit<br/>dashboard]
    E --> F[Explore · Screen<br/>Track · Export]
    classDef source fill:#201b3d,stroke:#a78bfa,color:#f8fafc
    classDef process fill:#10283a,stroke:#38bdf8,color:#f8fafc
    classDef output fill:#123126,stroke:#4ade80,color:#f8fafc
    class A source
    class B,C,D process
    class E,F output
```

## 🚀 Get started

**You’ll need:** Python 3.10 or newer and an internet connection for market data.

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) if the dashboard doesn’t open automatically.

## 🗂️ Project layout

```text
Indian_Stock_Market_Dashboard/
├── app.py                  # Streamlit interface and charts
├── requirements.txt        # Python dependencies
├── .streamlit/config.toml  # App theme
├── src/
│   ├── market_data.py      # Data fetching and indicators
│   └── portfolio.py        # Paper portfolio calculations
├── tests/
│   └── test_indicators.py
└── data/                   # Data notes
```

## 📈 Indicators

| Indicator | Calculation |
|:--|:--|
| **SMA 20 / SMA 50** | Rolling averages of daily closing prices |
| **RSI 14** | Relative strength index over 14 periods |
| **MACD** | EMA(12) − EMA(26), with EMA(9) signal line |

These indicators are informational and should not be used as standalone trading signals.

## 🧪 Run the tests

```bash
pytest -q
```

## 📝 Data & responsible use

- NSE equity tickers use Yahoo Finance’s `.NS` suffix, such as `RELIANCE.NS`.
- Index tickers: `^NSEI`, `^BSESN`, `^NSEBANK` and `^CNXIT`.
- The screener uses a curated symbol list in `src/market_data.py`.
- Quotes and history come from Yahoo Finance via `yfinance`. This is an unofficial source; data may be delayed, incomplete, rate-limited or unavailable.
- The portfolio is held only for the current Streamlit session. It does not store personal financial data, connect to a broker or place orders.
- This project is for education and visualization, not investment advice. Verify prices and corporate actions with official exchange or broker sources before making financial decisions.

## 🛠️ Troubleshooting

| Issue | Try this |
|:--|:--|
| No market data | Check your internet connection and retry later; the data provider may be temporarily unavailable. |
| Unknown ticker | Check the symbol and its exchange suffix in Yahoo Finance. |
| Package installation issue | Create a fresh virtual environment and reinstall `requirements.txt`. |
| Port already in use | Run `streamlit run app.py --server.port 8502`. |

<div align="center">

### Built for curious market watchers 📉📈

*Explore the data. Understand the limits. Make your own decisions.*

</div>
