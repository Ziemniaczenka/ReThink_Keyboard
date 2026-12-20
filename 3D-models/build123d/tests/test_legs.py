"""The legs (rethink_case/legs.py, plan H): the strip and its slot, the folding leg and its pocket, the coupon, the molds.
With the T420's values (cases/t420.py)."""

import math
from dataclasses import replace

import pytest
from build123d import Compound, Pos, Vector

from rethink_case.cases.t420 import FOLDING_LEG, LEG_SPRINGS, STRIP
from rethink_case.legs import _box, coupon, coupon_strip_at

LEG, S = FOLDING_LEG, STRIP


def _one_valid_solid(part) -> bool:
    return part.is_valid and len(part.solids()) == 1


def test_strip_section_is_the_users():
    """3.3 of case under the USB-C's room (user, Dec 16): lip 1.4, tabs 1.4, 0.1 over them, a 0.4 ceiling."""
    assert S.needs == pytest.approx(3.3)
    assert _one_valid_solid(S.part()) and _one_valid_solid(S.negative())
    bb = S.part().bounding_box()
    assert bb.min.Z == pytest.approx(-S.out) and bb.max.Z == pytest.approx(S.inside + S.tab_h)


def test_strip_fills_its_slot_but_the_hooks():
    """The strip lies in its slot (under the underside: the slot's opening); only the hooks squeeze into it."""
    outside = S.part() - S.negative()
    hook = S.hook * S.hook_h / 2 * S.hook_w  # one hook's triangle, extruded
    assert outside.volume == pytest.approx(2 * len(S.hooks_x()) * hook, rel=1e-3)


def test_strip_prints_tabs_down():
    p = S.printed()
    bb = p.bounding_box()
    assert bb.min.Z == pytest.approx(0) and bb.size.X == pytest.approx(S.length + 2 * S.tab)
    bottom = p & _box(-50, 50, -50, 50, 0, 0.01)  # the whole long plate on the bed
    assert bottom.volume == pytest.approx((S.length + 2 * S.tab) * S.width * 0.01, rel=1e-3)


@pytest.mark.parametrize("spring", LEG_SPRINGS)
def test_leg_bodies_are_valid(spring):
    leg = replace(LEG, spring=spring)
    assert _one_valid_solid(leg.body()) and _one_valid_solid(leg.cap_part())
    assert (leg.body() & leg.cap_part()) is None or (leg.body() & leg.cap_part()).volume < 1e-6  # they only touch


def test_leg_folded_flush_open_reaches():
    leg = LEG.body() + LEG.cap_part()
    folded = (LEG.pose(0) * leg).bounding_box()
    assert folded.min.Z == pytest.approx(0, abs=1e-6) and folded.max.Z == pytest.approx(LEG.thick, abs=1e-6)
    opened = (LEG.pose(LEG.open_angle) * leg).bounding_box()
    assert opened.min.Z == pytest.approx(-LEG.reach, abs=1e-3)


def _into_case(shape, angle, down=0.0):
    """How much of `shape` (in L), the leg turned `angle` (and moved `down`), is in the case (over the underside, not
    in the pocket)."""
    inside = (Pos(0, 0, -down) * LEG.pose(angle) * shape) & _box(-50, 50, -50, 50, 0, 30)
    out = inside - LEG.negative() if inside else None
    return out.volume if out else 0.0


def test_leg_swings_in_its_pocket_onto_the_stop():
    """Folded to open, the leg (but its pegs, turning in their holes, and the click's ridge) never meets the case; a
    degree past open it does: the stop."""
    for angle in [0, 15, 30, 45, 60, 75, 90, LEG.open_angle]:
        assert _into_case(LEG.plain(), angle) < 1e-4, angle
        assert _into_case(LEG.cap_part(), angle) < 1e-4, angle
    assert _into_case(LEG.plain(), LEG.open_angle + 1) > 0.1


