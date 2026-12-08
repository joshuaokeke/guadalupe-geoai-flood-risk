"""Criterion scoring, weighted linear combination and hazard classes."""
from __future__ import annotations

from typing import Mapping, Sequence

import numpy as np

# Kerr County hazard model: how each criterion is scored from 1 (low hazard) to 5 (high hazard).
# 'fixed' breaks are physical thresholds; 'quantile' uses study-area quintiles.
KERR_RECLASS = {
    'HAND': ('fixed', [2, 5, 10, 20]),              # m
    'FLOWLEN': ('fixed', [0.25, 0.5, 1, 2]),        # km
    'QVOL': ('quantile', None),                     # log10 m3
    'RAIN_MAX': ('quantile', None),                 # mm/day
    'FACC': ('fixed', [-2, -1, 0, 1]),              # log10 km2: 0.01, 0.1, 1 and 10 km2
    'SLOPE': ('fixed', [2, 5, 10, 20]),             # degrees
    'IMPERV': ('fixed', [10, 25, 50, 75]),          # per cent
    'HSG': ('classes', {1: 1.0, 2: 2.33, 3: 3.67, 4: 5.0}),   # hydrologic soil group A to D
}
# Direction of hazard: 'higher' when hazard rises with the value, 'lower' when it falls
KERR_DIRECTION = {'HAND': 'lower', 'FLOWLEN': 'lower', 'QVOL': 'higher', 'RAIN_MAX': 'higher',
                  'FACC': 'higher', 'SLOPE': 'lower', 'HSG': 'higher', 'IMPERV': 'higher'}
HAZARD_LABELS = ['Very Low', 'Low', 'Medium', 'High', 'Very High']


def score(values: np.ndarray, kind: str, breaks=None, direction: str = 'higher') -> np.ndarray:
    """Score values 1 to 5.

    kind ``'fixed'`` uses the four given breaks, ``'quantile'`` the 20th to 80th percentiles of the
    values and ``'classes'`` a mapping from integer class to score. Missing values stay NaN.
    """
    v = np.asarray(values, dtype='float64')
    if kind == 'classes':
        s = np.full(v.shape, np.nan)
        for cls, sc in breaks.items():
            s[np.round(v) == cls] = sc
        return s
    if kind == 'quantile':
        breaks = list(np.nanpercentile(v, [20, 40, 60, 80]))
    elif kind != 'fixed':
        raise ValueError(f'unknown kind {kind!r}')
    if len(breaks) != 4:
        raise ValueError('four breaks are needed for five classes')
    k = np.digitize(v, breaks)
    s = ((k + 1) if direction == 'higher' else (5 - k)).astype('float64')
    s[np.isnan(v)] = np.nan
    return s


def weighted_linear_combination(scores: Mapping[str, np.ndarray], weights: Mapping[str, float],
                                codes: Sequence[str] | None = None) -> np.ndarray:
    """Weighted mean of the criterion scores. A missing score drops that criterion's weight from
    the cell's denominator, so a cell is scored from the criteria it has."""
    codes = list(codes or weights)
    n = np.asarray(scores[codes[0]]).size
    num, den = np.zeros(n), np.zeros(n)
    for c in codes:
        s = np.asarray(scores[c], dtype='float64').ravel()
        ok = np.isfinite(s)
        num[ok] += weights[c] * s[ok]
        den[ok] += weights[c]
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(den > 0, num / den, np.nan)


def hazard_index(S: np.ndarray) -> np.ndarray:
    """Rescale a 1 to 5 weighted score to the hazard index H = (S - 1) / 4 on 0 to 1."""
    return (np.asarray(S, dtype='float64') - 1.0) / 4.0


def fit_breaks(values: np.ndarray, method: str = 'natural_breaks', k: int = 5, seed: int = 42,
               sample: int | None = 200_000) -> list[float]:
    """Class breaks (k - 1 values) by natural breaks (Jenks, via mapclassify), quantiles or
    equal intervals. Natural breaks are fitted to a random sample of ``sample`` values."""
    v = np.asarray(values, dtype='float64')
    v = v[np.isfinite(v)]
    if method == 'natural_breaks':
        import mapclassify
        if sample is not None and v.size > sample:
            v = np.random.default_rng(seed).choice(v, sample, replace=False)
        np.random.seed(seed)
        return list(mapclassify.NaturalBreaks(v, k=k, initial=10).bins[:k - 1])
    if method == 'quantile':
        return list(np.percentile(v, np.linspace(0, 100, k + 1)[1:-1]))
    if method == 'equal_interval':
        lo, hi = v.min(), v.max()
        return list(lo + (hi - lo) * np.linspace(0, 1, k + 1)[1:-1])
    raise ValueError(f'unknown method {method!r}')


def classify(values: np.ndarray, breaks: Sequence[float]) -> np.ndarray:
    """Class 1 to len(breaks) + 1; 0 where the value is missing."""
    v = np.asarray(values, dtype='float64')
    c = (np.digitize(v, breaks) + 1).astype('uint8')
    c[~np.isfinite(v)] = 0
    return c


def renormalise(weights: Mapping[str, float], code: str, factor: float) -> dict[str, float]:
    """Multiply one weight by ``factor`` and rescale all weights to sum to one (sensitivity runs)."""
    w = dict(weights)
    w[code] *= factor
    tot = sum(w.values())
    return {k: v / tot for k, v in w.items()}
