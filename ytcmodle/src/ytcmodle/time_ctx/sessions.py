"""Trading session labels (Asia / Europe / US) in UTC."""

from __future__ import annotations

import pandas as pd


def utc_hour(ts: pd.Series) -> pd.Series:
    s = pd.to_datetime(ts, utc=True)
    return s.dt.hour


def session_from_utc_hour(h: int) -> str:
    """
    Rough FX-style overlap (UTC):
    - Asia:   00–08
    - Europe: 07–16 (overlap with Asia 07–08)
    - US:     13–22 (overlap with Europe 13–16)
    Priority when multiple: US > Europe > Asia for hour in overlap windows
    (customize for your thesis).
    """
    if 13 <= h <= 22:
        return "us"
    if 7 <= h <= 16:
        return "europe"
    if 0 <= h <= 8:
        return "asia"
    return "off_hours"


def attach_session_columns(df: pd.DataFrame, ts_col: str = "timestamp") -> pd.DataFrame:
    out = df.copy()
    h = utc_hour(out[ts_col])
    out["utc_hour"] = h
    out["session"] = h.map(session_from_utc_hour)
    out["session_asia"] = (out["session"] == "asia").astype(int)
    out["session_europe"] = (out["session"] == "europe").astype(int)
    out["session_us"] = (out["session"] == "us").astype(int)
    return out
