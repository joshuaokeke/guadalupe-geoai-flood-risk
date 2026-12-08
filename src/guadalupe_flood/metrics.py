"""Accuracy and association measures used to check the hazard maps."""
from __future__ import annotations

import numpy as np
from scipy.stats import rankdata


def rank_auc(positive: np.ndarray, negative: np.ndarray) -> float:
    """Area under the ROC curve from the Mann-Whitney U statistic (Hanley and McNeil 1982).
    Ties count one half. NaN values are dropped."""
    pos = np.asarray(positive, dtype='float64')
    neg = np.asarray(negative, dtype='float64')
    pos, neg = pos[np.isfinite(pos)], neg[np.isfinite(neg)]
    if pos.size == 0 or neg.size == 0:
        return float('nan')
    r = rankdata(np.concatenate([pos, neg]))
    return float((r[:pos.size].sum() - pos.size * (pos.size + 1) / 2) / (pos.size * neg.size))


def contingency_scores(observed: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    """Hit rate, false alarm ratio and critical success index of a binary map."""
    o = np.asarray(observed, dtype=bool)
    p = np.asarray(predicted, dtype=bool)
    hits, misses, fa = int((o & p).sum()), int((o & ~p).sum()), int((~o & p).sum())
    return {'hits': hits, 'misses': misses, 'false_alarms': fa,
            'hit_rate': hits / max(hits + misses, 1),
            'false_alarm_ratio': fa / max(hits + fa, 1),
            'critical_success_index': hits / max(hits + misses + fa, 1)}


def frequency_ratio(classes: np.ndarray, event: np.ndarray, k: int = 5) -> np.ndarray:
    """Share of event cells in each class divided by the share of area in that class.
    Values above one mean the class holds more of the event than its area would suggest."""
    c = np.asarray(classes)
    e = np.asarray(event, dtype=bool)
    out = np.full(k, np.nan)
    for i in range(1, k + 1):
        sa = np.mean(c == i)
        se = ((c == i) & e).sum() / max(e.sum(), 1)
        out[i - 1] = se / sa if sa > 0 else np.nan
    return out


def variance_inflation(X: np.ndarray) -> np.ndarray:
    """Variance inflation factor of each column of X (ordinary least squares on the others)."""
    X = np.asarray(X, dtype='float64')
    out = np.empty(X.shape[1])
    for j in range(X.shape[1]):
        A = np.column_stack([np.ones(len(X)), np.delete(X, j, axis=1)])
        b, *_ = np.linalg.lstsq(A, X[:, j], rcond=None)
        resid = X[:, j] - A @ b
        r2 = 1 - np.sum(resid ** 2) / np.sum((X[:, j] - X[:, j].mean()) ** 2)
        out[j] = 1 / max(1 - r2, 1e-9)
    return out


def spatial_blocks(x: np.ndarray, y: np.ndarray, block_m: float = 3000.0) -> np.ndarray:
    """Integer block identifier of each point on a square grid of side ``block_m`` metres, used
    as the group in spatial cross-validation."""
    return (np.floor(np.asarray(x) / block_m).astype(np.int64) * 100000
            + np.floor(np.asarray(y) / block_m).astype(np.int64))
