"""Runnable quickstart (no dependency on examples folder on PYTHONPATH)."""

from __future__ import annotations


def main() -> None:
    import numpy as np
    import pandas as pd

    from ytcmodle.data.ccxt_fetcher import fetch_ohlcv_ccxt
    from ytcmodle.events.news_stub import attach_event_columns
    from ytcmodle.learning.ytc_modle import YtcModle, discretize_returns
    from ytcmodle.time_ctx.calendar import attach_calendar_columns
    from ytcmodle.time_ctx.sessions import attach_session_columns

    print("YtcModle (ytcmodle) quickstart — 余天赐 / 淮北师范大学\n")
    try:
        df = fetch_ohlcv_ccxt("binance", "BTC/USDT", timeframe="1h", limit=300)
    except Exception as e:
        print("ccxt 拉取失败，使用合成数据演示:", e)
        rng = np.random.default_rng(42)
        n = 400
        idx = pd.date_range("2024-01-01", periods=n, freq="h", tz="UTC")
        close = 40000 + np.cumsum(rng.normal(0, 50, n))
        df = pd.DataFrame(
            {
                "timestamp": idx,
                "open": close + rng.normal(0, 5, n),
                "high": close + np.abs(rng.normal(20, 10, n)),
                "low": close - np.abs(rng.normal(20, 10, n)),
                "close": close,
                "volume": rng.uniform(100, 1000, n),
            }
        )

    df = attach_session_columns(df, ts_col="timestamp")
    df = attach_calendar_columns(df, ts_col="timestamp", market="crypto")
    df = attach_event_columns(df, ts_col="timestamp")
    df["ret_1"] = df["close"].pct_change()

    X_sets, meta = discretize_returns(df, return_col="ret_1")
    model = YtcModle(min_support=0.03, jaccard_weight=0.45)
    result = model.fit_score(df, X_sets, meta)
    print("Top intersection patterns (韦恩交叉, ytcmodle):")
    print(result.feature_ranking.head(15).to_string())
    print("\n完成。")


if __name__ == "__main__":
    main()
