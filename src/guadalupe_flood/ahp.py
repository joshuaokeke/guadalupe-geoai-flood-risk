"""Analytic hierarchy process (Saaty 1977, 1990).

Two ways of building the pairwise comparison matrix are used in the study:

* Kerr County hazard model: judgements derived from published AHP weights. A log-linear model
  ``log w_sc = a_s + b_c`` (study effect plus criterion effect) is fitted to the published
  weights, so that each study contributes only the ratios among the criteria it used. The
  consensus ratios are rounded to the Saaty scale (1 to 9 and reciprocals).
* Basin-wide screening index: expert judgements given directly as a dictionary of pairs.

Weights are the normalised principal eigenvector; consistency is checked with Saaty's ratio.
"""
from __future__ import annotations

from typing import Iterable, Mapping, Sequence

import numpy as np

SAATY = np.arange(1, 10, dtype=float)

# Saaty's random consistency index, extended to n = 15
RANDOM_INDEX = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45,
                10: 1.49, 11: 1.51, 12: 1.48, 13: 1.56, 14: 1.57, 15: 1.59}


def to_saaty(ratio: float) -> float:
    """Round a weight ratio to the nearest Saaty value (1 to 9, or its reciprocal)."""
    if ratio <= 0 or not np.isfinite(ratio):
        raise ValueError('ratio must be positive and finite')
    r = ratio if ratio >= 1 else 1.0 / ratio
    v = SAATY[np.argmin(np.abs(SAATY - r))]
    return float(v if ratio >= 1 else 1.0 / v)


def literature_consensus(rows: Iterable[Sequence], codes: Sequence[str]) -> dict[str, float]:
    """Consensus weights from published weights by a log-linear model with study effects.

    ``rows`` holds ``(study, criterion_published, code, weight)`` tuples. Every code must appear
    in at least one study. Returns weights that sum to one, keyed by ``codes``.
    """
    rows = list(rows)
    codes = list(codes)
    missing = [c for c in codes if c not in {r[2] for r in rows}]
    if missing:
        raise ValueError(f'No published weight for {missing}')
    studies = list(dict.fromkeys(r[0] for r in rows))
    X = np.zeros((len(rows), len(studies) + len(codes) - 1))
    y = np.empty(len(rows))
    for i, (study, _, code, weight) in enumerate(rows):
        X[i, studies.index(study)] = 1.0
        j = codes.index(code)
        if j > 0:                                   # first criterion is the reference level
            X[i, len(studies) + j - 1] = 1.0
        y[i] = np.log(weight)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    w = np.exp(np.r_[0.0, beta[len(studies):]])
    return dict(zip(codes, w / w.sum()))


def matrix_from_weights(weights: Mapping[str, float], codes: Sequence[str],
                        overrides: Mapping[tuple, float] | None = None) -> np.ndarray:
    """Pairwise matrix whose upper triangle holds Saaty-rounded weight ratios."""
    codes = list(codes)
    n = len(codes)
    A = np.ones((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            A[i, j] = to_saaty(weights[codes[i]] / weights[codes[j]])
            A[j, i] = 1.0 / A[i, j]
    for (a, b), v in (overrides or {}).items():
        i, j = codes.index(a), codes.index(b)
        A[i, j], A[j, i] = v, 1.0 / v
    return A


def matrix_from_judgements(codes: Sequence[str], pairwise: Mapping[tuple, float]) -> np.ndarray:
    """Pairwise matrix from judgements ``{(a, b): value}`` meaning "a is value times b"."""
    codes = list(codes)
    n = len(codes)
    A = np.ones((n, n))
    for (a, b), v in pairwise.items():
        if a in codes and b in codes:
            i, j = codes.index(a), codes.index(b)
            A[i, j], A[j, i] = v, 1.0 / v
    unjudged = [(codes[i], codes[j]) for i in range(n) for j in range(i + 1, n)
                if (codes[i], codes[j]) not in pairwise and (codes[j], codes[i]) not in pairwise]
    if unjudged:
        raise ValueError(f'No pairwise judgement for {unjudged}')
    return A


def eigen_weights(A: np.ndarray) -> tuple[np.ndarray, float, float, float]:
    """Principal-eigenvector weights, lambda_max, consistency index and consistency ratio."""
    A = np.asarray(A, dtype=float)
    n = A.shape[0]
    if A.shape != (n, n):
        raise ValueError('A must be square')
    ev, vec = np.linalg.eig(A)
    k = int(np.argmax(ev.real))
    w = np.abs(vec[:, k].real)
    w /= w.sum()
    lam = float(ev.real[k])
    ci = (lam - n) / (n - 1) if n > 2 else 0.0
    if n > 2 and n not in RANDOM_INDEX:
        raise ValueError(f'No random index for n = {n}')
    cr = ci / RANDOM_INDEX[n] if n > 2 else 0.0
    return w, lam, ci, cr


def ahp(codes: Sequence[str], A: np.ndarray, cr_max: float = 0.10) -> dict:
    """Weights of ``codes`` from matrix ``A``; raises if the consistency ratio reaches ``cr_max``."""
    w, lam, ci, cr = eigen_weights(A)
    if cr >= cr_max:
        raise ValueError(f'Pairwise matrix inconsistent (CR = {cr:.3f})')
    return {'weights': dict(zip(codes, w)), 'lambda_max': lam, 'CI': ci, 'CR': cr}


def saaty_text(v: float) -> str:
    """Saaty value as printed in the paper's tables: '3' or '1/3'."""
    return f'{v:.0f}' if v >= 1 else f'1/{1 / v:.0f}'
