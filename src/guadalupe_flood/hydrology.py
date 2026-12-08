"""Grid flow routing: depression filling, D8 directions, accumulation, path sums and travel time.

All routines are vectorised with NumPy so that a basin of several million 30 m cells runs in
memory without compiled extensions. Arrays are (rows, columns) with row 0 at the north edge.
"""
from __future__ import annotations

from typing import Mapping

import numpy as np

# Offsets of the eight neighbours: E, SE, S, SW, W, NW, N, NE
D8_DR = np.array([0, 1, 1, 1, 0, -1, -1, -1], dtype=np.int64)
D8_DC = np.array([1, 1, 0, -1, -1, -1, 0, 1], dtype=np.int64)
D8_LEN = np.array([1, np.sqrt(2), 1, np.sqrt(2), 1, np.sqrt(2), 1, np.sqrt(2)])

# Upland-method velocity coefficient k (m/s) in V = k S^0.5, S in per cent: FHWA HEC-22
# Table 3-3 (from the NRCS upland method), mapped to NLCD land-cover classes
K_NLCD = {
    11: 0.457,                          # open water: grassed waterway
    21: 0.213,                          # developed, open space: short grass
    22: 0.491,                          # developed, low intensity: unpaved
    23: 0.619, 24: 0.619,               # developed, medium and high intensity: paved
    31: 0.305,                          # barren: nearly bare and untilled
    41: 0.076, 42: 0.076, 43: 0.076,    # forest with heavy ground litter
    52: 0.152,                          # shrub: woodland, minimum tillage
    71: 0.213, 81: 0.213,               # grassland, pasture: short grass pasture
    82: 0.274,                          # cultivated crops: straight row
    90: 0.076, 95: 0.076,               # wetlands: dense vegetation
}
K_DEFAULT = 0.213

S_MIN_PCT = 0.1                                     # slope floor for velocity (per cent)
V_HILL_MIN, V_HILL_MAX = 0.01, 2.0                  # m/s, overland and shallow concentrated flow
V_CH_MEAN, V_CH_MIN, V_CH_MAX = 1.0, 0.3, 3.0       # m/s, channel flow
ISO_BREAKS_H = [0.5, 1.0, 2.0, 4.0]
ISO_LABELS = ['0 to 0.5 h', '0.5 to 1 h', '1 to 2 h', '2 to 4 h', 'more than 4 h']


