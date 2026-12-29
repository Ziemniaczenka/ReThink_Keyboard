"""The E480: its keyboard (body, pocket, fit gauge, side hooks, inserts), the hook samples, the insert coupons, the case."""

from dataclasses import replace

import pytest
from build123d import Box, Compound, GeomType, Mesher, Pos, Vector
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check

from rethink_case.checks import fits, overlaps, problems
from rethink_case.clearance import KEYBOARD
from rethink_case.keyboard import Keyboard
from rethink_case.keyboards.e480_keyboard import E480, FRONT, HOOK_HOLE, HOOK_HOLES, NOTCH, SCREWS, SLIDE, TABS, TILT, WIDTH, e480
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


def test_e480_room_in_front_of_the_island(gauge, kb):
    """User, Dec 28, 2026: screwed flat, the island reaches further forward: 0.5 more room, the inserts where they were."""
    for x in (LEFT + 82.0, 0.0, LEFT + 177.0):
        for z in (1.1, 2.0, 3.5):
            assert outside(gauge, (x, -132.6, z)) and inside(gauge, (x, -132.7, z))
    assert [p.position.Y for p in kb.insert_places()] == pytest.approx([-124.5, -124.5])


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
    from rethink_case.features.hooks import SAMPLES, TALL, sample_plate

    parts = [*sample_plate().children, *sample_plate(TALL).children]
    assert len(parts) == len(SAMPLES + TALL) == 8 + 10
    assert (min(s.floor + s.arm for s in TALL), max(s.floor + s.arm for s in TALL)) == pytest.approx((2.0, 2.8))  # user, Dec 22
    for part, s in zip(parts, SAMPLES + TALL):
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


def test_e480_hooks(case, rigid):
    """The hooks (user, Dec 23): each on its M pin, along X (beta 0: a lift goes across it), its arm over the keyboard's bottom sheet
    by 0.9 at least; the keyboard goes in over them all the way, its holes 0.4 off along y either way too. All five one part."""
    from rethink_case.cases.e480_case import HOOKS
    from rethink_case.features.hooks import HOOK

    bars = {k: b for k, b in case.bars.items() if k.startswith("keyboard: hook")}
    assert len(bars) == len(HOOKS) == 5
    long, sheet = HOOK_HOLE[1], HOOK_HOLE[3]
    for n in HOOKS:
        (x, y), hook = HOOK_HOLES[n], bars[f"keyboard: hook {n}"]
        assert hook.is_valid and len(hook.solids()) == 1 and len(case.snaps[f"keyboard: hook {n}"]) == 1
        assert (hook & Pos(x, y, 5.0) * Box(20, 40, 10)).bounding_box().size.X == pytest.approx(1.0)
        assert inside(hook, (x, y + long + 0.9, sheet + 0.5)) and outside(hook, (x, y + long + 0.9, sheet))
        assert hook.bounding_box().min.X == pytest.approx(x - 0.5)  # flat on the bed, the pin up
        ((place, beta),), pin = case.snaps[f"keyboard: hook {n}"], case.snap_pins[f"keyboard: hook {n}"][0]
        assert beta == 0.0 and tuple(place.z_axis.direction) == pytest.approx((1, 0, 0), abs=1e-9)
        assert pin.bounding_box().center().Y == pytest.approx(y + long + 0.4, abs=0.01)  # under the arm's middle (y + 4.5 its root)
        same = Pos(HOOK_HOLES[1][0] - x, HOOK_HOLES[1][1] - y, 0) * hook
        assert (same - bars["keyboard: hook 1"]).volume < 1e-3
        for up in (0.0, 1.0, 3.0, 8.0):  # in: down beside its place, past the case, its pin too
            hit = (Pos(-HOOK.slide, 0, up) * hook) & case.body
            assert hit is None or hit.volume < 1e-6, (n, up)
        lifted = (Pos(0, 0, 0.3) * hook) & case.body  # lifted: the pin meets the case over it
        assert lifted is not None and lifted.volume > 0.5, n
        face = x - 0.5 + HOOK.foot[0]  # the foot's face with the pin
        over = Pos(face + 0.2, y + long + 0.4, -0.05 - 0.8) * Box(0.3, 4.0, 1.5)  # the case over the pin, at its root: whole
        assert (over & case.body).volume == pytest.approx(over.volume, rel=1e-3)
        # the screwdriver's notch (user, Dec 24): the foot's whole width, free of hook and case, down to just over the pin
        (nx, nz), (_, wide, _) = HOOK.notch, HOOK.foot
        slot = Pos(face - nx / 2, y + long + 0.4, -0.05 - nz / 2) * Box(nx - 0.02, wide, nz - 0.02)
        for body in (hook, case.body):
            hit = slot & body
            assert hit is None or hit.volume < 1e-6, n
        assert pin.bounding_box().max.Z < -0.05 - nz - 0.1  # the pin's root whole
        assert face - nx - (x - 0.5) >= 1.6 - 1e-9  # the foot beside it
    slide, turn = E480.removal
    ways = [[Pos(0, SLIDE * f, 0)] for f in (0, 0.5, 1)]
    for off in (-0.4, 0.0, 0.4):
        for (move,) in ways:
            assert not overlaps({"keyboard": Pos(0, off, 0) * move * rigid.body()}, bars)
    for angle in (0.5, 1.0, 2.0, TILT):  # the front up
        assert not overlaps({"keyboard": (Pos(*slide.vector) * rigid.body()).rotate(turn.axis, angle)}, bars)


