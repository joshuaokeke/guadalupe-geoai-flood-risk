"""Exposure index and the risk index R = H x E x V."""
from __future__ import annotations

from typing import Mapping

import numpy as np

EXPOSURE_COMPONENTS = ['population', 'buildings', 'roads', 'facilities']


def exposure_index(components: Mapping[str, np.ndarray], weights: Mapping[str, float] | None = None,
                   percentile: float = 99.0) -> tuple[np.ndarray, dict[str, float]]:
    """Exposure E of each cell, from 0 to 1.

    Each component (residents, building footprint area, road length, facility count per cell) is
    divided by its ``percentile`` over the cells where it is positive and capped at one, so that a
    few very large values do not compress the rest. The scaled components are then combined with
    ``weights`` (equal weights by default). Returns E and the scale used for each component.
    """
    names = list(components)
    weights = weights or {k: 1.0 / len(names) for k in names}
    first = np.asarray(components[names[0]], dtype='float64')
    E = np.zeros(first.shape)
    scale = {}
    for k in names:
        v = np.asarray(components[k], dtype='float64')
        pos = v[v > 0]
        scale[k] = float(np.percentile(pos, percentile)) if pos.size else 1.0
        E += weights[k] * np.clip(v / scale[k], 0, 1)
    return E, scale


def residential_weight(footprint_m2: np.ndarray, floors: np.ndarray, residential: np.ndarray) -> np.ndarray:
    """Residential floor area of each building: footprint times floors (1 to 10, missing = 1),
    zero for buildings whose Overture class or subtype is not residential."""
    f = np.clip(np.nan_to_num(np.asarray(floors, dtype='float64'), nan=1.0), 1, 10)
    return np.where(np.asarray(residential, dtype=bool), np.asarray(footprint_m2, dtype='float64') * f, 0.0)


def dasymetric_population(block_pop: np.ndarray, block_id: np.ndarray, res_weight: np.ndarray,
                          any_weight: np.ndarray) -> np.ndarray:
    """Share each 2020 census block's population among its buildings.

    Residents go to residential buildings in proportion to ``res_weight`` (residential floor
    area). In a block with no residential building they are shared by footprint area
    (``any_weight``). ``block_id`` gives the 0-based block index of each building.
    """
    block_id = np.asarray(block_id)
    rw = np.asarray(res_weight, dtype='float64')
    aw = np.asarray(any_weight, dtype='float64')
    n = len(block_pop)
    w_res = np.bincount(block_id, weights=rw, minlength=n)[block_id]
    w_any = np.bincount(block_id, weights=aw, minlength=n)[block_id]
    with np.errstate(invalid='ignore', divide='ignore'):
        share = np.where(w_res > 0, rw / w_res, np.where(w_any > 0, aw / w_any, 0.0))
    return np.asarray(block_pop, dtype='float64')[block_id] * share


def risk_index(H: np.ndarray, E: np.ndarray, V: np.ndarray) -> np.ndarray:
    """R = H x E x V; zero where nothing is exposed."""
    R = np.asarray(H, dtype='float64') * np.asarray(E, dtype='float64') * np.asarray(V, dtype='float64')
    return np.nan_to_num(R, nan=0.0)


def exposure_weighted_mean(values: np.ndarray, exposure: np.ndarray, zone: np.ndarray,
                           n_zones: int) -> np.ndarray:
    """Mean of ``values`` over each zone, weighted by exposure (used for block H and V).
    ``zone`` holds 1-based zone numbers; 0 marks cells outside every zone."""
    zone = np.asarray(zone).ravel()
    v = np.asarray(values, dtype='float64').ravel()
    e = np.asarray(exposure, dtype='float64').ravel()
    m = (zone > 0) & np.isfinite(v) & np.isfinite(e)
    ew = np.bincount(zone[m], weights=e[m], minlength=n_zones + 1)[1:]
    vw = np.bincount(zone[m], weights=(v * e)[m], minlength=n_zones + 1)[1:]
    with np.errstate(invalid='ignore', divide='ignore'):
        return vw / ew