def test_leg_goes_in_open():
    """Open (or square), the leg goes straight up into its pocket: nothing meets the case but the pegs (they go in at
    an angle, the arms bent) and the ridge (the shoe gives)."""
    for angle in (90, LEG.open_angle):
        for dz in (0.5, 1.5, 3.0, 4.5):
            assert _into_case(LEG.plain(), angle, dz) < 1e-4, (angle, dz)


def test_pegs_hold_straight():
    """User, Dec 17: the pegs almost straight. The lead-in ends under the hole (a ledge between): pulled down, a peg
    meets the whole round hole. Each slot takes half a peg (it goes in at an angle, the arms share the bend): pulled
    along x, one arm's bend frees no peg."""
    assert LEG.peg_in - LEG.chamfer >= 1.0
    assert LEG.lead + 0.3 <= LEG.axis_z - LEG.peg / 2 - LEG.hole_gap
    assert LEG.peg_in / 2 < LEG.slot < LEG.peg_in - 0.3
    strain = 1.5 * LEG.slot * LEG.arm / LEG.arm_len**2  # a cantilever bent at its end, as far as its slot lets it
    assert strain < 0.025


def test_cap_is_cast_on_a_tenon():
    """The slots end before the tenon's shoulder; cap and tenon fill the cap's outline; the cap wraps the tenon on
    every side (user, Dec 17: off the outer face too) and goes through its hole. The tenon's first layer is its two
    arms (off the shoulder), the bars between them a layer higher (they bridge)."""
    assert -(LEG.arm_len + LEG.slot / 2) - LEG.shoulder >= 1.5
    outline, tenon = LEG._cap_outline(), LEG._tenon()
    assert LEG.cap_part().volume + (outline & tenon).volume == pytest.approx(outline.volume, rel=1e-6)
    assert _one_valid_solid(LEG.cap_part())
    under = tenon & _box(-50, 50, -50, 50, -LEG.thick / 2 - 1, -LEG.thick / 2 + LEG.cap_out - 0.01)
    assert not under or under.volume < 1e-6
    shoulder = [f for f in outline.faces() if abs(f.center().Y - LEG.shoulder) > 1e-6]  # all but the shoulder's
    assert tenon.distance_to(Compound(shoulder)) > 0.75  # silicone all round it
    z0 = -LEG.thick / 2 + LEG.cap_out
    assert len((tenon & _box(-50, 50, -50, 50, z0, z0 + LEG.layer - 0.01)).solids()) == 2
    assert len((tenon & _box(-50, 50, -50, 50, z0 + LEG.layer + 0.01, z0 + 2 * LEG.layer)).solids()) == 1


def test_cap_is_drafted_and_rounded():
    """User, Dec 17: the cap narrower towards its end (it comes out of the mold), its edges rounded: the edge it stands
    on `cap_round`, the others `cap_edge`."""
    bb = LEG._cap_outline().bounding_box()
    assert bb.size.X == pytest.approx(LEG.width - 2 * LEG.cap_inset)
    end = LEG._cap_outline() & _box(-50, 50, -LEG.length, -LEG.length + 0.01, -50, 50)
    assert end.bounding_box().max.Z < LEG.thick / 2 - LEG.end_inset + 1e-6  # the inner face drafted
    assert end.bounding_box().size.X < LEG.width - 2 * LEG.end_inset - 0.6  # the end's edges rounded (0.01 into a 0.5 round: 0.38 in)
    assert LEG.end_inset > LEG.cap_inset


