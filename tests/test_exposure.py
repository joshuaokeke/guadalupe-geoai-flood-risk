import numpy as np
import pytest

from guadalupe_flood import exposure


def test_exposure_index_is_bounded():
    comp = {'population': np.r_[np.zeros(5), np.arange(1, 101)],
            'buildings': np.r_[np.zeros(5), np.arange(1, 101) * 50.0]}
    E, scale = exposure.exposure_index(comp)
    assert E.min() == 0 and E.max() <= 1
    assert scale['population'] == pytest.approx(np.percentile(np.arange(1, 101), 99))


def test_dasymetric_population_conserves_block_totals():
    block = np.array([0, 0, 0, 1, 1])
    res = exposure.residential_weight(np.array([100, 300, 50, 80, 20]), np.array([1, 2, np.nan, 1, 1]),
                                      np.array([True, True, False, False, False]))
    pop = exposure.dasymetric_population(np.array([70.0, 10.0]), block, res, np.array([100, 300, 50, 80, 20]))
    assert pop[:3].sum() == pytest.approx(70.0)
    assert pop[:3].tolist() == pytest.approx([10.0, 60.0, 0.0])
    assert pop[3:].tolist() == pytest.approx([8.0, 2.0])     # no residential building: footprint share


def test_risk_and_weighted_mean():
    assert exposure.risk_index([0.5, np.nan], [0.4, 1], [0.5, 1]).tolist() == pytest.approx([0.1, 0.0])
    zone = np.array([1, 1, 2, 0])
    m = exposure.exposure_weighted_mean(np.array([1.0, 0.0, 0.5, 9.0]), np.array([3.0, 1.0, 2.0, 1.0]), zone, 2)
    assert m.tolist() == pytest.approx([0.75, 0.5])
