import pandas as pd
from src.market_data import add_indicators

def test_indicator_columns_are_added():
    idx = pd.date_range("2024-01-01", periods=70, freq="D")
    df = pd.DataFrame({
        "Close": [100 + i * 0.5 for i in range(70)],
        "Open": [99 + i * 0.5 for i in range(70)],
        "High": [101 + i * 0.5 for i in range(70)],
        "Low": [98 + i * 0.5 for i in range(70)],
        "Volume": [1000] * 70,
    }, index=idx)
    result = add_indicators(df)
    for column in ["SMA20", "SMA50", "RSI", "MACD", "Signal"]:
        assert column in result.columns
    assert result["SMA20"].notna().any()
    assert result["MACD"].notna().any()
