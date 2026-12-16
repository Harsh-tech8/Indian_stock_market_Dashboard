from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import yfinance as yf
import streamlit as st

INDEX_SYMBOLS = {
    "NIFTY 50": "^NSEI",
    "SENSEX": "^BSESN",
    "BANK NIFTY": "^NSEBANK",
    "NIFTY IT": "^CNXIT",
}

STOCK_UNIVERSE = {
    "ADANIENT":"ADANIENT.NS", "ASIANPAINT":"ASIANPAINT.NS", "AXISBANK":"AXISBANK.NS",
    "BAJFINANCE":"BAJFINANCE.NS", "BHARTIARTL":"BHARTIARTL.NS", "COALINDIA":"COALINDIA.NS",
    "DRREDDY":"DRREDDY.NS", "HCLTECH":"HCLTECH.NS", "HDFCBANK":"HDFCBANK.NS",
    "HINDUNILVR":"HINDUNILVR.NS", "ICICIBANK":"ICICIBANK.NS", "INFY":"INFY.NS",
    "ITC":"ITC.NS", "JSWSTEEL":"JSWSTEEL.NS", "KOTAKBANK":"KOTAKBANK.NS",
    "LT":"LT.NS", "MARUTI":"MARUTI.NS", "NTPC":"NTPC.NS", "ONGC":"ONGC.NS",
    "POWERGRID":"POWERGRID.NS", "RELIANCE":"RELIANCE.NS", "SBIN":"SBIN.NS",
    "SUNPHARMA":"SUNPHARMA.NS", "TATAMOTORS":"TATAMOTORS.NS", "TATASTEEL":"TATASTEEL.NS",
    "TCS":"TCS.NS", "TECHM":"TECHM.NS", "TITAN":"TITAN.NS", "ULTRACEMCO":"ULTRACEMCO.NS",
    "WIPRO":"WIPRO.NS",
}

@st.cache_data(ttl=90, show_spinner=False)
def fetch_history(symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    try:
        data = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=True)
        if data is None or data.empty:
            return pd.DataFrame()
        data = data.rename_axis("Date")
        return data.dropna(subset=["Close"])
    except Exception:
        return pd.DataFrame()

@st.cache_data(ttl=60, show_spinner=False)
def fetch_quote(symbol: str):
    try:
        hist = yf.Ticker(symbol).history(period="5d", interval="1d", auto_adjust=True)
        if hist is None or hist.empty:
            return None
        last = hist.iloc[-1]
        previous = hist.iloc[-2]["Close"] if len(hist) > 1 else last["Close"]
        price = float(last["Close"])
        prev = float(previous)
        return {
            "price": price,
            "previous_close": prev,
            "change_pct": ((price - prev) / prev * 100) if prev else 0.0,
            "day_high": float(last["High"]),
            "day_low": float(last["Low"]),
            "volume": int(last["Volume"]) if pd.notna(last["Volume"]) else 0,
        }
    except Exception:
        return None

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    close = out["Close"]
    out["SMA20"] = close.rolling(20).mean()
    out["SMA50"] = close.rolling(50).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    out["RSI"] = 100 - (100 / (1 + rs))
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    out["MACD"] = ema12 - ema26
    out["Signal"] = out["MACD"].ewm(span=9, adjust=False).mean()
    return out

@st.cache_data(ttl=180, show_spinner=False)
def build_screener_data(universe: dict) -> pd.DataFrame:
    rows = []
    for name, symbol in universe.items():
        hist = fetch_history(symbol, period="3mo", interval="1d")
        if hist.empty:
            continue
        close = hist["Close"].dropna()
        if close.empty:
            continue
        price = float(close.iloc[-1])
        previous = float(close.iloc[-2]) if len(close) > 1 else price
        month_ago = float(close.iloc[-22]) if len(close) >= 22 else float(close.iloc[0])
        volume = int(hist["Volume"].iloc[-1]) if "Volume" in hist and pd.notna(hist["Volume"].iloc[-1]) else 0
        rows.append({
            "Symbol": name, "Price": price,
            "Change %": ((price-previous)/previous*100) if previous else 0,
            "1M Return %": ((price-month_ago)/month_ago*100) if month_ago else 0,
            "Volume": volume,
        })
    return pd.DataFrame(rows)

def market_status() -> str:
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    if now.weekday() >= 5:
        return "Closed (weekend)"
    if now.hour < 9 or (now.hour == 9 and now.minute < 15) or now.hour >= 15 or (now.hour == 15 and now.minute > 30):
        return "Outside regular NSE session (09:15–15:30 IST)"
    return "Regular NSE session (09:15–15:30 IST)"
