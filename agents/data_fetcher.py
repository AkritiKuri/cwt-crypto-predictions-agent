"""
Agent 2: Data Fetcher
Pulls the last N candlestick bars (OHLCV) for BTC/ETH from Binance's
public API - no key needed, not geo-blocked, directly usable by Kronos.
"""
import requests
import pandas as pd

BINANCE_KLINES_URL = "https://api.binance.com/api/v3/klines"

SYMBOL_MAP = {"BTC": "BTCUSDT", "ETH": "ETHUSDT"}


def fetch_bars(asset="BTC", interval="1m", limit=500):
    """
    Fetch OHLCV bars for an asset.
    interval: '1m', '5m', etc. limit: max 1000 per Binance, we cap at
    Kronos's max_context (512) by default via config.
    """
    symbol = SYMBOL_MAP[asset]
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    response = requests.get(BINANCE_KLINES_URL, params=params, timeout=10)
    response.raise_for_status()
    raw = response.json()

    # Binance returns rows of: [open_time, open, high, low, close, volume, close_time, ...]
    df = pd.DataFrame(raw, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "num_trades",
        "taker_buy_base", "taker_buy_quote", "ignore"
    ])
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms")

    return df[["open_time", "open", "high", "low", "close", "volume", "close_time"]]


if __name__ == "__main__":
    for asset in ["BTC", "ETH"]:
        bars = fetch_bars(asset, interval="5m", limit=500)
        print(f"{asset}: {len(bars)} bars fetched")
        print(bars.tail(3))
        print()