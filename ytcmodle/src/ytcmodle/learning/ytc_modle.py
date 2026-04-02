"""
YtcModle 核心：多语境集合交集 + Jaccard 评分（非树模型）。

模型名称 ytcmodle 纪念作者余天赐 (YTC)。
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


def _qbin(x: pd.Series, q: int = 5) -> pd.Series:
    """Quantile bins; NaN -> -1."""
    s = x.replace([np.inf, -np.inf], np.nan)
    try:
        b = pd.qcut(s.rank(method="first"), q, labels=False, duplicates="drop")
    except ValueError:
        b = pd.Series(np.nan, index=s.index)
    b = b.fillna(-1).astype(int)
    return b


def discretize_returns(
    df: pd.DataFrame,
    return_col: str = "ret_1",
    n_bins: int = 5,
) -> tuple[pd.DataFrame, dict[str, str]]:
    """
    Build per-row set membership columns from time + event + return context.

    Returns
    -------
    X_sets : DataFrame
        Integer bin IDs per dimension; each column is one 'set family'.
    meta : dict
        Column name descriptions.
    """
    out = pd.DataFrame(index=df.index)
    meta: dict[str, str] = {}

    if return_col in df.columns:
        out["ret_bin"] = _qbin(df[return_col], n_bins)
        meta["ret_bin"] = "return quantile bin"

    for c in ("session",):
        if c in df.columns:
            out["session_id"] = df[c].astype("category").cat.codes
            meta["session_id"] = "trading session"

    for c in ("utc_hour",):
        if c in df.columns:
            out["hour_bin"] = _qbin(df[c].astype(float), min(n_bins, 24))
            meta["hour_bin"] = "UTC hour bin"

    for c in ("is_weekend", "is_holiday", "event_volatility", "event_policy", "event_war_news"):
        if c in df.columns:
            out[c] = df[c].astype(int)
            meta[c] = "binary context"

    if "sentiment_bucket" in df.columns:
        out["sent_id"] = df["sentiment_bucket"].astype(int) + 1
        meta["sent_id"] = "sentiment {-1,0,1} shifted"

    out = out.fillna(-1).astype(np.int64)
    return out, meta


@dataclass
class YtcModleResult:
    """Ranking table and raw co-occurrence stats."""

    feature_ranking: pd.DataFrame
    pair_counts: pd.DataFrame


class YtcModle:
    """
    ytcmodle 模型：跨维度集合交集评分（韦恩式）。

    每个样本在若干语境维度上形成原子键；统计共现与 Jaccard，用于筛选
    「多语境同时成立」的高质量模式。
    """

    def __init__(self, min_support: float = 0.02, jaccard_weight: float = 0.5):
        self.min_support = min_support
        self.jaccard_weight = jaccard_weight

    def fit_score(
        self,
        df: pd.DataFrame,
        X_sets: pd.DataFrame,
        meta: dict[str, str] | None = None,
    ) -> YtcModleResult:
        n = len(X_sets)
        cols = list(X_sets.columns)
        if not cols:
            empty = pd.DataFrame(columns=["pattern", "support", "jaccard", "score"])
            return YtcModleResult(empty, pd.DataFrame())

        from collections import Counter

        keys_per_row: list[list[str]] = []
        for _, row in X_sets.iterrows():
            ks = [f"{c}={int(row[c])}" for c in cols]
            keys_per_row.append(ks)

        pair_ctr: Counter[tuple[str, str]] = Counter()
        single_ctr: Counter[str] = Counter()
        for ks in keys_per_row:
            for k in ks:
                single_ctr[k] += 1
            m = len(ks)
            for i in range(m):
                for j in range(i + 1, m):
                    a, b = ks[i], ks[j]
                    if a > b:
                        a, b = b, a
                    pair_ctr[(a, b)] += 1

        rows = []
        for (a, b), c in pair_ctr.items():
            sup = c / n
            if sup < self.min_support:
                continue
            sa = single_ctr[a] / n
            sb = single_ctr[b] / n
            union = sa + sb - sup
            jac = sup / union if union > 1e-12 else 0.0
            score = (1.0 - self.jaccard_weight) * sup + self.jaccard_weight * jac
            rows.append(
                {
                    "pattern": f"{a} ∩ {b}",
                    "support": sup,
                    "jaccard": jac,
                    "score": score,
                }
            )

        ranking = pd.DataFrame(rows)
        if not ranking.empty:
            ranking = ranking.sort_values("score", ascending=False).reset_index(drop=True)

        pair_df = pd.DataFrame(
            [(f"{a}∩{b}", c) for (a, b), c in pair_ctr.items()],
            columns=["pair", "count"],
        )
        _ = meta
        return YtcModleResult(feature_ranking=ranking, pair_counts=pair_df)


def row_intersection_strength(X_sets: pd.DataFrame) -> pd.Series:
    """Per-row normalized count of active dimensions (non -1)."""
    arr = X_sets.to_numpy()
    active = (arr >= 0).sum(axis=1)
    return pd.Series(active / max(1, arr.shape[1]), index=X_sets.index)


# 旧名称兼容（若曾引用早期 Venn* 命名）
VennScoreResult = YtcModleResult
VennIntersectionLearner = YtcModle
