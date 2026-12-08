import numpy as np
import pytest

from guadalupe_flood import hydrology as hy


def plane(nr=6, nc=8, gx=0.0, gy=1.0, cell=30.0):
    """Surface falling towards the south (increasing row) by gy metres per cell."""
    r, c = np.mgrid[0:nr, 0:nc]
    return (100.0 - gy * r - gx * c).astype('float64')


def test_horn_slope_of_a_plane():
    z = plane(gy=3.0)
    valid = np.ones(z.shape, bool)
    t = hy.horn_tan_slope(z, valid, cell=30.0)
    assert np.allclose(t[1:-1, 1:-1], 3.0 / 30.0, atol=1e-6)


def test_fill_removes_a_pit_and_keeps_the_rest():
    z = plane()
    z[2, 3] = 80.0
    valid = np.ones(z.shape, bool)
    f = hy.fill_depressions(z, valid)
    assert f[2, 3] >= min(z[1, 3], z[3, 3]) - 1e-6
    mask = np.ones(z.shape, bool); mask[2, 3] = False
    assert np.allclose(f[mask], z[mask])


def test_d8_on_a_plane_points_downhill():
    z = plane()
    valid = np.ones(z.shape, bool)
    rdir, _, left = hy.d8_receivers(z, valid, 30.0)
    assert left == 0
    # interior cells drain south (direction 2)
    assert np.all(rdir[:-1, 1:-1] == 2)


def test_accumulation_and_pointer_jump_on_a_line():
    # five cells in a row draining to the last one
    recv = np.array([1, 2, 3, 4, -1])
    acc, _ = hy.flow_accumulation(recv)
    assert acc.tolist() == [1, 2, 3, 4, 5]
    terminal = np.array([False, False, False, False, True])
    cost = np.full(5, 10.0)
    T, end, reached, _ = hy.pointer_jump(recv, cost, terminal)
    assert T.tolist() == [40, 30, 20, 10, 0]
    assert end.tolist() == [4] * 5 and reached.all()


def test_paths_that_leave_the_grid_are_not_reached():
    recv = np.array([1, -1, 3, -1])
    terminal = np.array([False, False, False, True])
    T, end, reached, _ = hy.pointer_jump(recv, np.ones(4), terminal)
    assert reached.tolist() == [False, False, True, True]


def test_full_routing_gives_hand_and_travel_time():
    z = plane(nr=5, nc=3, gy=2.0)
    valid = np.ones(z.shape, bool)
    rdir, _, _ = hy.d8_receivers(z, valid, 30.0)
    vid, recv, steplen = hy.compact_receivers(rdir, valid)
    acc, _ = hy.flow_accumulation(recv)
    river = np.zeros(vid.size, bool)
    river[vid // 3 == 4] = True                 # bottom row is the river
    vel = np.full(vid.size, 1.0, dtype='float32')
    cost = hy.step_travel_time(recv, steplen, vel, 30.0)
    T, end, reached, _ = hy.pointer_jump(recv, cost, river)
    hand = hy.height_above_nearest_drainage(z.ravel()[vid], end, reached)
    top_middle = 1                               # row 0, column 1
    assert reached.all()
    assert hand[top_middle] == pytest.approx(8.0)
    assert T[top_middle] == pytest.approx(4 * 30.0)
    assert hy.isochrone_band(np.array([0.2, 0.7, 1.5, 3.0, 9.0, np.nan])).tolist() == [1, 2, 3, 4, 5, 0]


def test_velocity_bounds_and_channel_mean():
    tanb = np.array([0.0, 0.05, 0.3, 0.02, 0.02])
    k = hy.velocity_coefficient(np.array([41, 21, 24, 82, 82]))
    channel = np.array([False, False, False, True, True])
    v = hy.flow_velocity(tanb, k, np.array([0.01, 0.01, 0.01, 5.0, 20.0]), channel)
    assert v[0] == pytest.approx(max(0.076 * np.sqrt(0.1), 0.01))
    assert v[2] <= 2.0
    assert v[channel].mean() == pytest.approx(1.0, rel=1e-6)


def test_twi_increases_with_area():
    t = hy.topographic_wetness_index(np.array([1, 10, 100]), np.full(3, 0.05), 30.0)
    assert np.all(np.diff(t) > 0)