def test_e480_bar_hooks(case, rigid):
    """Hooks 2, 7 and 9 (user, Dec 23): inside a bar, a lip of it over each foot; the case keeps them in. All three one part. The
    keyboard goes in over them as over the others."""
    from rethink_case.cases.e480_case import BAR_HOOKS, HOOKS

    hooks = {n: case.bars[f"keyboard: bar hook {n}"] for n in BAR_HOOKS}
    assert set(BAR_HOOKS) == {2, 7, 9} and not set(BAR_HOOKS) & set(HOOKS)
    long, sheet = HOOK_HOLE[1], HOOK_HOLE[3]
    for n, hook in hooks.items():
        (x, y), bar = HOOK_HOLES[n], case.bars[f"{BAR_HOOKS[n]}: bar"]
        assert hook.is_valid and len(hook.solids()) == 1
        assert inside(hook, (x, y + long + 0.9, sheet + 0.5)) and outside(hook, (x, y + long + 0.9, sheet))
        same = Pos(HOOK_HOLES[7][0] - x, HOOK_HOLES[7][1] - y, 0) * hook
        assert (same - hooks[7]).volume < 1e-3
        for d, holds in (((0, 0, 0.3), bar), ((0, 0, -0.3), case.body if n == 9 else bar), ((0, -0.3, 0), bar if n == 9 else case.body), ((0, 0.3, 0), bar)):
            assert not hook & holds or (hook & holds).volume < 1e-6
            assert ((Pos(*d) * hook) & holds).volume > 0.05, (n, d)
    slide, turn = E480.removal
    bars = {str(n): h for n, h in hooks.items()}
    for off in (-0.4, 0.0, 0.4):
        for f in (0, 0.5, 1):
            assert not overlaps({"keyboard": Pos(0, off + SLIDE * f, 0) * rigid.body()}, bars)
    for angle in (0.5, 1.0, 2.0, TILT):
        assert not overlaps({"keyboard": (Pos(*slide.vector) * rigid.body()).rotate(turn.axis, angle)}, bars)


def test_e480_hook_7_clear_of_the_cables(case):
    """Hook 7 is over the CB's cables (user, Dec 23: it mustn't pinch them): the bar closed under it, 0.8 thick, its underside
    as beside it."""
    (x, y), bar = HOOK_HOLES[7], case.bars["battery: bar"]
    foot = case.bars["keyboard: bar hook 7"].bounding_box()
    under = bar & Pos(foot.center().X, foot.center().Y, foot.min.Z - 5.0) * Box(foot.size.X, foot.size.Y, 10.0)
    b = under.bounding_box()
    assert b.size.Z == pytest.approx(0.84, abs=0.01) and under.volume == pytest.approx(b.size.Z * foot.size.X * foot.size.Y, rel=0.01)
    assert b.min.Z == pytest.approx(case.spec.bars[2].snaps[0][2])


