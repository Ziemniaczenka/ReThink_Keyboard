"""The E480: its keyboard (body, pocket, fit gauge, side hooks, inserts), the hook samples, the insert coupon, the layout."""

from dataclasses import replace

import pytest
from build123d import Box, Compound, Pos, Vector
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check

from rethink_case.checks import fits, problems
from rethink_case.keyboard import Keyboard
from rethink_case.keyboards.e480_keyboard import E480, NOTCH, SCREWS, SLIDE, TABS, TILT, WIDTH, e480
from rethink_case.moves import Turn
from rethink_case.parts.screws import M2_INSERT_3, M2_INSERT_4

LEFT = -WIDTH / 2  # the plate's left edge


@pytest.fixture(scope="module")
def kb():
    return e480()


@pytest.fixture(scope="module")
def rigid():
    """The keyboard without its flex block (the island's underside bends over the bosses)."""
    return Keyboard(replace(E480, flex=()))


@pytest.fixture(scope="module")
def pocket(kb):
    return kb.keepout()


@pytest.fixture(scope="module")
def gauge(kb):
    return kb.fit_gauge()


def inside(shape, *points) -> bool:
    return all(shape.is_inside(Vector(*p)) for p in points)


def outside(shape, *points) -> bool:
    return not any(shape.is_inside(Vector(*p)) for p in points)


def lowest(shape, x, y, z0, z1):
    """The lowest point of the shape on a thin vertical probe at (x, y) from z0 to z1."""
    return (shape & Pos(x, y, (z0 + z1) / 2) * Box(0.1, 0.1, z1 - z0)).bounding_box().min.Z


def no_self_intersection(shape) -> bool:
    """BRepAlgoAPI_Check's self-intersection part only: its small-edge part aborts on engraved text (any font, Dec 21)."""
    return BRepAlgoAPI_Check(shape.wrapped, True, False).IsValid()


def test_e480_body(kb):
    body = kb.body()
    bb = body.bounding_box()
    assert body.is_valid and len(body.solids()) == 1
    assert (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z) == pytest.approx((LEFT, -LEFT, -132.0, 0.0, -1.0, 4.5))  # the island is the front
    y = NOTCH[0]
    for x in (LEFT + 0.45, -LEFT - 0.45):  # the side notches: open at the bottom (3.5 wide), 5.6 wide over the step
        assert outside(body, (x, y + 1, 0.5), (x, y + 5, 1.8)) and inside(body, (x, y + 5, 0.5), (x, y + 1, 2.6))
    assert outside(body, (LEFT + 0.2, -114.8, 1.5)) and inside(body, (LEFT + 2.0, -114.8, 1.5))  # the front corner's round
    x, y = SCREWS[0][0] - WIDTH / 2, SCREWS[0][1]  # a recess under the island: its underside at 1.6, the island's at 1.0
    assert outside(body, (x, y, 1.3)) and inside(body, (x + 3.5, y, 1.3), (x, y, 1.8))


def test_e480_pocket_and_way_out(pocket, rigid):
    assert pocket.is_valid and not problems(pocket) and len(pocket.solids()) == 1
    assert (rigid.placed() - pocket).volume < 1e-6


def test_e480_fills_stay_clear(kb, rigid):
    """The side hooks and the corners' rounds (added after the pocket) touch the keyboard nowhere on its way out."""
    fills = Compound(kb.fills())
    slide, turn = E480.removal
    for moves in ([], [slide], [slide, Turn(turn.axis, TILT / 2)], [slide, turn]):
        common = rigid.placed(moves) & fills
        assert (common.volume if common else 0) < 1e-6


def test_e480_fit_gauge(rigid, gauge):
    assert gauge.is_valid and not problems(gauge) and len(gauge.solids()) == 1
    assert fits(gauge, Pos(), two_materials=True)[0]
    assert gauge.bounding_box().max.Z == pytest.approx(E480.lip_top)
    common = gauge & rigid.body()
    assert (common.volume if common else 0) < 1e-6


def test_e480_side_hooks(gauge):
    """In each notch: a stem from the ledge (0.8 wide), an arm over the plate's step, the step free under it."""
    y = NOTCH[0]
    for x in (LEFT + 0.4, -LEFT - 0.4):
        assert inside(gauge, (x, y + SLIDE + 0.55, 0.5), (x, y + 4.5, 1.8))  # the stem, the arm
        assert outside(gauge, (x, y + 4.5, 1.0), (x, y + 1.0, 1.0))  # the plate's step under the arm, the notch in front


