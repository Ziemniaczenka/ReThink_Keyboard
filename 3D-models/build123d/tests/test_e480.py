"""The E480: its keyboard (body, pocket, fit gauge, side hooks, inserts), the hook samples, the insert coupons, the case."""

from dataclasses import replace

import pytest
from build123d import Box, Compound, Mesher, Pos, Vector
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check

from rethink_case.checks import fits, overlaps, problems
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


def test_e480_gauge_mesh(gauge):
    """The 3MF can be written: two rounds leaving a wall at one point in one direction left its mesh open (Dec 22)."""
    Mesher().add_shape(gauge, 0.001, 0.1)  # raises when the mesh isn't closed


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
    assert inside(gauge, (0, -1.2, 4.2)) and outside(gauge, (0, -1.5, 4.2), (0, -0.5, 3.1))  # 1.35 of it
    back, front = lowest(gauge, 0, 1.7, 3.0, 4.5), lowest(gauge, 0, -0.6, 3.0, 4.5)
    assert 3.3 - 1e-3 < back < front < 3.3 + 0.35
    x = LEFT + TABS[0]  # a tab's slot under the front lip
    assert inside(gauge, (x, -116.3, 2.5)) and outside(gauge, (x, -116.3, 1.2))
    assert inside(gauge, (LEFT + 30, -115.4, 2.5)) and outside(gauge, (LEFT + 30, -115.4, 1.4))  # the ledge's slot


def test_e480_front_right(gauge):
    """User, Dec 22: the second tab from the right 60 from the right edge; the corner beside the arrows a fillet (R2), not
    a chamfer; the ledge at the arrows' left end runs out into the plate's round."""
    right = -LEFT
    assert TABS[3] == pytest.approx(WIDTH - 60.0)
    for sx in (-1, 1):  # both ends of its slot
        assert outside(gauge, (right - 60.0 + sx * 3.9, -115.9, 1.2)) and inside(gauge, (right - 60.0 + sx * 4.4, -115.9, 1.2))
    x, y = LEFT + 233.5 - 0.15, -115.15  # the case's corner there, sharp; its round's middle 2.0 out from both walls
    d = 2.0 - 2.0 / 2**0.5  # the arc's middle from the corner, along x and y
    for z in (0.5, 2.5):
        assert outside(gauge, (x - d - 0.05, y + 0.05, z))
        assert inside(gauge, (x - d - 0.05, y - d - 0.05, z)) and outside(gauge, (x - d + 0.05, y - d + 0.05, z))
    ax, ay = LEFT + 233.5, -122.0
    assert outside(gauge, (ax + 3.0, ay - 0.5, 1.4)) and inside(gauge, (ax + 0.1, ay - 0.5, 1.4))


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
        assert insert.depth == pytest.approx(length)  # it stops on the hole's floor, flush (user, Dec 22)
        bb = insert.negative(above=1.0).bounding_box()
        assert (bb.size.X, bb.min.Z, bb.max.Z) == pytest.approx((3.2, -length, 1.0))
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
        under, arm, handle = ((s.reach / 2, v, s.thick / 2) for v in (s.floor / 2, s.floor + s.arm / 2, -0.2))
        body = s.printed()
        assert outside(body, under) and inside(body, arm, handle)  # a hook: the sheet's slot under its arm (Dec 22: it was solid)


def test_insert_coupon():
    from rethink_case.features.inserts import coupon

    part = coupon()
    assert part.is_valid and len(part.solids()) == 1 and no_self_intersection(part)
    top = part.bounding_box().max.Z  # the bosses' tops
    for row, insert in enumerate((M2_INSERT_3, M2_INSERT_4)):
        x, y = 7.0 + 5.0, 6.0 + (row + 0.5) * 11.0  # the first column (3.0)
        assert outside(part, (x, y, top - insert.depth + 0.1), (x + 1.45, y, top - 1.0))
        assert inside(part, (x, y, top - insert.depth - 0.1), (x + 1.6, y, top - 1.0))


def test_insert_spacing_bar():
    """Two bosses as far apart as the keyboard's screws, inside its island, the holes as deep as the inserts."""
    from rethink_case.features.inserts import BAR, SPACING, SPACING_INSERT, spacing_bar

    bar = spacing_bar()
    assert SPACING == pytest.approx(SCREWS[1][0] - SCREWS[0][0]) and BAR[0] < 100.0 and BAR[1] / 2 < 7.5
    assert bar.is_valid and len(bar.solids()) == 1 and no_self_intersection(bar)
    top = bar.bounding_box().max.Z
    for x in (-41.0, 41.0):
        assert outside(bar, (x, 0, top - SPACING_INSERT.length + 0.1)) and inside(bar, (x, 0, top - SPACING_INSERT.length - 0.1), (x + 2.2, 0, top - 0.1))


@pytest.fixture(scope="module")
def case():
    from rethink_case.cases.e480_case import e480_case

    return e480_case()


def test_e480_case_body(case):
    """Valid, one solid, nothing left out; really cut (OCCT gave the block back uncut, "valid", Dec 22)."""
    body = case.body
    assert body.is_valid and not problems(body) and len(body.solids()) == 1 and not case.notes
    assert body.volume < 0.65 * case.block.volume
    assert fits(body, case.frames.kb_to_print)[0]
    assert case.set_by.startswith("battery") and case.top - case.bottom_z(0, 0) == pytest.approx(13.2)  # the T420's: 13.55


def test_e480_case_mesh(case):
    Mesher().add_shape(case.body, 0.001, 0.1)  # as test_e480_gauge_mesh()


def test_e480_case_parts(case):
    """Nothing touches the case or a bar at rest; the bars lift out; no strip or leg opens into a room."""
    assert not overlaps(case.parts(), {"case": case.body})
    assert not case.bars_touching() and not case.bars_stuck() and not case.cuts_top()
    assert not case.legs_in_the_way()


def test_e480_case_keyboard_way(case, rigid):
    """The keyboard (its island bends over the bosses) goes in past the case."""
    for moves in ([], E480.removal[:1], E480.removal):
        common = rigid.placed(list(moves)) & case.cut
        assert (common.volume if common else 0) < 1e-3


def test_e480_adapter_board_lips(case):
    """The lips hold the adapter board's front edge where it lies, and let it up AB_SLIDE further back."""
    from rethink_case.features.under_plate import AB_SLIDE

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    b = (ab.at * ab.part.board).bounding_box()
    for lip in case.spec.fills:
        xs, ys = [x for x, _ in lip.points], [y for _, y in lip.points]
        x = (max(min(xs), b.min.X) + min(max(xs), b.max.X)) / 2
        assert inside(case.body, (x, b.min.Y + 0.8, lip.z0 + 0.5)) and max(ys) < b.min.Y + AB_SLIDE
        for up in (0.0, 2.0):  # slid back, then lifted past it
            common = Pos(0, AB_SLIDE, up) * ab.shape() & case.body
            assert (common.volume if common else 0) < 1e-3


def test_e480_cables(case):
    """The control board's cables, folded twice: long enough, free of the case, the bars and the boards' bar."""
    from rethink_case.cases.e480_case import FFC_LENGTH, FFC_SPARE, ffc_paths

    solids = [case.cut, case.bars["battery: bar"], case.bars["control board: bar"], case.bars["battery: envelope"]]
    for pieces, length in ffc_paths().values():
        assert length <= FFC_LENGTH - FFC_SPARE + 0.2
        for piece in pieces:
            for solid in solids:
                common = piece & solid
                assert (common.volume if common else 0) < 1e-3