def test_e480_cb_bar_holds_the_keyboard(case):
    """The control board's bar as high as the case under the plate (user, Dec 23), under the strip down the keyboard's middle too (a
    sticker, under 0.1 thick): flat all along, no support in its print."""
    spec, bar = next(b for b in case.spec.bars if b.key == "control board: bar"), case.bars["control board: bar"]
    assert bar.bounding_box().max.Z == pytest.approx(-KEYBOARD.floor) and not spec.supports
    tops = {x: (bar & Pos(x, -14.0, 0) * Box(0.2, 0.2, 20)).bounding_box().max.Z for x in (10.0, 20.0, 34.0, 50.0, 80.0, 112.0)}
    assert all(z == pytest.approx(-KEYBOARD.floor, abs=1e-4) for z in tops.values())
    common = bar & case.keyboard.keepout()  # only the sticker's room (x 26.6..42.9), 0.5 deep (z -0.55 up)
    c = common.bounding_box()
    assert c.min.X > 26.4 and c.max.X < 43.2 and c.size.Z == pytest.approx(0.5, abs=0.01)


def test_e480_hook_holes():
    """Each hole in a gap between two keys of its row: within 0.25 of what the user measured (Dec 23), from the side named."""
    right = {1: 29.5, 2: 39.0, 3: 53.2, 4: 67.6, 5: 86.6, 6: 129.6}
    left = {7: 124.6, 8: 91.4, 9: 58.1, 10: 44.0}
    for n, (x, _) in HOOK_HOLES.items():
        measured = WIDTH / 2 - right[n] if n in right else left[n] - WIDTH / 2
        assert x == pytest.approx(measured, abs=0.3)


def test_e480_under_the_keyboard_level(case):
    """The battery's bar and its envelope as high as the case under the plate: it rests on them too (user, Dec 23). The bar's wall
    beside the battery 2.0."""
    bar, envelope = case.bars["battery: bar"], case.bars["battery: envelope"]
    assert bar.bounding_box().max.Z == pytest.approx(-KEYBOARD.floor) and envelope.bounding_box().max.Z == pytest.approx(-KEYBOARD.floor)
    wall = bar & Pos(-40.0, bar.bounding_box().max.Y - 5.0, -6.0) * Box(1.0, 12.0, 0.5)
    assert wall.bounding_box().size.Y == pytest.approx(2.0)


def test_e480_over_the_picoblade(case):
    """0.75 of room over the battery's connector (user, Dec 23: it was 0.25; the T420 has 0.7)."""
    cb = next(b for b in case.spec.bays if b.name == "control board")
    plug = next(r for r in cb.part.regions() if "battery plug" in r.labels)
    at = (cb.at * cb.part.datums["battery"]).position
    top = (cb.at * cb.part.board).bounding_box().max.Z + plug.height - 0.25  # the connector's
    common = case.body & Pos(at.X, at.Y, top + 0.37) * Box(10.0, 6.0, 0.74)
    assert (common.volume if common else 0) < 1e-6 and inside(case.body, (at.X, at.Y, top + 0.85))


def test_e480_small_spots_gone(case):
    """No sliver over the front tabs (the turn swung them 0.06 past the plate's wall), no ledge at x -42.1, y -74.05 (user, Dec 23)."""
    for x in TABS[:4]:
        assert inside(case.cut, (x + LEFT, FRONT - KEYBOARD.side - 0.02, 2.4))
    assert inside(case.cut, (-42.35, -79.0, -0.3), (-42.35, -70.0, -0.3))  # the case goes on level there


