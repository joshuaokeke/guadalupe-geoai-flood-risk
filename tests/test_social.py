import numpy as np
import pandas as pd
import pytest

from guadalupe_flood import social


def test_terciles_without_ties():
    cls, p33, p66 = social.tercile_classify(np.arange(1, 10))
    assert cls.tolist() == [0, 0, 0, 1, 1, 1, 2, 2, 2]


def test_terciles_keep_ties_together():
    v = [0, 0, 0, 0, 0, 0, 0, 1, 2, 3, np.nan]
    cls, p33, p66 = social.tercile_classify(v)
    assert cls[:7].tolist() == [0] * 7
    assert cls[-1] == -1
    assert set(cls[7:10]) <= {1, 2}


def test_bivariate_class():
    assert social.bivariate_class(np.array([0, 2, -1]), np.array([2, 2, 1])).tolist() == [2, 8, -1]


def test_spearman_interval_contains_rho():
    rng = np.random.default_rng(3)
    x = rng.normal(size=40)
    y = x + rng.normal(size=40)
    r = social.spearman_with_ci(x, y)
    assert r['ci_low'] < r['rho'] < r['ci_high']
    assert r['n'] == 40


def test_concentration_index_signs():
    pop = np.ones(4)
    # all at-risk residents in the most vulnerable unit (highest value first)
    x, y = social.concentration_curve([4, 3, 2, 1], pop, [10, 0, 0, 0])
    assert social.concentration_index(x, y) == pytest.approx(0.75)
    x, y = social.concentration_curve([4, 3, 2, 1], pop, [1, 1, 1, 1])
    assert social.concentration_index(x, y) == pytest.approx(0.0)
    x, y = social.concentration_curve([4, 3, 2, 1], pop, [0, 0, 0, 10])
    assert social.concentration_index(x, y) < 0


def test_representation_ratio():
    rr = social.representation_ratio([30, 70], 100, [200, 800], 1000)
    assert rr.tolist() == pytest.approx([1.5, 0.875])


def test_vulnerability_index_skips_missing_parts():
    v = social.vulnerability_index([0.9, np.nan], [0.3, 0.4], [0.6, np.nan])
    assert v.tolist() == pytest.approx([0.6, 0.4])


def test_demographic_vulnerability_orients_income():
    t = pd.DataFrame({'pct_poverty': [10, 20, 30], 'med_hh_income': [90, 60, 30]})
    v = social.demographic_vulnerability(t, {'pct_poverty': 1, 'med_hh_income': -1})
    assert v.is_monotonic_increasing
