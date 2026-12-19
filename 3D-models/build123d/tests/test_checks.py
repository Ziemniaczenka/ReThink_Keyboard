from math import pi

import pytest
from build123d import Box, Cylinder, Location, Pos, Rot

from rethink_case.checks import fits, gap, overhangs, overlaps, problems
from rethink_case.frames import Frames


def test_valid_box():
    assert problems(Box(10, 10, 10)) == []


def test_overlaps():
    a, b, far = Box(10, 10, 10), Pos(5, 0, 0) * Box(10, 10, 10), Pos(50, 0, 0) * Box(10, 10, 10)
    inside = Box(2, 2, 2)  # its bounding box lies inside a's: still found
    found = overlaps({"a": a, "b": b, "far": far, "inside": inside})
    assert found[("a", "b")] == pytest.approx(500)
    assert found[("a", "inside")] == pytest.approx(8)
    assert ("a", "far") not in found
    assert overlaps({"a": a}, {"far": far}) == {}


def test_gap():
    assert gap(Box(10, 10, 10), Pos(15, 0, 0) * Box(10, 10, 10)) == pytest.approx(5)
    assert gap(Box(10, 10, 10), Pos(5, 0, 0) * Box(10, 10, 10)) == pytest.approx(0)


def test_overhang_of_a_hole_across_the_print():
    """A block with a hole along X, printed flat: the hole's top quarter (±45° around the top) needs support."""
    r, length = 2.0, 20.0
    block = Pos(0, 0, 10) * Box(length, 20, 20) - Pos(0, 0, 10) * Rot(Y=90) * Cylinder(r, length)
    found = overhangs(block, up=(0, 0, 1), limit=45, tolerance=0.01)
    assert len(found) == 1  # the block's bottom stands on the bed
    assert found[0].area == pytest.approx(r * pi / 2 * length, rel=0.02)
    assert found[0].worst == pytest.approx(90, abs=3)  # on the mesh: the top facets lean a little less
    assert found[0].center.Z > 10 + r * 0.8


def test_overhang_of_a_ledge_depends_on_up():
    """A block (y -10..10, z 0..12) with a shelf sticking out at the back (y 10..20, z 8..12)."""
    ledge = Pos(0, 0, 6) * Box(20, 20, 12) + Pos(0, 15, 10) * Box(20, 10, 4)
    found = overhangs(ledge, up=(0, 0, 1))
    assert sum(o.area for o in found) == pytest.approx(20 * 10, rel=0.01)  # the shelf's underside
    # up = -Y: the shelf's underside is a wall now
    assert all(o.face.normal_at().Z > -0.5 for o in overhangs(ledge, up=(0, -1, 0)))


def test_fits_the_h2d():
    case_t420 = Box(294, 170, 14)
    ok, size = fits(case_t420, Frames().kb_to_print)
    assert ok and size.X == pytest.approx(294)
    with_numpad = Box(370, 170, 14)  # wider than 325: doesn't fit flat
    assert not fits(with_numpad, Frames().kb_to_print)[0]
    assert not fits(with_numpad, Frames(print_angle=90).kb_to_print)[0]  # standing it's still 370 long
    # turned a quarter about Z: 322 long fits along the 325 axis only
    assert fits(Box(40, 322, 5), Location())[0]
    # two materials: 300 x 320
    assert fits(Box(310, 310, 5), Location())[0]
    assert not fits(Box(310, 310, 5), Location(), two_materials=True)[0]
    assert fits(Box(310, 40, 5), Location(), two_materials=True)[0]  # turned a quarter


def test_same():
    """User, Dec 11: a part that doesn't change between angles is exported once."""
    from rethink_case.checks import same

    a = Box(10, 10, 10)
    assert same(a, Box(10, 10, 10))
    assert not same(a, Pos(0.01, 0, 0) * Box(10, 10, 10))  # moved
    assert not same(a, Box(10, 10, 10.01))  # bigger
    assert not same(a, Box(10, 10, 10) - Pos(0, 0, 5) * Box(1, 1, 1))  # a notch: the box isn't


def test_small_faces_finds_a_jog():
    """Two cuts whose walls are 0.1 apart leave a face 0.1 wide between them (user, Dec 18: such jogs in the case):
    small_faces finds it and only it."""
    from build123d import Box, Pos

    from rethink_case.checks import small_faces

    body = Box(20, 20, 10) - Pos(-5, 5, 5) * Box(10, 10, 10) - Pos(5, 5.1, 5) * Box(10, 10, 10)
    found = small_faces(body)
    assert len(found) == 1
    face, area, width = found[0]
    assert area == pytest.approx(0.5) and width == pytest.approx(0.1, abs=0.01)
    assert face.bounding_box().size.Y == pytest.approx(0.1)