def _shift(a: np.ndarray, dr: int, dc: int, fill) -> np.ndarray:
    """Return b with b[r, c] = a[r + dr, c + dc]; cells that fall off the grid get ``fill``."""
    out = np.full_like(a, fill)
    nr, nc = a.shape
    r0, r1 = max(0, -dr), min(nr, nr - dr)
    c0, c1 = max(0, -dc), min(nc, nc - dc)
    out[r0:r1, c0:c1] = a[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
    return out


def outlet_cells(valid: np.ndarray) -> np.ndarray:
    """Valid cells that touch the grid edge or a no-data cell, where water can leave the grid."""
    valid = np.asarray(valid, dtype=bool)
    edge = np.zeros_like(valid)
    edge[0, :] = edge[-1, :] = True
    edge[:, 0] = edge[:, -1] = True
    touch = np.zeros_like(valid)
    for k in range(8):
        touch |= ~_shift(valid, D8_DR[k], D8_DC[k], False)
    return valid & (edge | touch)


def fill_depressions(z: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """Fill every depression so that each valid cell drains to the edge of the valid area, by
    morphological reconstruction by erosion (Soille 2004)."""
    from skimage.morphology import reconstruction
    valid = np.asarray(valid, dtype=bool)
    zmin = float(np.nanmin(z[valid]))
    low = zmin - 10.0
    mask = np.where(valid, z, low).astype('float64')
    seed = np.where(valid, float(np.nanmax(z[valid])) + 10.0, low)
    out = outlet_cells(valid)
    seed[out] = mask[out]
    filled = reconstruction(seed, mask, method='erosion')
    return np.where(valid, filled, np.nan).astype('float32')


def burn_streams(z: np.ndarray, streams: np.ndarray, depth_m: float = 5.0) -> np.ndarray:
    """Lower mapped channel cells by ``depth_m`` so that D8 follows them."""
    return np.where(np.asarray(streams, dtype=bool), z - depth_m, z)


def d8_receivers(zf: np.ndarray, valid: np.ndarray, cell: float) -> tuple[np.ndarray, int, int]:
    """Steepest-descent (D8) direction of each cell (0 to 7, -1 for outlets), with flats routed
    to their nearest drained neighbour. Returns directions, flat-routing passes and the number of
    cells left without a direction."""
    valid = np.asarray(valid, dtype=bool)
    best = np.zeros(zf.shape, dtype='float32')
    rdir = np.full(zf.shape, -1, dtype=np.int8)
    zz = np.where(valid, zf, np.inf).astype('float32')
    for k in range(8):
        zn = _shift(zz, D8_DR[k], D8_DC[k], np.inf)
        drop = (zz - zn) / np.float32(D8_LEN[k] * cell)
        better = np.isfinite(zn) & (drop > best)
        best[better] = drop[better]
        rdir[better] = k
    out = outlet_cells(valid)
    flat = valid & (rdir < 0) & ~out
    resolved = valid & ~flat
    nr, nc = zf.shape
    fr, fc = np.nonzero(flat)
    it = 0
    while fr.size:
        it += 1
        done = np.zeros(fr.size, dtype=bool)
        for k in range(8):
            rr, cc = fr + D8_DR[k], fc + D8_DC[k]
            ok = (~done) & (rr >= 0) & (rr < nr) & (cc >= 0) & (cc < nc)
            idx = np.flatnonzero(ok)
            if idx.size == 0:
                continue
            r2, c2 = rr[idx], cc[idx]
            hit = resolved[r2, c2] & (zf[r2, c2] <= zf[fr[idx], fc[idx]] + 1e-6)
            sel = idx[hit]
            rdir[fr[sel], fc[sel]] = k
            done[sel] = True
        if not done.any():
            break
        resolved[fr[done], fc[done]] = True
        fr, fc = fr[~done], fc[~done]
    return rdir, it, int(fr.size)


def compact_receivers(rdir: np.ndarray, valid: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Flatten the valid cells into a compact index. Returns the flat grid index of each valid
    cell, the compact index of its receiver (-1 = none) and the step length in cell units."""
    nr, nc = rdir.shape
    vid = np.flatnonzero(np.asarray(valid, dtype=bool).ravel())
    full2c = np.full(nr * nc, -1, dtype=np.int64)
    full2c[vid] = np.arange(vid.size)
    r, c = np.divmod(vid, nc)
    d = rdir.ravel()[vid].astype(np.int64)
    has = d >= 0
    rr = np.where(has, r + D8_DR[np.clip(d, 0, 7)], -1)
    cc = np.where(has, c + D8_DC[np.clip(d, 0, 7)], -1)
    inside = has & (rr >= 0) & (rr < nr) & (cc >= 0) & (cc < nc)
    recv = np.full(vid.size, -1, dtype=np.int64)
    recv[inside] = full2c[rr[inside] * nc + cc[inside]]
    steplen = np.where(has, D8_LEN[np.clip(d, 0, 7)], 0.0)
    return vid, recv, steplen


def flow_accumulation(recv: np.ndarray, weights: np.ndarray | None = None) -> tuple[np.ndarray, int]:
    """Sum of ``weights`` (default 1, the number of cells) over each cell and everything
    upstream of it, processed by topological fronts. Returns the sums and the number of fronts."""
    n = recv.size
    has = recv >= 0
    indeg = np.bincount(recv[has], minlength=n).astype(np.int64)
    acc = np.ones(n, dtype='float64') if weights is None else np.asarray(weights, dtype='float64').copy()
    front = np.flatnonzero(indeg == 0)
    nfront = 0
    while front.size:
        nfront += 1
        f = front[recv[front] >= 0]
        r = recv[f]
        np.add.at(acc, r, acc[f])
        np.subtract.at(indeg, r, 1)
        cand = np.unique(r)
        front = cand[indeg[cand] == 0]
    return acc, nfront


def pointer_jump(recv: np.ndarray, cost: np.ndarray, terminal: np.ndarray,
                 max_iter: int = 64) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Sum ``cost`` along each D8 path until it reaches a terminal cell, by pointer jumping.

    Each pass doubles the path length covered, so about log2(longest path) passes are needed.
    Returns the summed cost, the index of the cell where each path ends, whether that cell is a
    terminal, and the number of passes.
    """
    terminal = np.asarray(terminal, dtype=bool)
    n = recv.size
    R = np.where(terminal | (recv < 0), np.arange(n), recv)
    T = np.where(terminal, 0.0, cost).astype('float64')
    stuck = (~terminal) & (recv < 0)
    T[stuck] = 0.0
    passes = 0
    for passes in range(1, max_iter + 1):
        RR = R[R]
        if np.array_equal(RR, R):
            break
        T = T + T[R]
        R = RR
    return T, R, terminal[R], passes


def horn_tan_slope(z: np.ndarray, valid: np.ndarray, cell: float) -> np.ndarray:
    """tan(slope) by Horn (1981); a missing neighbour takes the centre value."""
    zp = np.pad(np.where(valid, z, np.nan), 1, mode='constant', constant_values=np.nan)
    e = zp[1:-1, 1:-1]
    nb = {}
    for key, (r, c) in {'a': (0, 0), 'b': (0, 1), 'c': (0, 2), 'd': (1, 0), 'f': (1, 2),
                        'g': (2, 0), 'h': (2, 1), 'i': (2, 2)}.items():
        v = zp[r:r + z.shape[0], c:c + z.shape[1]]
        nb[key] = np.where(np.isnan(v), e, v)
    dzdx = ((nb['c'] + 2 * nb['f'] + nb['i']) - (nb['a'] + 2 * nb['d'] + nb['g'])) / (8 * cell)
    dzdy = ((nb['g'] + 2 * nb['h'] + nb['i']) - (nb['a'] + 2 * nb['b'] + nb['c'])) / (8 * cell)
    return np.hypot(dzdx, dzdy).astype('float32')


def velocity_coefficient(landcover: np.ndarray, table: Mapping[int, float] = K_NLCD,
                         default: float = K_DEFAULT) -> np.ndarray:
    """Upland-method coefficient k for each cell from its NLCD class."""
    lc = np.asarray(landcover)
    k = np.full(lc.shape, default, dtype='float32')
    for code, kv in table.items():
        k[lc == code] = kv
    return k


def flow_velocity(tan_slope: np.ndarray, k: np.ndarray, area_km2: np.ndarray,
                  channel: np.ndarray) -> np.ndarray:
    """Velocity (m/s) of each cell.

    Hillslope cells: V = k S^0.5 with S in per cent, bounded to 0.01 to 2 m/s. Channel cells:
    proportional to S^0.5 A^0.5, scaled so that the mean over channel cells is 1 m/s and bounded
    to 0.3 to 3 m/s.
    """
    channel = np.asarray(channel, dtype=bool)
    s_pct = np.maximum(np.asarray(tan_slope) * 100.0, S_MIN_PCT)
    v_hill = np.clip(k * np.sqrt(s_pct), V_HILL_MIN, V_HILL_MAX)
    sa = np.sqrt(s_pct / 100.0) * np.sqrt(area_km2)
    v_ch = np.clip(V_CH_MEAN * sa / sa[channel].mean(), V_CH_MIN, V_CH_MAX) if channel.any() else v_hill
    return np.where(channel, v_ch, v_hill).astype('float32')


def step_travel_time(recv: np.ndarray, steplen: np.ndarray, velocity: np.ndarray, cell: float) -> np.ndarray:
    """Seconds to cross each D8 step, using the mean of the slowness of the cell and its receiver."""
    L = steplen * cell
    vr = np.where(recv >= 0, velocity[np.maximum(recv, 0)], velocity)
    with np.errstate(divide='ignore'):
        return np.where(recv >= 0, 0.5 * L * (1.0 / velocity + 1.0 / vr), 0.0)


def height_above_nearest_drainage(z: np.ndarray, end: np.ndarray, reached: np.ndarray) -> np.ndarray:
    """HAND: elevation above the river cell where each flow path ends (Renno et al. 2008)."""
    return np.where(reached, np.maximum(z - z[end], 0.0), np.nan).astype('float32')


def isochrone_band(hours: np.ndarray, breaks=ISO_BREAKS_H) -> np.ndarray:
    """Flow-time band 1 (0 to 0.5 h) to 5 (more than 4 h); 0 where the time is missing."""
    h = np.asarray(hours, dtype='float64')
    b = (np.digitize(h, breaks) + 1).astype('uint8')
    b[~np.isfinite(h)] = 0
    return b


def topographic_wetness_index(acc_cells: np.ndarray, tan_slope: np.ndarray, cell: float) -> np.ndarray:
    """TWI = ln(a / tan beta), a = specific catchment area (Beven and Kirkby 1979)."""
    a_spec = np.asarray(acc_cells) * cell
    return np.log(a_spec / np.maximum(tan_slope, 0.001)).astype('float32')