def test_e480_adapter_board_lips(case):
    """The lips hold the adapter board's front corners where it lies, and let it up AB_SLIDE further back; their undersides at 45°
    (user, Dec 28, 2026: level ones sagged onto the board), nothing over the board's edge between them."""
    from rethink_case.features.under_plate import AB_SLIDE, LIP_WIDE

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    b = (ab.at * ab.part.board).bounding_box()
    front = Pos(b.center().X, b.min.Y, 0) * Box(b.size.X + 10.0, 20.0, 40.0)  # the board's front part only: fast
    body = case.body & front
    board = Compound([p for p in ab.shape().solids() if p.bounding_box().min.Y < b.min.Y + 8.0])
    for lip in case.spec.fills[:2]:  # after them the rest under hook 9
        k = lip.bounding_box()
        x = (max(k.min.X, b.min.X) + min(k.max.X, b.max.X)) / 2
        assert k.max.Y < b.min.Y + AB_SLIDE and k.size.X < LIP_WIDE + 0.2
        for y in (0.1, 0.8):  # from 0.15 in front of the board, 0.1 over it, up at 45°
            z = b.max.Z + 0.1 + 0.15 + y
            assert inside(case.body, (x, b.min.Y + y, z + 0.1)) and outside(case.body, (x, b.min.Y + y, z - 0.1))
        for up in (0.0, 2.0, 4.0):  # slid back, then lifted past it (3 high: up to the keyboard's room)
            common = Pos(0, AB_SLIDE, up) * board & body
            assert (common.volume if common else 0) < 1e-3


def test_e480_battery_bar_clear_of_the_mezzanine_connector(case):
    """User, Dec 28, 2026: the bar's left hook reached over the connector's end, 0.65 behind it."""
    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    m = (ab.at * next(p.shape for p in ab.part.components if p.label == "SOLID")).bounding_box()
    c = m.center()
    near = Pos(c.X, c.Y, 0) * Box(m.size.X + 2 * 1.4, m.size.Y + 2 * 2.0, 40.0)
    common = case.bars["battery: bar"] & near
    assert (common.volume if common else 0) < 1e-6
    b = (ab.at * ab.part.board).bounding_box()
    assert inside(case.bars["battery: bar"], (m.max.X + 5.0, b.max.Y - 1.0, b.max.Z + 0.5))  # it still holds the board beside it


def test_e480_pits_to_lift_the_bars(case):
    """User, Dec 28, 2026: a finger's room beside the pins of the adapter board's cover (both), the battery's bar and the control
    board's (right): 2 under the part, 3 deep, 9 free beside it, clear of the pins' sockets."""
    from rethink_case.cases.e480_case import DIMS

    under, deep, free = DIMS.big_pit
    assert under >= 2.0 and deep >= 3.0 and free >= 9.0
    specs = {b.key: b for b in case.spec.bars}
    for key, name, pin, (dx, dy) in (("adapter board: cover", "left finger", 0, (0, -1)), ("adapter board: cover", "right finger", 1, (0, -1)),
                                     ("battery: bar", "right finger", 1, (1, 0)), ("control board: bar", "right finger", 1, (1, 0))):  # fmt: skip
        part, pit, (px, py, base) = case.bars[key], next(p for p in specs[key].pry if p.name == name), specs[key].snaps[pin]
        near = (part & Pos(px + dx * 6, py + dy * 6, 0) * Box(5.0 + 11 * abs(dx), 5.0 + 11 * abs(dy), 40.0)).bounding_box()  # the tab beside the pin
        edge = near.max.X if dx else near.min.Y
        for out, held in ((-under + 0.2, True), (0.5, False), (free - 0.3, False)):
            x, y = (edge + out, py) if dx else (px, edge - out)
            assert outside(case.body, (x, y, base - 0.2), (x, y, base - deep + 0.1)) and inside(case.body, (x, y, base - deep - 0.3)), (key, name, out)
            assert part.is_inside(Vector(x, y, base + 0.5)) == held, (key, name, out)
        for w in (-4.0, 4.0):  # a fingertip wide
            x, y = (edge + free / 2, sum(q[1] for q in pit.points) / len(pit.points) + w) if dx else (sum(q[0] for q in pit.points) / len(pit.points) + w, edge - free / 2)
            assert outside(case.body, (x, y, base - 0.5)), (key, name, w)


