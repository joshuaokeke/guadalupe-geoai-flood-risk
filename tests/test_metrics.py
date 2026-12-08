import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from guadalupe_flood import metrics


def test_rank_auc_matches_scikit_learn():
    rng = np.random.default_rng(1)
    pos = rng.normal(1.0, 1.0, 300)
    neg = rng.normal(0.0, 1.0, 500)
    y = np.r_[np.ones(300), np.zeros(500)]
    assert metrics.rank_auc(pos, neg) == pytest.approx(roc_auc_score(y, np.r_[pos, neg]))
    assert metrics.rank_auc(np.array([2.0, 3.0]), np.array([0.0, 1.0])) == 1.0
    assert np.isnan(metrics.rank_auc(np.array([]), np.array([1.0])))


def test_contingency_scores():
    o = np.array([1, 1, 1, 0, 0, 0], bool)
    p = np.array([1, 1, 0, 1, 0, 0], bool)
    s = metrics.contingency_scores(o, p)
    assert s['hit_rate'] == pytest.approx(2 / 3)
    assert s['false_alarm_ratio'] == pytest.approx(1 / 3)
    assert s['critical_success_index'] == pytest.approx(0.5)


def test_frequency_ratio():
    cls = np.array([1, 1, 2, 2, 5, 5, 5, 5, 3, 4])
    ev = np.array([0, 0, 0, 0, 1, 1, 1, 0, 0, 0], bool)
    fr = metrics.frequency_ratio(cls, ev)
    assert fr[4] == pytest.approx(1.0 / 0.4)
    assert fr[0] == 0


def test_vif_flags_collinearity():
    rng = np.random.default_rng(0)
    a = rng.normal(size=500)
    X = np.column_stack([a, a + rng.normal(scale=0.05, size=500), rng.normal(size=500)])
    v = metrics.variance_inflation(X)
    assert v[0] > 10 and v[1] > 10 and v[2] < 2


def test_spatial_blocks_group_nearby_points():
    b = metrics.spatial_blocks(np.array([100, 2900, 3100]), np.array([100, 200, 100]), 3000)
    assert b[0] == b[1] != b[2]
