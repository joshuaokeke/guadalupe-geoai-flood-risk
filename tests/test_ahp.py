import numpy as np
import pytest

from guadalupe_flood import ahp
from guadalupe_flood import literature as lit


def test_to_saaty_rounds_ratios_and_reciprocals():
    assert ahp.to_saaty(2.4) == 2
    assert ahp.to_saaty(2.6) == 3
    assert ahp.to_saaty(12.0) == 9
    assert ahp.to_saaty(1 / 3.2) == pytest.approx(1 / 3)
    with pytest.raises(ValueError):
        ahp.to_saaty(0)


def test_consistent_matrix_has_zero_ci():
    w = np.array([0.5, 0.3, 0.2])
    A = w[:, None] / w[None, :]
    weights, lam, ci, cr = ahp.eigen_weights(A)
    assert np.allclose(weights, w)
    assert lam == pytest.approx(3.0)
    assert ci == pytest.approx(0.0, abs=1e-12)
    assert cr == pytest.approx(0.0, abs=1e-12)


def test_literature_consensus_recovers_common_ratios():
    # two studies with the same ratios on different scales give exactly those ratios
    rows = [('s1', 'a', 'A', 2.0), ('s1', 'b', 'B', 1.0), ('s2', 'a', 'A', 0.4), ('s2', 'c', 'C', 0.1),
            ('s2', 'b', 'B', 0.2)]
    w = ahp.literature_consensus(rows, ['A', 'B', 'C'])
    assert w['A'] / w['B'] == pytest.approx(2.0)
    assert w['B'] / w['C'] == pytest.approx(2.0)
    assert sum(w.values()) == pytest.approx(1.0)


def test_kerr_county_weights_match_the_paper():
    w_lit = ahp.literature_consensus(lit.PUBLISHED_WEIGHTS, lit.KERR_CODES)
    A = ahp.matrix_from_weights(w_lit, lit.KERR_CODES)
    res = ahp.ahp(lit.KERR_CODES, A)
    expected = {'HAND': 0.084, 'FLOWLEN': 0.177, 'QVOL': 0.084, 'RAIN_MAX': 0.153, 'FACC': 0.153,
                'SLOPE': 0.153, 'HSG': 0.073, 'IMPERV': 0.122}
    for c, v in expected.items():
        assert res['weights'][c] == pytest.approx(v, abs=5e-4)
    assert res['lambda_max'] == pytest.approx(8.098, abs=5e-4)
    assert res['CR'] == pytest.approx(0.0099, abs=5e-5)
    fluvial = sum(res['weights'][c] for c in lit.KERR_CODES if lit.KERR_COMPONENT[c] == 'fluvial')
    assert fluvial == pytest.approx(0.346, abs=5e-4)


def test_basin_screening_weights_match_the_paper():
    A = ahp.matrix_from_judgements(lit.BASIN_CODES, lit.BASIN_PAIRWISE)
    res = ahp.ahp(lit.BASIN_CODES, A)
    expected = [0.325, 0.191, 0.191, 0.115, 0.069, 0.067, 0.042]
    assert [round(res['weights'][c], 3) for c in lit.BASIN_CODES] == expected
    assert res['lambda_max'] == pytest.approx(7.061, abs=5e-4)
    assert res['CR'] == pytest.approx(0.008, abs=5e-4)


def test_missing_judgement_is_reported():
    with pytest.raises(ValueError, match='No pairwise judgement'):
        ahp.matrix_from_judgements(['A', 'B', 'C'], {('A', 'B'): 3, ('A', 'C'): 5})


def test_inconsistent_matrix_is_rejected():
    A = np.array([[1, 9, 1 / 9], [1 / 9, 1, 9], [9, 1 / 9, 1]])
    with pytest.raises(ValueError, match='inconsistent'):
        ahp.ahp(['A', 'B', 'C'], A)