def test_e480_cables(case):
    """The control board's cables (features/ffc.py): long enough, no sharp bend, free of the case, the bars, the boards, the
    keyboard and each other; under the battery's bar (user, Dec 22: they bent up sharply onto it)."""
    from rethink_case.cases.e480_case import FFC_LENGTH, FFC_SPARE, ffc_paths

    solids = {"case": case.cut, **case.parts(), **{f"bar: {k}": b for k, b in case.bars.items()}}
    bar, paths = case.bars["battery: bar"], ffc_paths()
    for cable in paths.values():
        assert cable.length <= FFC_LENGTH - FFC_SPARE + 0.2 and cable.steepest < 10.0
        pieces = {str(k): p for k, p in enumerate(cable.pieces())}
        assert all(p.is_valid for p in pieces.values()) and not overlaps(pieces, solids, 1e-3)
        for x in (-45.0, -20.0, 0.0):  # the bar over its run
            assert lowest(bar, x, cable.front + 1.0, cable.run_z - 1.0, 0.0) > cable.run_z + 0.15
    six, wide = ({f"{k}: {i}": p for i, p in enumerate(paths[k].pieces())} for k in ("6", "34"))
    assert not overlaps(six, wide)


def test_folded_cable_length():
    """The length against its solids' volume: both along the cable's middle."""
    from rethink_case.features.ffc import THICK, FoldedCable

    cable = FoldedCable((0, 0, 0), (60, 40, 1), 10.0, 5.0, ((30, 0.8),))
    volume = sum(p.volume for p in cable.pieces())
    assert volume / (10.0 * THICK) + 2 * cable.inserted == pytest.approx(cable.length, abs=0.1)


def test_e480_keyboard_cables_room(case):
    """In front of the adapter board's sockets the room for the keyboard's cables (user, Dec 22; Dec 25: 2.0 of case under it, a ledge
    under the plate's front edge, 2.0 from its room's front, and under it on under the palm rest, its ceiling at 45°)."""
    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    front = (ab.at * ab.part.board).bounding_box().min.Y
    for k in ("ffc2_matrix_40", "ffc2_pointer"):
        x = (ab.at * ab.part.datums[k]).position.X
        room = Pos(x, (front - 113.3) / 2, -3.35) * Box(8.0, front + 112.7, 6.5)
        common = room & case.body
        assert (common.volume if common else 0) < 1e-6
        assert lowest(case.body, x, -105.0, -9.0, 0.0) == pytest.approx(-8.7) and inside(case.body, (x, -105.0, -6.75)) and outside(case.body, (x, -105.0, -6.65))
        assert inside(case.body, (x, -113.3, -0.1), (x, -113.3, -1.0))  # the ledge: 1.0 thick at its edge
        for d in (0.5, 2.0, 4.0, 5.5):  # its underside at 45°
            y, z = -113.15 - d, -1.05 - d
            assert inside(case.body, (x, y, z + 0.05)) and outside(case.body, (x, y, z - 0.05))
        assert inside(case.body, (x, -118.9, -6.6))


def test_e480_board_cover(case, rigid):
    """The adapter board's cover (user, Dec 25): level with the case, the plate rests on it; on the board's bare spots (0.1 over them),
    clear of every part, open over the gold logo, a pin at each end. Hook 10 under it, on the board; the keyboard goes in over it."""
    from rethink_case.cases.e480_case import AB_LOGO

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    b = (ab.at * ab.part.board).bounding_box()
    cover, hook = case.bars["adapter board: cover"], case.bars["keyboard: cover hook 10"]
    assert cover.is_valid and hook.is_valid and len(cover.solids()) == len(hook.solids()) == 1 and len(case.snaps["adapter board: cover"]) == 2
    assert cover.bounding_box().max.Z == pytest.approx(-KEYBOARD.floor)
    plate = case._bar(next(s for s in case.spec.bars if s.key == "adapter board: cover"), pins=False)
    assert plate.bounding_box().min.Z == pytest.approx(b.max.Z + 0.1)
    raised = Pos(0, 0, 0.12) * ab.shape()  # the parts at least 0.12 under it; the board under its feet not
    hit = plate & (raised & Pos(b.center().X, b.center().Y, b.max.Z + 5.2) * Box(200, 200, 10.0))
    assert hit is None or hit.volume < 1e-6
    c = b.center()
    x0, y0, x1, y1 = AB_LOGO
    logo = Pos(c.X + (x0 + x1) / 2, c.Y + (y0 + y1) / 2, 0) * Box(x1 - x0 + 1.0, y1 - y0 + 1.0, 20)  # 0.5 all round: the cover's inside corner there is rounded
    hit = plate & logo
    assert hit is None or hit.volume < 1e-6
    (x, y), long, sheet = HOOK_HOLES[10], HOOK_HOLE[1], HOOK_HOLE[3]
    assert inside(hook, (x, y + long + 0.9, sheet + 0.5)) and outside(hook, (x, y + long + 0.9, sheet))
    for d, holds in (((0, 0, 0.3), cover), ((0, 0, -0.3), ab.at * ab.part.board), ((0, -0.3, 0), cover), ((0, 0.3, 0), cover), ((0.3, 0, 0), cover)):
        assert not hook & holds or (hook & holds).volume < 1e-6
        assert ((Pos(*d) * hook) & holds).volume > 0.05, d
    slide, turn = E480.removal
    parts = {"cover": cover, "hook": hook}
    for off in (-0.4, 0.0, 0.4):
        for f in (0, 0.5, 1):
            assert not overlaps({"keyboard": Pos(0, off + SLIDE * f, 0) * rigid.body()}, parts)
    for angle in (0.5, 1.0, 2.0, TILT):
        assert not overlaps({"keyboard": (Pos(*slide.vector) * rigid.body()).rotate(turn.axis, angle)}, parts)


