"""The keyboards: the blocks, the pocket in the case, the fit gauge and the way in (T420)."""

import math
from dataclasses import replace

import pytest
from build123d import Box, Circle, Pos, Vector

from rethink_case import cache
from rethink_case.checks import fits, problems
from rethink_case.clearance import BOARD, Gaps, grow
from rethink_case.keyboard import Filleted, Keyboard, KeyboardSpec, Post, Prism, box
from rethink_case.keyboards.t420_keyboard import BACK, HIDE, OPEN, POSTS, SIDE_FIT, T420, TAB_ROOM, TILT, WIDTH, prototype, t420
from rethink_case.parts.screws import M2X5

LEFT = -WIDTH / 2  # the plate's left edge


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


def along(shape, x, z, y0, y1):
    """Where a thin probe along Y from y0 to y1, at (x, z), runs through the shape: (min y, max y)."""
    bb = (shape & Pos(x, (y0 + y1) / 2, z) * Box(0.1, y1 - y0, 0.1)).bounding_box()
    return bb.min.Y, bb.max.Y


def lowest(shape, x, y, z0, z1):
    """The lowest point of the shape on a thin vertical probe at (x, y) from z0 to z1."""
    return (shape & Pos(x, y, (z0 + z1) / 2) * Box(0.1, 0.1, z1 - z0)).bounding_box().min.Z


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
    nearly = grow(post, Gaps(0.15, 0.15, 0.1395, 0.1448, 0, 0))  # closer than GAP_TOLERANCE: all 0.15, no sweep
    assert len(nearly.edges()) == 1 and nearly.edges()[0].radius == pytest.approx(2.15)


def test_spec_is_checked():
    a = box("a", 0, 0, 1, 1, 0, 1)
    with pytest.raises(ValueError, match="one name"):
        Keyboard(KeyboardSpec("k", (a, a), lip_top=1))
    with pytest.raises(ValueError, match="connector"):
        Keyboard(KeyboardSpec("k", (a,), lip_top=1, connector="b"))
    with pytest.raises(ValueError, match="posts"):
        Keyboard(KeyboardSpec("k", (a,), lip_top=1, screws=("a",), screw=M2X5))  # a box isn't a post
    with pytest.raises(ValueError, match="which one"):
        Keyboard(KeyboardSpec("k", (a, Post("p", 0, 0, 4, -3, 0)), lip_top=1, screws=("p",)))


def test_screw_and_its_negative():
    screw, hole = M2X5.body(), M2X5.negative(depth=M2X5.under)
    # the hole holds the screw, all but the one layer over the head's pocket (user, Dec 23, 2026: it prints as a closed
    # ceiling, the screw breaks through it): a disc of the shank's size, `skin` thick, right over the head
    skin = screw - hole
    assert M2X5.skin == 0.2 and skin.volume == pytest.approx(math.pi * 1.0**2 * M2X5.skin, rel=0.01)
    assert (skin.bounding_box().min.Z, skin.bounding_box().max.Z) == pytest.approx((0.0, M2X5.skin), abs=1e-6)
    bb = hole.bounding_box()
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-1.75, 5.0))  # the head 1.6 + 0.15 into the underside; the tip


# --- the T420: the keyboard
def test_t420_body(kb):
    body = kb.body()
    assert body.is_valid and len(body.solids()) == 1
    bb = body.bounding_box()
    fit = WIDTH / 2 - SIDE_FIT  # drawn that much narrower: the pocket as wide as the prototype's (user, Dec 23, 2026)
    assert (bb.min.X, bb.max.X) == pytest.approx((-fit, fit))
    assert (bb.min.Y, bb.max.Y) == pytest.approx((-146.3, 1.6))  # the middle front tab .. the rear tab
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-3.0, 7.1))  # under the plate (pointing stick, posts) .. the keys
    assert outside(body, (-52, 0.4, 4.6)) and inside(body, (-52, 0.4, 6.0))  # the slot under the top bar's overhang