def test_leg_mold():
    """The leg stands in the mold without touching it (its shoulder on the rim), the cap fills the cavity; the rim
    has notches (the silicone the leg pushes out runs off) away from the guide wall; arms beside the leg's sides
    centre it (user, Dec 17)."""
    mold = LEG.mold(n=1)
    assert _one_valid_solid(mold) and mold.bounding_box().min.Z == pytest.approx(0)
    at = Pos(0, 0, mold.bounding_box().min.Z + 1.2) * LEG.in_mold()  # the floor 1.2
    hit = mold & (at * LEG.body())
    assert hit is None or hit.volume < 1e-6
    hit = mold & (at * LEG.cap_part())
    assert hit is None or hit.volume < 1e-6
    shoulder = at * _box(-LEG.width / 2, LEG.width / 2, LEG.shoulder, LEG.shoulder + 0.05, -LEG.thick / 2, LEG.thick / 2)
    rim = Pos(0, 0, -0.05) * shoulder & mold  # just under the shoulder: the rim
    assert rim and rim.volume > 0
    h = 1.2 + LEG.cap + LEG.tenon  # the rim's top
    w = LEG.width / 2 - LEG.cap_inset
    y0 = -(LEG.thick / 2 - LEG.cap_inset)
    for x in (-w / 2, 0, w / 2):
        assert not mold.is_inside(Vector(x, y0 - 0.5, h - 0.3))  # a notch in the rim, away from the guide wall
    assert mold.is_inside(Vector(w / 4, y0 - 0.5, h - 0.3))  # the rim between them
    for sx in (-1, 1):  # the arms: 0.15 from the leg's sides, over the rim
        assert mold.is_inside(Vector(sx * (LEG.width / 2 + 0.3), 0, h + 3))
        assert not mold.is_inside(Vector(sx * (LEG.width / 2 + 0.05), 0, h + 3))


def test_strip_mold():
    """Each cavity is the strip as in the case: its face on the desk on the cavity's floor, the tabs' back at the brim
    (user, Dec 17: no shelves over the tabs)."""
    mold = S.mold(n=1)
    assert _one_valid_solid(mold)
    bb = mold.bounding_box()
    cavity = Pos(0, 0, bb.max.Z - S.inside - S.tab_h) * S.part()
    assert (mold & cavity) is None or (mold & cavity).volume < 1e-6
    assert (cavity.bounding_box().max.Z) == pytest.approx(bb.max.Z)
    over = Pos(0, 0, 0.5) * cavity & mold  # nothing over the cavity: it comes straight out
    assert over is None or over.volume < 1e-6


def test_pegs_turn_free_in_their_holes():
    assert _into_case(LEG._pegs(), 0) < 1e-6


def test_click_seats_closed_and_open_and_rides_between():
    """The ridge sits in a notch at closed and at open, pressed `seat` in (no play); between them the arc presses it
    `ride` in: much more of it in the case there."""
    ridge = LEG._ridge()
    seated = [_into_case(ridge, a) for a in (0, LEG.open_angle)]
    riding = [_into_case(ridge, a) for a in (20, 45, 70)]
    assert all(0 < v < 0.5 for v in seated)
    assert min(riding) > 2 * max(seated)


def test_click_pushes_the_open_leg_onto_its_stop():
    """User, Dec 19 (the third coupon): the open leg rocked. The open notch is past the stop: at open the ridge is
    pressed in more than seated, less and less towards the notch (it pushes the leg open, onto the stop), more
    towards closing."""
    ridge, t = LEG._ridge(), LEG.open_angle
    at, beyond, back = (_into_case(ridge, a) for a in (t, t + LEG.notch_past, t - 2.0))
    assert LEG.notch_past > 0 and beyond < at < back


