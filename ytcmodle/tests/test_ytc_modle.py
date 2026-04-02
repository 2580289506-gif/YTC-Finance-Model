import numpy as np
import pandas as pd

from ytcmodle.learning.ytc_modle import YtcModle, discretize_returns
from ytcmodle.time_ctx.calendar import attach_calendar_columns
from ytcmodle.time_ctx.sessions import attach_session_columns


def test_discretize_and_score():
    rng = np.random.default_rng(0)
    n = 200
    idx = pd.date_range("2024-06-01", periods=n, freq="h", tz="UTC")
    df = pd.DataFrame(
        {
            "timestamp": idx,
            "close": 100 + np.cumsum(rng.normal(0, 0.5, n)),
        }
    )
    df["ret_1"] = df["close"].pct_change()
    df = attach_session_columns(df)
    df = attach_calendar_columns(df, market="crypto")
    X_sets, meta = discretize_returns(df.dropna())
    model = YtcModle(min_support=0.01, jaccard_weight=0.5)
    r = model.fit_score(df.dropna(), X_sets, meta)
    assert not r.feature_ranking.empty or len(X_sets.columns) == 0
