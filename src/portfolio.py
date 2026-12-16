import pandas as pd
from .market_data import fetch_quote

def empty_portfolio():
    return []

def calculate_portfolio(holdings):
    rows = []
    for holding in holdings:
        symbol = holding["symbol"]
        qty = int(holding["quantity"])
        buy = float(holding["buy_price"])
        quote = fetch_quote(symbol)
        current = quote["price"] if quote else None
        invested = qty * buy
        value = qty * current if current is not None else None
        pnl = value - invested if value is not None else None
        pnl_pct = (pnl / invested * 100) if pnl is not None and invested else None
        rows.append({
            "Symbol": symbol.replace(".NS", ""),
            "Quantity": qty,
            "Buy price": buy,
            "Current price": current,
            "Invested": invested,
            "Current Value": value,
            "P/L": pnl,
            "P/L %": pnl_pct,
        })
    return pd.DataFrame(rows)