def test_t420_matches_the_prototype(kb):
    proto = prototype()
    if "keyboard" not in proto:
        pytest.skip("the Fusion prototype's T420 model isn't here (gitignored)")
    # the prototype's corners are sharp: the model without its rounded front corners (user, Dec 18: the keyboard has
    # them), and those rounds as big as their radii make them ((1 - pi/4) r^2 a corner, all the block's height)
    sharp = replace(T420, blocks=tuple(Prism(b.name, b.points, b.z0, b.z1) if isinstance(b, Filleted) else b for b in T420.blocks))
    body = Keyboard(sharp).body()
    # it is narrower at the left and right edges only: SIDE_FIT there; 0.04 each way else: rounding in the STEP
    inner = Pos(0, -60, 0) * Box(WIDTH - 2 * SIDE_FIT, 400, 100)
    assert ((proto["keyboard"] & inner) - body).volume < 0.1
    assert (body - proto["keyboard"]).volume < 0.1
    rounds = sum((1.0 - math.pi / 4.0) * r * r * (b.z1 - b.z0) for b in T420.blocks if isinstance(b, Filleted) for r in b.radii)
    assert rounds > 0.0
    assert (body - kb.body()).volume + (kb.body() - body).volume == pytest.approx(rounds, rel=0.02)


def test_t420_mezzanine_datum(kb):
    """Under the connector, facing down: the adapter board's top face goes there (the prototype's place)."""
    datum = kb.datums["mezzanine"]
    assert tuple(datum.position) == pytest.approx(((161.93 + 164.47) / 2 + LEFT, (-105.17 - 92.42) / 2, -3.0))
    assert tuple(datum.z_axis.direction) == pytest.approx((0, 0, -1))


# --- the T420: the pocket
def test_t420_pocket(kb, pocket):
    assert pocket.is_valid and not problems(pocket)
    body = kb.body()
    assert (body - pocket).volume < 1e-6  # where it sits
    assert (kb.placed(T420.removal[:1]) - pocket).volume < 1e-6  # pushed back: the tabs out from under the lip
    # the front lifted: pushed back into 0.1 of the rear gap's 0.15 the tabs pass the lips all the way up (user, Dec 23, 2026: BACK 1.3)
    slide, turn = T420.removal
    for angle in (1.0, 2.0, 3.0, 4.0, TILT):
        assert (Pos(0, 0.1, 0) * kb.placed([slide, replace(turn, angle=angle)]) - pocket).volume < 1e-6, angle
    bb = pocket.bounding_box()
    assert (bb.min.X, bb.max.X) == pytest.approx((-WIDTH / 2, WIDTH / 2))  # as the prototype's: no gap at the sides
    assert (bb.min.Y, bb.max.Y) == pytest.approx((-146.3 - 0.15 - TAB_ROOM, 1.6 + BACK + 0.15))
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-3.0 - 0.05, OPEN + 0.3))


def test_t420_pocket_is_open_over_the_rim_with_a_lip_over_the_tabs(pocket):
    assert inside(pocket, (LEFT + 0.5, -60, 5), (0, -145.0 + 0.5, 5), (0, -60, 20))  # left rim, front rim, over the keys
    assert outside(pocket, (-95, -124.6 + HIDE - 0.05, 3.4)) and inside(pocket, (-95, -124.6 + HIDE + 0.05, 3.4))  # the lip over the plate's front edge
    tab = (LEFT + 23, -125.5)  # the front tab at x 19..27 from the left edge, 1.3 deep
    assert inside(pocket, (*tab, 2.0))  # the tab itself
    assert outside(pocket, (*tab, 3.0))  # the lip over it: from 2.3 + 0.3


def test_t420_cable_room(pocket):
    assert inside(pocket, (133.85 + LEFT, -50, -0.5))  # under the plate, around the pointing stick
    assert inside(pocket, (120 + LEFT, -5, 1.5), (120 + LEFT, -0.1, 1.5))  # the bracket under the rear strip


def test_t420_cables_measured():
    """The user's measurements (Dec 17), with a margin of 1.0 round (the thicknesses have theirs, Dec 18). The
    bracket 42.5 wide with its ears (5 wide, 10.5 deep from the rear tab's edge), its body 7 deeper, 1.1 thick; the
    cables 0.5, sloping up the step from the plate's rear edge to the bracket's front: stairs whose floors stay
    under the slope."""
    from rethink_case.keyboards.t420_keyboard import CABLE, SLOPE

    rooms = {r.name: r for r in T420.room}
    bracket = rooms["cables' bracket under the rear strip"]
    xs, ys = [x - LEFT for x, _ in bracket.points], [y for _, y in bracket.points]
    assert (min(xs), max(xs), min(ys), max(ys)) == pytest.approx((98.0, 142.5, 1.6 - 10.5 - 7.0 - 1.0, 1.6))
    assert (bracket.z0, bracket.z1) == pytest.approx((2.1 - 1.1, 2.1))
    assert rooms["cables under the plate"].z0 == pytest.approx(-0.5)
    stairs = [r for name, r in rooms.items() if name.startswith("cables up the step")]
    assert len(stairs) >= 2
    y0, y1 = SLOPE
    for s in stairs:
        a, b = min(y for _, y in s.points), max(y for _, y in s.points)
        for y in (a, (a + b) / 2, b):  # the cables' underside there, the slope's: never under the floor
            f = min(max((y - y0) / (y1 - y0), 0.0), 1.0)
            assert s.z0 <= -CABLE + f * 2.1 + 1e-6, (s.name, y)
    assert min(min(y for _, y in s.points) for s in stairs) == pytest.approx(y0 - 1.0)
    assert max(max(y for _, y in s.points) for s in stairs) == pytest.approx(y1 + 1.0)


