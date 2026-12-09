"""The keyboards: the blocks, the pocket in the case, and the fit gauge (T420)."""

import pytest
from build123d import Box, Circle, Pos, Rot, Vector

from rethink_case import sources
from rethink_case.checks import fits, problems
from rethink_case.clearance import BOARD, Gaps, grow
from rethink_case.keyboard import Prism
from rethink_case.keyboards.t420 import POSTS, WIDTH, t420

PROTOTYPE = sources.FUSION_DIR / "T420.step"  # gitignored: the tests that compare with it skip without it


@pytest.fixture(scope="module")
def kb():
    return t420()


@pytest.fixture(scope="module")
def pocket(kb):
    return kb.keepout()


@pytest.fixture(scope="module")
def gauge(kb):
    return kb.fit_gauge()


def inside(room, *points) -> bool:
    return all(room.is_inside(Vector(*p)) for p in points)


def outside(room, *points) -> bool:
    return not any(room.is_inside(Vector(*p)) for p in points)


def along_y(shape, x, z, y0, y1):
    """Where a thin probe along Y from y0 to y1, at (x, z), runs through the shape: (min y, max y)."""
    bb = (shape & Pos(x, (y0 + y1) / 2, z) * Box(0.1, y1 - y0, 0.1)).bounding_box()
    return bb.min.Y, bb.max.Y


# --- the pieces
@pytest.mark.parametrize("points", [((0, 0), (10, 0), (10, 5)), ((0, 0), (10, 5), (10, 0))])
def test_prism_face_points_up_either_way_round(points):
    face = Prism("p", points, 0, 1).face()
    assert face.normal_at().Z == pytest.approx(1)


def test_grow_keeps_a_circle_round(tmp_cache):
    """offset() splits a circle in two edges, which solidsweep can't cut: grow makes a fresh one."""
    post = Pos(3, 4) * Circle(2).faces()[0]
    grown = grow(post, BOARD.gaps())
    assert len(grown.edges()) == 1 and grown.edges()[0].radius == pytest.approx(2.15)
    lopsided = grow(post, Gaps(0.15, 0.3, 0.15, 0.15, 0, 0))  # 0.15 more to the right: swept
    bb = lopsided.bounding_box()
    assert (bb.min.X, bb.max.X) == pytest.approx((3 - 2.15, 3 + 2.3)) and lopsided.area > grown.area


# --- the T420
def test_t420_body(kb):
    body = kb.body()
    assert body.is_valid and len(body.solids()) == 1
    bb = body.bounding_box()
    assert (bb.min.X, bb.max.X) == pytest.approx((-WIDTH / 2, WIDTH / 2))
    assert (bb.min.Y, bb.max.Y) == pytest.approx((-146.3, 1.6))  # the middle front tab .. the rear tab
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-3.0, 7.1))  # under the plate (TrackPoint, posts) .. the keys


@pytest.mark.skipif(not PROTOTYPE.exists(), reason="the Fusion prototype's T420 model isn't here (gitignored)")
def test_t420_matches_the_prototype(kb):
    model = Pos(-WIDTH / 2, 0, 2.1) * Rot(X=90) * sources.read_step(PROTOTYPE)[0].shape
    proto, body = model.solids()[0], kb.body()
    assert (proto - body).volume < 0.1  # ours holds all of it (0.04: rounding in the STEP)...
    assert (body - proto).volume < 250  # ...and a bit more: the slot under the top bar is filled on purpose


def test_t420_pocket(kb, pocket):
    assert pocket.is_valid and not problems(pocket)
    body = kb.body()
    assert (body - pocket).volume < 1e-6  # where it sits
    assert (Pos(0, 1.5, 0) * body - pocket).volume < 1e-6  # slid back: the tabs out from under the lip
    assert (Pos(0, 1.5, 15) * body - pocket).volume < 1e-6  # lifted out
    bb = pocket.bounding_box()
    assert (bb.min.X, bb.max.X) == pytest.approx((-WIDTH / 2 - 0.15, WIDTH / 2 + 0.15))
    assert (bb.min.Y, bb.max.Y) == pytest.approx((-146.3 - 0.15, 1.6 + 1.5 + 0.15))
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-3.0 - 0.05, 7.1 + 0.1 + 15))


def test_t420_pocket_is_open_over_the_rim_with_a_lip_over_the_tabs(pocket):
    left = -WIDTH / 2
    assert inside(pocket, (left + 0.5, -60, 5), (0, -124.6 + 0.5, 5))  # over the left rim, over the front rim
    tab = (left + 23, -125.5)  # the front tab at x 19..27 from the left edge, 1.3 deep
    assert inside(pocket, (*tab, 2.0))  # the tab itself
    assert outside(pocket, (*tab, 3.0))  # the lip over it


def test_t420_fit_gauge(kb, pocket, gauge):
    assert gauge.is_valid and not problems(gauge) and len(gauge.solids()) == 1
    assert fits(gauge, Pos(), two_materials=True)[0]
    assert (gauge & kb.body()).volume < 1e-6 and (gauge & pocket).volume < 1e-6
    bottom = gauge.bounding_box().min.Z
    for x, y in POSTS:
        assert outside(gauge, (x, y, bottom + 0.6))  # the screw hole
        assert inside(gauge, (x + 3, y, bottom + 0.6))  # the island around it


def test_t420_fit_gauge_wall_is_as_thick_at_the_rear(gauge):
    """The slide back makes the pocket 1.5 longer at the rear: the wall moves back with it."""
    x, z = 100, 3.0  # right of the top bar and the rear tab; at the rear strip's height, over the ledge
    rear = along_y(gauge, x, z, -5, 10)
    assert rear == pytest.approx((0 + 0.15 + 1.5, 0 + 0.15 + 1.5 + 2.4))  # the rear edge, gap, slide; the wall
    front = along_y(gauge, x, z, -140, -125)
    assert front == pytest.approx((-131.6 - 0.15 - 2.4, -131.6 - 0.15))