def test_e480_lips(gauge):
    """The rear lip over the plate's rear edge (its underside sloped: the front comes up on the way out), the front
    lip over the tabs and the ledge."""
    assert inside(gauge, (0, -0.5, 4.2)) and outside(gauge, (0, -1.2, 4.2), (0, -0.5, 3.1))
    back, front = lowest(gauge, 0, 2.3, 3.0, 4.5), lowest(gauge, 0, -0.6, 3.0, 4.5)
    assert 3.3 - 1e-3 < back < front < 3.3 + 0.35
    x = LEFT + TABS[0]  # a tab's slot under the front lip
    assert inside(gauge, (x, -116.3, 2.5)) and outside(gauge, (x, -116.3, 1.2))
    assert inside(gauge, (LEFT + 30, -115.4, 2.5)) and outside(gauge, (LEFT + 30, -115.4, 1.4))  # the ledge's slot


def test_e480_inserts(kb, gauge):
    """A boss in each recess under the island, its top 0.05 under the recess, the insert's hole in it."""
    bottom = gauge.bounding_box().min.Z
    assert bottom == pytest.approx(1.55 - M2_INSERT_4.depth - 1.2)  # a floor under the holes
    for (x, y), insert in zip(SCREWS, kb.inserts()):
        x -= WIDTH / 2
        assert insert.bounding_box().max.Z == pytest.approx(1.55)
        assert outside(gauge, (x, y, 1.0), (x + 1.5, y, -2.0), (x, y, 2.0))  # the hole (Ø3.2), nothing over it
        assert inside(gauge, (x + 2.2, y, 1.5), (x, y, bottom + 0.5))  # the boss (Ø5.3), the floor under the hole
        assert outside(gauge, (x + 2.8, y, 1.2)) and inside(gauge, (x + 3.5, y, 0.9))  # round the boss: the island's room


def test_heat_set_inserts():
    for insert, length in ((M2_INSERT_3, 3.0), (M2_INSERT_4, 4.0)):
        assert insert.depth == pytest.approx(length + 0.6)
        bb = insert.negative(above=1.0).bounding_box()
        assert (bb.size.X, bb.min.Z, bb.max.Z) == pytest.approx((3.2, -length - 0.6, 1.0))
        assert insert.body().bounding_box().size.Z == pytest.approx(length)


def test_hook_samples():
    from rethink_case.features.hooks import SAMPLES, sample_plate

    plate = sample_plate()
    assert len(plate.children) == len(SAMPLES) == 8
    for part, s in zip(plate.children, SAMPLES):
        assert part.is_valid and len(part.solids()) == 1 and no_self_intersection(part)
        assert part.bounding_box().size.Z == pytest.approx(s.thick)
        bb = s.profile().bounding_box()
        assert bb.max.Y == pytest.approx(s.floor + s.arm)  # the hook over the keyboard's underside
        hook = s.profile() & Pos(0, 5, 0) * Box(100, 10, 1)  # what's over v = 0
        hb = hook.bounding_box()
        assert (hb.min.X, hb.max.X) == pytest.approx((-s.stem, s.reach))


def test_insert_coupon():
    from rethink_case.features.inserts import coupon

    part = coupon()
    assert part.is_valid and len(part.solids()) == 1 and no_self_intersection(part)
    top = part.bounding_box().max.Z  # the bosses' tops
    for row, insert in enumerate((M2_INSERT_3, M2_INSERT_4)):
        x, y = 7.0 + 5.0, 6.0 + (row + 0.5) * 11.0  # the first column (3.0)
        assert outside(part, (x, y, top - insert.depth + 0.1), (x + 1.45, y, top - 1.0))
        assert inside(part, (x, y, top - insert.depth - 0.1), (x + 1.6, y, top - 1.0))


def test_e480_layout():
    """The proposal (cases/e480_case.py): the CB behind where the plate goes back, its cables long enough, folded
    under the keyboard in front of the battery's hole, the AB's parts under the plate."""
    from rethink_case.cases.e480_case import FFC_LENGTH, FFC_SPARE, ffc_paths, layout

    lay = layout()
    assert lay["cb_room"].min.Y >= lay["behind"] + 0.15 - 1e-6
    ab_room = (lay["ab_at"] * lay["ab"].keepout()).bounding_box()
    assert ab_room.max.Z <= -0.05 + 1e-6
    hole = lay["hole"]
    for pieces, length in ffc_paths(lay).values():
        assert length <= FFC_LENGTH - FFC_SPARE + 0.2
        for piece in pieces:
            common = piece & hole
            assert (common.volume if common else 0) < 1e-6
