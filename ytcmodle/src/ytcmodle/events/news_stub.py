"""Placeholder columns for policy / war / sentiment — replace with real feeds."""

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd


def _stable_noise(ts: pd.Series, salt: str) -> np.ndarray:
    """Deterministic pseudo-random in [0,1) per row from timestamp + salt."""
    out = np.zeros(len(ts), dtype=np.float64)
    for i, t in enumerate(ts.astype("int64") // 10**9):
        h = hashlib.sha256(f"{salt}:{t}".encode()).digest()
        out[i] = int.from_bytes(h[:8], "big") / (2**64)
    return out


def attach_event_columns(df: pd.DataFrame, ts_col: str = "timestamp") -> pd.DataFrame:
    """
    Stub event context:
    - event_volatility: 0 low / 1 elevated (replace with realized vol spike detector)
    - event_policy: 0/1 policy window (replace with central bank calendar)
    - sentiment_bucket: -1 bearish / 0 neutral / 1 bullish (replace with NLP)
    """
    out = df.copy()
    ts = pd.to_datetime(out[ts_col], utc=True)
    r1 = _stable_noise(ts, "vol")
    r2 = _stable_noise(ts, "pol")
    r3 = _stable_noise(ts, "sent")

    out["event_volatility"] = (r1 > 0.85).astype(int)
    out["event_policy"] = (r2 > 0.92).astype(int)
    sent = np.where(r3 < 0.33, -1, np.where(r3 > 0.66, 1, 0))
    out["sentiment_bucket"] = sent.astype(np.int8)
    out["event_war_news"] = ((r1 + r2) / 2 > 0.88).astype(int)
    return out