# --- the T420: the fit gauge and the way in
def test_t420_fit_gauge(kb, pocket, gauge):
    assert gauge.is_valid and not problems(gauge) and len(gauge.solids()) == 1
    assert fits(gauge, Pos(), two_materials=True)[0]
    assert gauge.bounding_box().max.Z == pytest.approx(T420.lip_top)
    assert (gauge & kb.body()).volume < 1e-6 and (gauge & pocket).volume < 1e-6
    bottom = gauge.bounding_box().min.Z
    for x, y in POSTS:
        assert outside(gauge, (x, y, bottom + 0.6))  # the screw hole
        assert inside(gauge, (x + 3, y, bottom + 0.6))  # the island around it


def test_t420_fit_gauge_wall_is_as_thick_at_the_rear(gauge):
    """The slide back makes the pocket BACK longer at the rear: the wall moves back with it."""
    x, z = 100, 3.0  # right of the top bar and the rear tab; at the rear strip's height, over the ledge
    rear = along(gauge, x, z, -5, 10)
    assert rear == pytest.approx((0 + 0.15 + BACK, 0 + 0.15 + BACK + 2.4))  # the rear edge, gap, slide; the wall
    front = along(gauge, x, 1.0, -140, -125)  # under the front lip
    assert front == pytest.approx((-131.6 - 0.15 - 2.4, -131.6 - 0.15))


def test_t420_fit_gauge_has_the_case_lips(gauge):
    """As the prototype case: a lip over the rear strip (right of the top bar) and a tongue under the top bar."""
    assert inside(gauge, (100, -0.5, 5.0)) and outside(gauge, (100, -0.5, 3.0))  # the rear lip over the strip
    back, front = lowest(gauge, 100, 1.0, 3.0, 6.0), lowest(gauge, 100, -1.2, 3.0, 6.0)  # its underside
    assert 3.6 + 0.3 < back < front < 3.6 + 0.3 + 0.5  # the gap over the strip, and a lead-in: the front lifts
    assert inside(gauge, (-52, 2.5, 4.7))  # the tongue, behind the slot
    assert outside(gauge, (-52, 1.7, 5.5))  # 0.2 over it under the top bar's overhang, as the prototype


def test_t420_screws(kb, gauge):
    """An M2 x 5 from below into each post, 3 deep (the user tested it): the head's bearing face 2 under the
    post (the boss; the prototype's: 2 deep, a 3 mm boss)."""
    screws, screw_skin = kb.screws(), M2X5.skin
    for (x, y), screw in zip(POSTS, screws):
        bb = screw.bounding_box()
        assert (bb.center().X, bb.center().Y) == pytest.approx((x, y))
        assert (bb.min.Z, bb.max.Z) == pytest.approx((-3.0 - 2.0 - 1.6, -3.0 + 3.0))  # head .. tip, 3 into the post
        common = screw & gauge
        assert (common.volume if common else 0) == pytest.approx(math.pi * screw_skin, rel=0.01)  # the layer it breaks through
        assert inside(gauge, (x + 2, y, -4.5)) and outside(gauge, (x, y, -4.5))  # the boss and its hole
        assert outside(gauge, (x + 2.2, y, -6.0))  # the head's pocket, Ø5
    assert gauge.bounding_box().min.Z == pytest.approx(-3.0 - 2.0 - 1.75)  # the heads sink 0.15 into the underside


def test_t420_goes_in_along_its_plane(kb, gauge):
    """Before the swept part of the way in (front down, forward), the keyboard comes in tilted in its own
    plane from 30 mm out, clear of the lips, the tongue and the bosses: no need to sweep that part."""
    a = math.radians(TILT)
    path = cache.solid_sweep(kb.placed(), (0, -30 * math.cos(a), 30 * math.sin(a)))
    hit = path & gauge
    assert (hit.volume if hit else 0) < 1e-6
