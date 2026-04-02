"""OHLCV via ccxt unified API."""

from __future__ import annotations

import pandas as pd


def fetch_ohlcv_ccxt(
    exchange_id: str,
    symbol: str,
    timeframe: str = "1h",
    limit: int = 500,
    since_ms: int | None = None,
) -> pd.DataFrame:
    """
    Fetch candles and return a DataFrame with UTC timestamp column.

    Parameters
    ----------
    exchange_id : str
        e.g. 'binance', 'okx', 'kraken'
    symbol : str
        Unified symbol e.g. 'BTC/USDT'
    timeframe : str
        ccxt timeframe: '1m', '5m', '1h', '1d', ...
    limit : int
        Number of candles (exchange-dependent max).
    since_ms : int | None
        Optional start time in milliseconds.
    """
    import ccxt  # lazy

    ex_class = getattr(ccxt, exchange_id)
    ex = ex_class({"enableRateLimit": True})
    ohlcv = ex.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit, since=since_ms)
    df = pd.DataFrame(
        ohlcv,
        columns=["timestamp", "open", "high", "low", "close", "volume"],
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    return df