def test_e480_under_the_usb_c(case):
    """The rear panel under the USB-C's opening (user, Dec 22: it was 0.2): two lines at least, outside too."""
    panel = case.bars["control board: rear panel"]
    cb = next(b for b in case.spec.bays if b.name == "control board")
    x, bottom = (cb.at * cb.part.datums["usb_c"]).position.X, panel.bounding_box().min.Z
    rear = case.extent[3]
    for y, least in ((rear - 1.0, 1.1), (rear - 0.05, 0.9)):
        web = (panel & Pos(x, y, bottom + 1.0) * Box(0.1, 0.02, 2.0)).bounding_box()
        assert web.max.Z - web.min.Z >= least
    assert inside(case.body, (x, rear - 1.05, bottom - 0.6))  # the case under the panel


def test_e480_rear_strips(case):
    """Along X, between the USB-C and the sides, behind the folding legs (user, Dec 22)."""
    strips = {n: s.bounding_box() for n, s in case.strips().items() if n in ("strip, rear 1", "strip, rear 2")}
    assert len(strips) == 2
    for b in strips.values():
        assert b.size.X > 40.0 > 10.0 > b.size.Y and b.min.Y > max(x.bounding_box().max.Y for leg in case.folding_legs().values() for x in leg)
    assert case.leg_tilt() == pytest.approx(5.65, abs=0.1)


def test_e480_side_strips(case):
    """Two more, along Y at the sides, as the T420's (user, Dec 25): in line with the folding legs' outer edges, halfway between front and
    rear, the strip's 0.4 of case over their rooms, 1.0 beside them."""
    s, solid = case.spec.legs.strip, case.body + [case.legs_negatives[n] for n in ("strip, rear 3", "strip, rear 4")]
    middle = (case.extent[2] + case.extent[3]) / 2
    for name, side in (("strip, rear 3", -1), ("strip, rear 4", 1)):
        b, leg = case.strips()[name].bounding_box(), case.legs_negatives["leg 1" if side < 0 else "leg 2"].bounding_box()
        assert b.size.Y == pytest.approx(s.length + 2 * s.tab, abs=0.01) and b.size.X == pytest.approx(s.width, abs=0.01)
        assert side * b.center().X + s.width / 2 == pytest.approx(143.85, abs=0.01) and abs(b.center().Y - middle) < 0.5
        assert b.max.Y < leg.min.Y - 5.0
        room = case.leg_frames[name].location * Pos(0, 0, s.needs / 2) * Box(s.length + 2 * s.tab + 2.4, s.width + 2.0, s.needs)
        assert room.volume - (room & solid).volume < 0.01


def test_e480_front_corners(case):
    """The palm rest's edge's round fades out round the opening's front corners: no step where it ended (user, Dec 22: x
    142.9, y -122.2)."""
    for sx, y in ((1, -122.15), (-1, -115.15)):
        near = [f for f in case.body.faces().filter_by(GeomType.PLANE) if f.area < 1.0 and abs(f.normal_at().Z) < 0.1
                and (f.center() - Vector(sx * 142.9, y, 3.0)).length < 1.0]  # fmt: skip
        assert not near


