import numpy as np
import pytest

from guadalupe_flood import scoring


def test_fixed_breaks_follow_the_direction_of_hazard():
    hand = np.array([0.5, 3, 7, 15, 40, np.nan])
    s = scoring.score(hand, 'fixed', [2, 5, 10, 20], direction='lower')
    assert s[:5].tolist() == [5, 4, 3, 2, 1]
    assert np.isnan(s[5])
    imperv = np.array([0, 20, 30, 60, 90])
    assert scoring.score(imperv, 'fixed', [10, 25, 50, 75], 'higher').tolist() == [1, 2, 3, 4, 5]


def test_quantile_scores_are_balanced():
    v = np.arange(1000, dtype=float)
    s = scoring.score(v, 'quantile', direction='higher')
    counts = np.bincount(s.astype(int))[1:]
    assert counts.min() >= 199 and counts.max() <= 201


def test_soil_groups_map_to_scores():
    s = scoring.score(np.array([1, 2, 3, 4]), 'classes', {1: 1.0, 2: 2.33, 3: 3.67, 4: 5.0})
    assert s.tolist() == [1.0, 2.33, 3.67, 5.0]


def test_wlc_drops_missing_criteria_from_the_denominator():
    scores = {'A': np.array([5.0, 5.0]), 'B': np.array([1.0, np.nan])}
    S = scoring.weighted_linear_combination(scores, {'A': 0.75, 'B': 0.25})
    assert S[0] == pytest.approx(4.0)
    assert S[1] == pytest.approx(5.0)
    assert scoring.hazard_index(S).tolist() == pytest.approx([0.75, 1.0])


def test_classify_and_breaks():
    v = np.r_[np.linspace(1, 2, 50), np.linspace(4, 5, 50), np.nan]
    br = scoring.fit_breaks(v, 'equal_interval')
    assert br == pytest.approx([1.8, 2.6, 3.4, 4.2])
    c = scoring.classify(v, br)
    assert c[0] == 1 and c[-2] == 5 and c[-1] == 0
    nb = scoring.fit_breaks(v, 'natural_breaks', k=2)
    assert 2 <= nb[0] < 4


def test_renormalise_keeps_sum_one():
    w = scoring.renormalise({'A': 0.5, 'B': 0.3, 'C': 0.2}, 'A', 1.2)
    assert sum(w.values()) == pytest.approx(1.0)
    assert w['A'] == pytest.approx(0.6 / 1.1)
