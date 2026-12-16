import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.market_data import (
    INDEX_SYMBOLS, STOCK_UNIVERSE, fetch_history, fetch_quote,
    build_screener_data, add_indicators, market_status
)
from src.portfolio import calculate_portfolio, empty_portfolio

st.set_page_config(
    page_title="India Market Terminal",
    page_icon="📈",
    layout="wide",

    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stApp { background: #0b1220; color: #e5e7eb; }
    [data-testid="stSidebar"] { background: #111b2e; }
    [data-testid="stMetric"] {
        background: linear-gradient(135deg,#15233a,#101a2b);
        border: 1px solid #263852; padding: 14px; border-radius: 12px;
    }
    .hero {
        padding: 22px 24px; border-radius: 16px;
        background: linear-gradient(110deg,#142a48,#173b50 55%,#18304b);
        border: 1px solid #2a4963; margin-bottom: 16px;
    }
    .muted { color: #9ca3af; font-size: 0.9rem; }
    div[data-testid="stTabs"] button { font-weight: 600; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div style="font-size:12px;letter-spacing:2px;color:#7dd3fc;font-weight:700">INDIA MARKET TERMINAL</div>
  <h1 style="margin:5px 0 2px 0">Indian Stock Market Analytics</h1>
  <div class="muted">Explore NSE & BSE equities · Analyse trends · Track a paper portfolio</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Control Center")
    page = st.radio(
        "Navigate",
        ["Market Overview", "Stock Explorer", "Market Screener", "Portfolio Tracker", "Watchlist", "About"],
        label_visibility="collapsed"
    )
    st.divider()
    st.caption("DATA SOURCE")
    st.write("Yahoo Finance (yfinance)")
    st.caption("Symbols use the `.NS` suffix for NSE.")
    st.caption("Data may be delayed, incomplete or unavailable.")

def money(value):
    if pd.isna(value):
        return "—"
    return f"₹{value:,.2f}"

def pct(value):
    if pd.isna(value):
        return "—"
    return f"{value:+.2f}%"

def show_price_chart(df, symbol, show_volume=True):
    if df.empty:
        st.warning("No price history was returned for this symbol. Try another symbol or date range.")
        return
    rows = 2 if show_volume else 1
    heights = [0.76, 0.24] if show_volume else [1]
    fig = make_subplots(rows=rows, cols=1, shared_xaxes=True,
                        vertical_spacing=0.04, row_heights=heights)
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
        name="Price", increasing_line_color="#22c55e", decreasing_line_color="#ef4444"
    ), row=1, col=1)
    for col, color in [("SMA20", "#38bdf8"), ("SMA50", "#f59e0b")]:
        if col in df and df[col].notna().any():
            fig.add_trace(go.Scatter(x=df.index, y=df[col], name=col, line=dict(width=1.4, color=color)), row=1, col=1)
    if show_volume and "Volume" in df:
        colors = ["#22c55e" if c >= o else "#ef4444" for c, o in zip(df["Close"], df["Open"])]
        fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Volume", marker_color=colors, opacity=.65), row=2, col=1)
    fig.update_layout(
        template="plotly_dark", height=560, margin=dict(l=10,r=10,t=25,b=10),
        paper_bgcolor="#0b1220", plot_bgcolor="#0b1220",
        xaxis_rangeslider_visible=False, legend=dict(orientation="h", y=1.02),
    )
    fig.update_yaxes(title_text="Price (INR)", row=1, col=1)
    if show_volume:
        fig.update_yaxes(title_text="Volume", row=2, col=1)
    st.plotly_chart(fig, use_container_width=True)

if page == "Market Overview":
    st.subheader("Market pulse")
    st.caption(f"Market status: {market_status()} · Index values are supplied by Yahoo Finance and may be delayed.")
    cols = st.columns(4)
    for col, (name, symbol) in zip(cols, INDEX_SYMBOLS.items()):
        with col:
            quote = fetch_quote(symbol)
            if quote:
                col.metric(name, f"{quote['price']:,.2f}", f"{quote['change_pct']:+.2f}%")
            else:
                col.metric(name, "Unavailable", "Data not returned")
    st.divider()
    left, right = st.columns([1.45, 1])
    with left:
        st.markdown("#### NIFTY 50 — recent trend")
        history = fetch_history("^NSEI", period="6mo", interval="1d")
        if not history.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=history.index, y=history["Close"], mode="lines",
                                     name="NIFTY 50", line=dict(color="#38bdf8", width=2)))
            fig.update_layout(template="plotly_dark", height=370, margin=dict(l=5,r=5,t=10,b=5),
                              paper_bgcolor="#0b1220", plot_bgcolor="#0b1220")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("NIFTY history is currently unavailable.")
    with right:
        st.markdown("#### Quick market watch")
        quick = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS", "ITC.NS"]
        rows = []
        for symbol in quick:
            q = fetch_quote(symbol)
            if q:
                rows.append({"Stock": symbol.replace(".NS",""), "Price": money(q["price"]), "Change": pct(q["change_pct"])})
        if rows:
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        else:
            st.info("Quotes are unavailable. Check your internet connection and retry.")
    st.markdown("#### What to monitor")
    st.info("Use the Stock Explorer for individual price history and indicators. The screener is a research aid, not a buy/sell recommendation.")

elif page == "Stock Explorer":
    st.subheader("Stock explorer")
    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        choices = sorted(STOCK_UNIVERSE.keys())
        chosen = st.selectbox("Choose an NSE stock", choices, index=choices.index("RELIANCE") if "RELIANCE" in choices else 0)
        symbol = STOCK_UNIVERSE[chosen]
    with c2:
        period = st.selectbox("History period", ["1mo","3mo","6mo","1y","2y","5y"], index=2)
    with c3:
        interval = st.selectbox("Interval", ["1d","1wk","1mo"])
    q = fetch_quote(symbol)
    if q:
        a,b,c,d = st.columns(4)
        a.metric("Last price", money(q["price"]), pct(q["change_pct"]))
        b.metric("Previous close", money(q["previous_close"]))
        c.metric("Day high", money(q["day_high"]))
        d.metric("Day low", money(q["day_low"]))
    else:
        st.warning("Current quote unavailable. Historical data may still load.")
    hist = add_indicators(fetch_history(symbol, period=period, interval=interval))
    show_price_chart(hist, symbol)
    if not hist.empty:
        latest = hist.iloc[-1]
        x1,x2,x3,x4 = st.columns(4)
        x1.metric("RSI (14)", f"{latest['RSI']:.1f}" if pd.notna(latest["RSI"]) else "—")
        x2.metric("MACD", f"{latest['MACD']:.2f}" if pd.notna(latest["MACD"]) else "—")
        x3.metric("Signal", f"{latest['Signal']:.2f}" if pd.notna(latest["Signal"]) else "—")
        x4.metric("20-day average", money(latest["SMA20"]))
        st.download_button("⬇️ Download price history CSV", hist.to_csv().encode("utf-8"),
                           file_name=f"{chosen.lower()}_history.csv", mime="text/csv")

elif page == "Market Screener":
    st.subheader("NSE stock screener")
    st.caption("A simple snapshot screener. Metrics are based on available Yahoo Finance history, not official exchange data.")
    with st.spinner("Fetching stock data…"):
        screen = build_screener_data(STOCK_UNIVERSE)
    if screen.empty:
        st.warning("No screener data could be loaded. Check connectivity and try again.")
    else:
        min_change, max_change = st.slider("Daily change range (%)", -15.0, 15.0, (-15.0, 15.0), 0.5)
        filtered = screen[(screen["Change %"] >= min_change) & (screen["Change %"] <= max_change)]
        sort_col = st.selectbox("Sort by", ["Change %", "Price", "Volume", "1M Return %"])
        filtered = filtered.sort_values(sort_col, ascending=False)
        st.dataframe(filtered.style.format({
            "Price": "₹{:,.2f}", "Change %": "{:+.2f}%", "1M Return %": "{:+.2f}%", "Volume": "{:,.0f}"
        }), use_container_width=True, hide_index=True)
        st.download_button("⬇️ Export screener CSV", filtered.to_csv(index=False).encode("utf-8"),
                           "nse_screener.csv", "text/csv")
        fig = go.Figure(go.Bar(x=filtered.head(12)["Symbol"], y=filtered.head(12)["Change %"],
                               marker_color=["#22c55e" if x >= 0 else "#ef4444" for x in filtered.head(12)["Change %"]]))
        fig.update_layout(template="plotly_dark", title="Top 12 by daily change", height=350,
                          paper_bgcolor="#0b1220", plot_bgcolor="#0b1220")
        st.plotly_chart(fig, use_container_width=True)

elif page == "Portfolio Tracker":
    st.subheader("Paper portfolio")
    st.caption("This is a local, session-only tracker. It does not connect to a broker or place orders.")
    if "portfolio" not in st.session_state:
        st.session_state.portfolio = empty_portfolio()
    with st.form("add_holding", clear_on_submit=True):
        s1,s2,s3 = st.columns(3)
        with s1:
            stock_name = st.selectbox("Stock", sorted(STOCK_UNIVERSE.keys()))
        with s2:
            quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
        with s3:
            buy_price = st.number_input("Buy price (₹)", min_value=0.01, value=100.0, step=1.0)
        submitted = st.form_submit_button("Add holding")
        if submitted:
            st.session_state.portfolio.append({"symbol": STOCK_UNIVERSE[stock_name], "quantity": int(quantity), "buy_price": float(buy_price)})
            st.success(f"Added {stock_name} to your paper portfolio.")
    if st.session_state.portfolio:
        with st.spinner("Updating portfolio prices…"):
            portfolio_df = calculate_portfolio(st.session_state.portfolio)
        if not portfolio_df.empty:
            total_invested = portfolio_df["Invested"].sum()
            total_value = portfolio_df["Current Value"].sum()
            profit = total_value - total_invested
            p1,p2,p3 = st.columns(3)
            p1.metric("Invested", money(total_invested))
            p2.metric("Current value", money(total_value))
            p3.metric("Unrealised P/L", money(profit), pct((profit/total_invested*100) if total_invested else 0))
            st.dataframe(portfolio_df.style.format({
                "Buy price":"₹{:,.2f}", "Current price":"₹{:,.2f}", "Invested":"₹{:,.2f}",
                "Current Value":"₹{:,.2f}", "P/L":"₹{:,.2f}", "P/L %":"{:+.2f}%"
            }), use_container_width=True, hide_index=True)
            st.download_button("⬇️ Export portfolio CSV", portfolio_df.to_csv(index=False).encode("utf-8"),
                               "paper_portfolio.csv", "text/csv")
        if st.button("Clear paper portfolio", type="secondary"):
            st.session_state.portfolio = empty_portfolio()
            st.rerun()
    else:
        st.info("Your portfolio is empty. Add a holding above to begin.")

elif page == "Watchlist":
    st.subheader("My watchlist")
    if "watchlist" not in st.session_state:
        st.session_state.watchlist = ["RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK"]
    available = sorted(STOCK_UNIVERSE.keys())
    add_col, remove_col = st.columns(2)
    with add_col:
        to_add = st.selectbox("Add a stock", available)
        if st.button("＋ Add to watchlist"):
            if to_add not in st.session_state.watchlist:
                st.session_state.watchlist.append(to_add)
                st.rerun()
    with remove_col:
        if st.session_state.watchlist:
            to_remove = st.selectbox("Remove a stock", st.session_state.watchlist)
            if st.button("− Remove from watchlist"):
                st.session_state.watchlist.remove(to_remove)
                st.rerun()
    rows = []
    for name in st.session_state.watchlist:
        quote = fetch_quote(STOCK_UNIVERSE[name])
        if quote:
            rows.append({"Symbol": name, "Price": quote["price"], "Change %": quote["change_pct"],
                         "Day High": quote["day_high"], "Day Low": quote["day_low"]})
        else:
            rows.append({"Symbol": name, "Price": None, "Change %": None, "Day High": None, "Day Low": None})
    if rows:
        st.dataframe(pd.DataFrame(rows).style.format({
            "Price":"₹{:,.2f}", "Change %":"{:+.2f}%", "Day High":"₹{:,.2f}", "Day Low":"₹{:,.2f}"
        }), use_container_width=True, hide_index=True)

elif page == "About":
    st.subheader("About this project")
    st.markdown("""
    **Indian Stock Market Analytics Dashboard** is a portfolio-ready data visualization project.

    **Pipeline**
    1. Fetch market history and quote data from Yahoo Finance through `yfinance`.
    2. Clean and calculate indicators using Pandas and NumPy.
    3. Visualize price, volume and performance with Plotly.
    4. Present interactive research tools through Streamlit.

    **Important limitations**
    - Yahoo Finance is an unofficial data source for NSE/BSE symbols; coverage and timestamps can vary.
    - This project is educational and is not investment advice.
    - The portfolio is a paper tracker only. It does not connect to a broker.
    - No real-time execution, order placement, or guaranteed live feed is provided.
    """)
    st.code("streamlit run app.py", language="bash")
