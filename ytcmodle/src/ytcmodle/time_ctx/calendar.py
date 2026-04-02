"""Weekday / weekend / holiday placeholders (extend with exchange calendars)."""

from __future__ import annotations

import pandas as pd

# Minimal US equity holidays (approximate; extend with pandas_market_calendars)
US_EQUITY_HOLIDAYS_2024 = {
    "2024-01-01",
    "2024-01-15",
    "2024-02-19",
    "2024-03-29",
    "2024-05-27",
    "2024-06-19",
    "2024-07-04",
    "2024-09-02",
    "2024-11-28",
    "2024-12-25",
}


def attach_calendar_columns(
    df: pd.DataFrame,
    ts_col: str = "timestamp",
    market: str = "crypto",
) -> pd.DataFrame:
    """
    market: 'crypto' | 'fx' | 'us_equity'
    - crypto: trades 24/7; weekend flag still useful for flow regimes
    - us_equity: is_holiday uses stub list
    """
    out = df.copy()
    ts = pd.to_datetime(out[ts_col], utc=True)
    out["dow"] = ts.dt.dayofweek
    out["is_weekend"] = ts.dt.dayofweek.isin([5, 6]).astype(int)
    out["is_weekday"] = (~ts.dt.dayofweek.isin([5, 6])).astype(int)

    if market == "us_equity":
        d = ts.dt.strftime("%Y-%m-%d")
        out["is_holiday"] = d.isin(US_EQUITY_HOLIDAYS_2024).astype(int)
    else:
        out["is_holiday"] = 0

    out["market"] = market
    return out


def resample_ohlcv(df: pd.DataFrame, rule: str, ts_col: str = "timestamp") -> pd.DataFrame:
    """Resample OHLCV to a new timeframe (e.g. rule='4h', '1D')."""
    d = df.set_index(ts_col).sort_index()
    agg = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
    }
    cols = [c for c in agg if c in d.columns]
    return d[cols].resample(rule).agg({c: agg[c] for c in cols}).dropna(how="any").reset_index()
