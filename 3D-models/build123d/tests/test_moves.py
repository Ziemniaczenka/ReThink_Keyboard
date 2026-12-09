"""The room a part needs on its way out: chains of slides and turns."""

import math

import pytest
from build123d import Align, Axis, Box, Pos

from rethink_case import cache
from rethink_case.moves import Slide, Turn, swept

CORNER = (Align.MIN, Align.MIN, Align.MIN)


def inside(part, room):
    return (part - room).volume < 1e-6


def test_no_moves_is_the_body(tmp_cache):
    box = Box(10, 10, 10)
    assert swept(box, []).volume == pytest.approx(1000)


def test_slide_then_lift(tmp_cache):
    """Back 3 mm, then up 10: an L of two sweeps, 1300 + 2000 - the 1000 they share."""
    box = Box(10, 10, 10)
    room = swept(box, [Slide((0, -3, 0)), Slide((0, 0, 10))])
    assert room.is_valid
    assert room.volume == pytest.approx(2300, rel=1e-6)
    assert inside(box, room) and inside(Pos(0, -3, 10) * box, room)


def test_turn_goes_the_right_way(tmp_cache):
    """A bar off the axis, turned +90 degrees about Z: it ends up on +Y, as build123d's rotate() puts it."""
    bar = Pos(2, 0, 0) * Box(8, 1, 1, align=CORNER)
    room = swept(bar, [Turn(Axis.Z, 90)])
    assert room.is_valid
    assert inside(bar, room) and inside(bar.rotate(Axis.Z, 90), room)
    bb = room.bounding_box()
    assert bb.min.Y == pytest.approx(0, abs=1e-3) and bb.max.Y == pytest.approx(math.hypot(10, 1), abs=1e-3)
    # every radius of the bar turns through 90 degrees more than the bar spans: a quarter annulus plus the bar
    r_min, r_max = 2, math.hypot(10, 1)
    assert room.volume == pytest.approx(math.pi / 4 * (r_max**2 - r_min**2) + 8 * 1 * 1, rel=1e-4)


def test_slide_after_turn(tmp_cache):
    """Each move starts where the last one ended."""
    bar = Pos(2, 0, 0) * Box(8, 1, 1, align=CORNER)
    room = swept(bar, [Turn(Axis.Z, 90), Slide((0, 0, 5))])
    assert inside(Pos(0, 0, 5) * bar.rotate(Axis.Z, 90), room)
    assert not inside(Pos(0, 0, 5) * bar, room)


def test_the_second_time_is_cached(tmp_cache):
    """Slides in a row are one sweep (a polyline)."""
    box = Box(10, 10, 10)
    removal = [Slide((0, -3, 0)), Slide((0, 0, 10))]
    swept(box, removal)
    assert cache.stats["misses"] == 1 and cache.stats["hits"] == 0
    swept(box, removal)
    assert cache.stats["hits"] == 1
