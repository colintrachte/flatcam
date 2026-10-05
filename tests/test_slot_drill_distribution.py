import pytest
import math
from shapely import Point
from appPlugins.ToolDrilling import ToolDrilling


def test_slot_drill_uniform_distribution():
    # Slot of length 10.0 (from 0,0 to 10,0)
    slot = (Point(0, 0), Point(10, 0))
    overlap = 3.0  # overlap step <= 3.0

    # With add_last_pt=True
    drills = ToolDrilling.process_slot_as_drills(slot, overlap=overlap, add_last_pt=True)

    # ceil(10 / 3) = 4 steps => 5 points total (0, 2.5, 5.0, 7.5, 10.0)
    assert len(drills) == 5
    expected_x = [0.0, 2.5, 5.0, 7.5, 10.0]
    for pt, exp in zip(drills, expected_x):
        assert math.isclose(pt.x, exp, abs_tol=1e-6)
        assert math.isclose(pt.y, 0.0, abs_tol=1e-6)

    # Check that all step intervals are identical
    distances = [drills[i].distance(drills[i + 1]) for i in range(len(drills) - 1)]
    assert all(math.isclose(d, 2.5, abs_tol=1e-6) for d in distances)


def test_slot_drill_degenerate_slot():
    # Zero-length slot should return single point without crash (Issue #619 non-regression)
    slot = (Point(5, 5), Point(5, 5))
    drills = ToolDrilling.process_slot_as_drills(slot, overlap=1.0, add_last_pt=True)
    assert len(drills) == 1
    assert drills[0].x == 5
    assert drills[0].y == 5
