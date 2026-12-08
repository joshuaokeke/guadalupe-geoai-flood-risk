"""Social vulnerability, bivariate terciles, rank correlation and concentration measures."""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

# 3 x 3 bivariate palettes: rows = flood tercile (low to high), columns = variable tercile
BIVARIATE_COLORS = [                      # Kerr County maps (hazard of residents)
    ['#e8f4f3', '#9ed3dc', '#3fa7c4'],
    ['#f2bfa6', '#b9a6a0', '#6e8a9a'],
    ['#de4f33', '#a8473f', '#5c3e48'],
]
BIVARIATE_COLORS_BASIN = [                # basin maps (screening score)
    ['#e8e8e8', '#ace4e4', '#5ac8c8'],
    ['#dfb0d6', '#a5add3', '#5698b9'],
    ['#be64ac', '#8c62aa', '#3b4994'],
]

# Indicators of the demographic component of V: +1 when a higher value means more vulnerable
VULNERABILITY_SIGNS = {'pct_poverty': 1, 'pct_unemployed': 1, 'pct_no_vehicle': 1, 'pct_renter': 1,
                       'pct_mobile': 1, 'pct_less_hs': 1, 'pct_65plus': 1, 'pct_under5': 1,
                       'pct_minority': 1, 'pct_lep': 1, 'pct_disability': 1, 'med_hh_income': -1}


def tercile_classify(values) -> tuple[np.ndarray, float, float]:
    """Tercile class 0, 1 or 2 of each value (-1 where missing), keeping tied values together.

    When the 33rd and 67th percentiles coincide (many equal values, for example zeros), every
    value at or below that level is class 0 and the remaining values are split at their median.
    Returns the classes and the two cut values.
    """
    s = pd.to_numeric(pd.Series(values), errors='coerce')
    p33, p66 = s.quantile(1 / 3), s.quantile(2 / 3)
    if p33 == p66:
        lo = s <= p33
        med = s[~lo].median()
        cls = np.where(lo, 0, np.where(s <= med, 1, 2))
        p66 = med
    else:
        cls = np.where(s <= p33, 0, np.where(s <= p66, 1, 2))
    cls = np.where(s.isna(), -1, cls).astype(int)
    return cls, float(p33), float(p66)


def bivariate_class(flood_tercile: np.ndarray, variable_tercile: np.ndarray) -> np.ndarray:
    """Cell of the 3 x 3 legend as 3 * flood + variable (0 to 8); -1 where either is missing."""
    f = np.asarray(flood_tercile)
    v = np.asarray(variable_tercile)
    return np.where((f >= 0) & (v >= 0), 3 * f + v, -1)


def percentile_rank(values, higher_is_vulnerable: bool = True) -> np.ndarray:
    """Percentile rank (0 to 1] oriented so that a high rank means more vulnerable."""
    s = pd.Series(np.asarray(values, dtype='float64'))
    return s.rank(pct=True, ascending=higher_is_vulnerable).to_numpy()


def demographic_vulnerability(table: pd.DataFrame, signs: dict[str, int]) -> pd.Series:
    """Mean percentile rank across indicators; ``signs`` gives +1 when a higher value means more
    vulnerable (poverty) and -1 when a lower value does (income)."""
    ranks = [table[c].rank(pct=True, ascending=(sg > 0)) for c, sg in signs.items()
             if c in table and table[c].notna().sum() >= 3]
    return pd.concat(ranks, axis=1).mean(axis=1, skipna=True)


def vulnerability_index(v_demographic, v_access, v_warning) -> np.ndarray:
    """V = mean of the demographic, accessibility and warning components (each a percentile rank
    from 0 to 1). A missing component is left out of that cell's mean."""
    stack = np.vstack([np.asarray(v_demographic, dtype='float64').ravel(),
                       np.asarray(v_access, dtype='float64').ravel(),
                       np.asarray(v_warning, dtype='float64').ravel()])
    ok = np.isfinite(stack)
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(ok.any(axis=0), np.where(ok, stack, 0).sum(axis=0) / ok.sum(axis=0), np.nan)


def spearman_with_ci(x, y, level: float = 0.95) -> dict[str, float]:
    """Spearman's rho with a confidence interval from the Fisher z transformation
    (standard error 1 / sqrt(n - 3))."""
    x = np.asarray(x, dtype='float64')
    y = np.asarray(y, dtype='float64')
    ok = np.isfinite(x) & np.isfinite(y)
    n = int(ok.sum())
    res = spearmanr(x[ok], y[ok])
    rho, p = float(res.correlation), float(res.pvalue)
    from scipy.stats import norm
    zc = norm.ppf(0.5 + level / 2)
    z = np.arctanh(np.clip(rho, -0.999, 0.999))
    se = 1 / np.sqrt(max(n - 3, 1))
    return {'rho': rho, 'p_value': p, 'n': n, 'ci_low': float(np.tanh(z - zc * se)),
            'ci_high': float(np.tanh(z + zc * se))}


def concentration_curve(rank_by, population, at_risk, ascending: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Cumulative share of residents (x) and of residents at risk (y), with units ordered from the
    most vulnerable. ``ascending=True`` puts the lowest values first (income, home value)."""
    d = pd.DataFrame({'r': rank_by, 'pop': population, 'risk': at_risk}).dropna()
    d = d[d['pop'] > 0].sort_values('r', ascending=ascending, kind='mergesort')
    x = np.r_[0, np.cumsum(d['pop'].to_numpy()) / d['pop'].sum()]
    y = np.r_[0, np.cumsum(d['risk'].to_numpy()) / max(d['risk'].sum(), 1e-9)]
    return x, y


def concentration_index(x: np.ndarray, y: np.ndarray) -> float:
    """CI = 2 x (area under the concentration curve) - 1 (Wagstaff et al. 1991, with units ranked
    from the most vulnerable). Positive values mean the at-risk residents are concentrated among
    the more vulnerable units; zero means an even spread."""
    x = np.asarray(x, dtype='float64')
    y = np.asarray(y, dtype='float64')
    return float(2 * np.sum(np.diff(x) * (y[1:] + y[:-1]) / 2) - 1)


def representation_ratio(group_in_class: Sequence[float], group_total: float,
                         residents_in_class: Sequence[float], residents_total: float) -> np.ndarray:
    """Share of a group living in each class divided by the share of all residents in that class.
    Above one, the group is over-represented in the class."""
    g = np.asarray(group_in_class, dtype='float64') / group_total
    r = np.asarray(residents_in_class, dtype='float64') / residents_total
    with np.errstate(invalid='ignore', divide='ignore'):
        return g / r