def test_coupon():
    block = coupon(S, LEG)
    assert _one_valid_solid(block)
    w, a = LEG.wall, LEG.axis_z
    at = coupon_strip_at(S, LEG).position.Y

    def arc(angle, r, x=0.0):  # a point about the axis: degrees from +y towards +z
        t = math.radians(angle)
        return (x, r * math.cos(t), a + r * math.sin(t))

    rr = (LEG.track_r + LEG.ridge_r) / 2
    expected = {  # point -> material?
        (w + 0.5, 0, a): False,  # a hole
        (w + 0.5, 0, a + 2.1): False,  # its teardrop roof
        (w + 0.3, 0, 0.1): True,  # no lead-in under the hole (user, Dec 19: the leg goes in at an angle)
        (w + 0.3, 0, 0.7): True,  # the wall under the hole
        (0, 2.9, 0.1): True,  # behind the stop
        arc(60, rr): True,  # the arc's corner, over the ridge
        arc(60, rr, LEG.wall - 0.5): False,  # beside it the pocket as before
        arc(45, rr): True,  # the arc the ridge rides on
        arc(0, rr): False,  # the notch closed (the rear face)
        arc(LEG.open_angle, rr): False,  # the notch open (the ceiling)
        (0, -LEG.front - 1.0, 0.5): False,  # the finger's scoop
        (0, -LEG.front - LEG.finger[1] - 0.6, 0.5): True,  # past it
        (LEG.finger[0] / 2 + 0.1, -LEG.front - 0.1, 0.5): False,  # its edges at the pocket's front rounded (user, Dec 19)
        (-LEG.finger[0] / 2 - 0.1, -LEG.front - 0.1, 0.5): False,
        (LEG.finger[0] / 2 + 0.1, -LEG.front - LEG.finger_round - 0.2, 0.5): True,  # past the round
        (0, at, 0.5): False,  # the strip's mouth
        (0, at + S.width / 2 - 0.05, 0.5): True,  # a hook
        (S.length / 2 + 2, at, 0.7): True,  # the lip under a tab
        (S.length / 2 + 2, at, 2.0): False,  # the tabs' room
        (S.length / 2 + 2, at, S.room_top + 0.2): True,  # the ceiling over it
    }
    wrong = {p: m for p, m in expected.items() if block.is_inside(Vector(*p)) != m}
    assert not wrong


def test_leg_with_tpu_cap():
    """User, Dec 17: until the silicone comes, the cap printed in TPU with the leg: two bodies, touching."""
    bodies = LEG.printed(cap=True)
    assert set(bodies) == {"part", "cap"} and all(_one_valid_solid(b) for b in bodies.values())
    both = bodies["part"] & bodies["cap"]
    assert both is None or both.volume < 1e-6
    assert min(b.bounding_box().min.Z for b in bodies.values()) == pytest.approx(0, abs=1e-6)


def test_coupon_hole_walls():
    """As at the right rear corner: the hole opens at -x (into the CB's room), 0.95 of case past it at +x."""
    block = coupon(S, LEG, hole_walls=(-0.1, 0.95))
    assert _one_valid_solid(block)
    bottom = LEG.wall + LEG.peg_in + LEG.hole_gap
    bb = block.bounding_box()
    assert bb.max.X == pytest.approx(bottom + 0.95) or bb.max.X > bottom + 0.95  # the strip's block may be longer
    assert not block.is_inside(Vector(-bottom + 0.05, 0, LEG.axis_z))  # the hole, open
    assert block.is_inside(Vector(bottom + 0.5, 0, LEG.axis_z))  # the wall past it


@pytest.mark.slow
def test_unfolding_swept():
    """User, Dec 17: can the leg catch on the pocket's front edge as it unfolds? Its outline with the cap, swept from
    folded to open (solidsweep, exact), meets the coupon nowhere."""
    from build123d import Axis
    from solidsweep import solid_revolve

    from rethink_case.legs import _rod

    # but within 3.0 of the axis (it stays within that as it turns: test_leg_swings_in_its_pocket_onto_the_stop): the
    # axis through the side faces is a partial turn solidsweep refuses (Dec 17, 0.2.0)
    shape = LEG.pose(0) * (LEG._outline(LEG.shoulder, 0) + LEG._cap_outline() - _rod("x", 3.0, -10, 10))
    swept = solid_revolve(shape, Axis((0, 0, LEG.axis_z), (1, 0, 0)), LEG.open_angle)
    hit = swept & coupon(S, LEG)
    assert hit is None or hit.volume < 1e-4
    assert swept.bounding_box().min.Y > -LEG.front + 0.2