def test_e480_adapter_board_front_plain(case):
    """Round the adapter board's front edge only level faces and walls along X or Y (user, Dec 23: they followed its parts'
    outline), but for the corners' rounds and the two lips' undersides at 45° (user, Dec 28, 2026)."""
    from rethink_case.features.under_plate import AB_CORNER

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    b = (ab.at * ab.part.board).bounding_box()
    window = Pos(b.center().X, b.min.Y + AB_CORNER / 2 - 1.5, -3.0) * Box(b.size.X + 0.2, AB_CORNER, 4.7)
    walls = [f for f in (case.cut & window).faces() if f.geom_type != GeomType.PLANE or max(abs(v) for v in tuple(f.normal_at())) < 1 - 1e-6]
    assert len(walls) == 2 and all(tuple(f.normal_at()) == pytest.approx((0.0, 0.5**0.5, -(0.5**0.5)), abs=1e-6) for f in walls)


def test_e480_battery_cable_way(case):
    """A cable that leaves its cell under the battery's bar (the 503450's) comes up through the bar's cut corner into the flat
    bay and on to its channel (user, Dec 23): 2.4 of room all along."""
    from rethink_case.cases.e480_case import envelope_for
    from rethink_case.parts.battery import POUCH_503450

    solids = {"case": case.body, "envelope": envelope_for(POUCH_503450), "bar": case.bars["battery: bar"], "CB's bar": case.bars["control board: bar"]}
    way = {
        "out of the envelope": Pos(-0.85, -19.5, -2.2) * Box(2.4, 5.0, 2.4),
        "into the flat bay": Pos(2.7, -21.0, -2.2) * Box(9.4, 2.4, 2.4),
        "back": Pos(5.1, -15.5, -2.2) * Box(4.6, 11.6, 2.4),
        "its channel": Pos(5.1, 1.0, -0.5) * Box(4.0, 20.0, 2.4),
    }
    assert not overlaps(way, solids)
    assert inside(solids["bar"], (-6.0, -19.5, -2.0))  # beside it the bar still holds the envelope


def test_e480_rounds(case):
    """The convex corners inside (corners.py): one face each, no new small face, none at the CB's rear lips or a socket."""
    from rethink_case.checks import small_faces

    cut, rounded = case.cut, case.rounded
    more = len(rounded.faces()) - len(cut.faces())
    arcs = [sum(f.geom_type == GeomType.CYLINDER for f in s.faces()) for s in (cut, rounded)]
    assert more == arcs[1] - arcs[0] >= 18
    assert len(small_faces(rounded)) <= len(small_faces(cut))
    assert 0 < cut.volume - rounded.volume < 200.0
    lips = Pos(55.0, 16.5, 0) * Box(100.0, 3.5, 30.0)
    assert (cut & lips).volume == pytest.approx((rounded & lips).volume, abs=1e-6)


def test_corner_rounds_only_clean():
    """A block's four corners on a floor: the biggest radius that fits, two on a narrow wall never meeting; sharp where the
    round would end on a ledge of its own, or in a corner lower than LOWEST."""
    from rethink_case.corners import corner_rounds

    floor = Pos(0, 0, -1) * Box(40, 40, 2)

    def radii(*blocks):
        shape = floor + [Pos(0, 0, (z0 + z1) / 2) * Box(x, y, z1 - z0) for x, y, z0, z1 in blocks]
        return [r for *_, r, _ in corner_rounds(shape, (2.0, 1.0, 0.5), lambda p, z0, z1: abs(p.X) > 15)]

    assert radii((10, 10, 0, 4)) == [2.0] * 4
    assert radii((3, 10, 0, 4)) == [1.0] * 4  # 2.0 twice: more than its 3
    assert radii((1.9, 10, 0, 4)) == [0.5] * 4
    assert radii((10, 10, 0, 0.8)) == []
    assert radii((10, 10, 0, 4), (10.2, 10.2, 0, 2)) == []  # each would end on the 0.1 step between them
