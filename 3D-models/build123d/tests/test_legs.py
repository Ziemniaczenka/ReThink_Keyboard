"""The legs (rethink_case/legs.py, plan H): the strip and its slot, the folding leg and its pocket, the coupon, the molds.
With the values every case uses (legs.py: STRIP, FOLDING_LEG)."""

import math

import pytest
from build123d import Compound, GeomType, Pos, Vector

from rethink_case.legs import FOLDING_LEG, STRIP, _box, coupon, coupon_strip_at, silicone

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
    assert bottom.volume == pytest.approx(((S.length + 2 * S.tab) * S.width - (4 - math.pi) * S.corner**2) * 0.01, rel=1e-3)


def test_strip_corners_rounded():
    """User, Dec 21: small rounds at its corners: the pad's and the tabs' (seen from below); its slot has room for them."""
    upright = [e for e in S.part().edges() if e.geom_type == GeomType.CIRCLE and e.radius == pytest.approx(S.corner)]
    assert S.corner > 0 and len(upright) >= 16  # 8 corners, above and below


def test_leg_bodies_are_valid():
    leg = LEG
    assert _one_valid_solid(leg.body()) and _one_valid_solid(leg.cap_part())
    assert (leg.body() & leg.cap_part()) is None or (leg.body() & leg.cap_part()).volume < 1e-6  # they only touch


def test_leg_folded_flush_open_reaches():
    leg = LEG.body() + LEG.cap_part()
    folded = (LEG.pose(0) * leg).bounding_box()
    assert folded.min.Z == pytest.approx(0, abs=1e-6) and folded.max.Z == pytest.approx(LEG.thick + LEG.foot_out, abs=1e-6)
    opened = (LEG.pose(LEG.open_angle) * leg).bounding_box()
    assert opened.min.Z == pytest.approx(LEG.axis_z - LEG.length * math.cos(math.radians(LEG.past)) + LEG.thick / 2 * math.sin(math.radians(LEG.past)), abs=0.05)  # the edge of its outer face


def test_open_sole_lies_on_the_desk():
    """User, Dec 21: open further (105°). The desk touches the front strips (strip_out under the underside, `span` in front
    of the hinge) and tilts `tilt`: the open cap's whole sole lies in that plane, and nothing of the leg under it."""
    assert LEG.open_angle == pytest.approx(105.0) and LEG.lean == pytest.approx(20.0)
    leg = LEG.pose(LEG.open_angle)
    t = math.radians(LEG.tilt)

    def under(p):  # how far a point (U) is over the desk
        return (p.Z + LEG.strip_out + (p.Y + LEG.span) * math.tan(t)) * math.cos(t)

    cap = [under(v) for v in (leg * LEG.cap_part()).vertices()]
    assert min(cap) == pytest.approx(0, abs=1e-3)
    assert min(under(v) for v in (leg * LEG.body()).vertices()) > LEG.cap - 0.01  # silicone all under the PETG
    soles = [f for f in (leg * LEG.cap_part()).faces() if f.geom_type == GeomType.PLANE and all(abs(under(v)) < 1e-3 for v in f.vertices())]
    assert sum(f.area for f in soles) > 50.0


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
    assert LEG.peg_in >= 2.0 and LEG.chamfer == 0  # user, Dec 21: longer, no chamfers
    assert LEG.peg_in / 2 < LEG.slot < LEG.peg_in - 0.3
    strain = 1.5 * LEG.slot * LEG.arm / LEG.arm_len**2  # a cantilever bent at its end, as far as its slot lets it
    assert strain < 0.026


def test_cap_is_cast_on_a_tenon():
    """The slots end before the tenon's root; the cap wraps the tenon on every side but its root, goes through its
    slot and behind its head, and into the groove round its root (user, Dec 21: the cap's short edges could be lifted
    and torn off: now its edge there is under the leg's skin)."""
    assert -(LEG.arm_len + LEG.slot / 2) - (LEG.shoulder + LEG.tuck[0]) >= 1.5  # to the tuck's bottom (user, Dec 21)
    cap, tenon = LEG.cap_part(), LEG._tenon()
    assert _one_valid_solid(cap)
    outside = [f for f in LEG._cap_outline().faces() if abs(f.center().Y - LEG.shoulder) > 1e-6]  # all but the root's
    head = tenon & _box(-50, 50, -50, LEG.shoulder - 0.01, -50, 50)
    assert head.distance_to(Compound(outside)) > 0.95  # silicone all round it
    y = LEG.shoulder - LEG.tenon / 2
    x0, x1, y0, y1, _ = LEG.hole  # one slot (user, Dec 21: tearing off in the small windows): back to the tuck's bottom
    assert y1 == pytest.approx(LEG.shoulder + LEG.tuck[0]) and y1 == pytest.approx(-13.173, abs=1e-3) and y0 == pytest.approx(-16.923, abs=1e-3)
    section = LEG.cap_part() & _box(x0, x1, y0, y1, -0.01, 0.01)
    assert section.volume / 0.02 > 13.0  # (14.2 till Dec 23, 2026: the mold's step 0.3) the silicone in it: the two windows had 7.5 mm2
    assert (LEG.head - LEG.neck[1]) - x1 == pytest.approx(2.5)  # the PETG beside it: wide enough for wave overhangs
    for x in (x0 + 0.1, 0, x1 - 0.1):
        assert cap.is_inside(Vector(x, y, 0))  # through it
    for s in (-1, 1):
        assert cap.is_inside(Vector(s * (LEG.head - LEG.neck[1] / 2), LEG.shoulder - LEG.neck[0] / 2, 0))  # behind the head
        # the short edges: silicone in the groove, the leg's skin outside it
        x = s * (LEG.width / 2 - LEG.tuck[1])
        assert cap.is_inside(Vector(x - s * 0.1, LEG.shoulder + LEG.tuck[0] / 2, 0))
        assert LEG.body().is_inside(Vector(x + s * 0.1, LEG.shoulder + LEG.tuck[0] / 2, 0))


def test_cap_outline_steps_in_for_the_mold():
    """`cap_inset` inside the leg at its sides and inner face: there the mold seals. Flush with its outer face (the
    mold's open top, scraped). Its other edges rounded, the tip's too (user, Dec 21)."""
    outline = LEG._cap_outline()
    bb = outline.bounding_box()
    assert bb.size.X == pytest.approx(LEG.width - 2 * LEG.cap_inset)
    assert bb.min.Z == pytest.approx(-LEG.thick / 2) and bb.max.Z == pytest.approx(LEG.foot_top - LEG.cap_inset)
    assert not outline.is_inside(Vector(bb.max.X - 0.1, -LEG.middle_length + 0.1, 0))  # the tip's corners
    assert len([f for f in outline.faces() if f.geom_type == GeomType.CYLINDER]) == 5  # 2 corners, 3 edges of the inner face


def test_leg_mold():
    """User, Dec 21: the mold opens towards the leg's outer face: the leg lies in it upside down from how it prints, that
    face and the cap's level with the mold's flat top (scraped); its step lies on the leg's shoulder at the sides and below
    (the seal); leg and cap come straight up out of it. Dec 23: the pegs in slots set how far in it lies, the click's
    ridge in a notch behind the round end holds it down (the ribs wore off); a hole under it to push it out."""
    mold, at = LEG.mold(n=1), LEG.in_mold()
    assert _one_valid_solid(mold) and mold.bounding_box().max.Z == pytest.approx(0)
    leg, cap = at * LEG.body(), at * LEG.cap_part()
    assert cap.bounding_box().max.Z == pytest.approx(0, abs=1e-6) and leg.bounding_box().max.Z == pytest.approx(0, abs=1e-6)
    squeezed = mold & leg
    assert 0 < squeezed.volume < 0.5 and squeezed.bounding_box().max.Y < -LEG.track_r + 0.6  # the ridge's seat only
    assert LEG.cap_inset >= 0.3  # the step: 0.15 was pushed past
    hit = mold & cap
    assert hit is None or hit.volume < 1e-4
    # just off the root towards the foot: the step, at the sides and below the cap
    i, w, z1, y = LEG.cap_inset / 2, LEG.width / 2, LEG.foot_top, LEG.shoulder - 0.05
    for x, z in ((w - i, 0), (-w + i, 0), (0, z1 - i), (-4, z1 - i)):
        assert mold.is_inside((at * Pos(x, y, z)).position), (x, z)
    for up in (0.5, 2.0, 5.0):  # straight up: no undercut
        hit = mold & (Pos(0, 0, up) * cap)
        assert hit is None or hit.volume < 1e-3, up
    pegs = at * LEG._pegs()
    hit = mold & pegs
    assert hit is None or hit.volume < 1e-6
    for dy in (0.2, -0.2):  # held along the leg by their slots, both ways
        assert (mold & (Pos(0, dy, 0) * pegs)).volume > 0.1, dy
    assert (mold & (Pos(0, 0, 0.8) * leg)).volume > squeezed.volume + 0.1  # coming up, the ridge has to snap out
    assert not mold.is_inside(Vector(0, -LEG.shoulder / 2 + 0.5, mold.bounding_box().min.Z + 0.3))  # the push-out hole
    # every cavity's floor is under open air: it prints open up without overhangs
    assert not [f for f in mold.faces() if f.normal_at().Z < -0.01 and f.center().Z > mold.bounding_box().min.Z + 1e-3 and f.area > 1.0]
    for n in (2, 4):
        printed = LEG.mold_printed(n)
        assert _one_valid_solid(printed) and printed.bounding_box().min.Z == pytest.approx(0, abs=1e-6)


def test_silicone_needed(capsys):
    """User, Dec 21: how much silicone the molds need, in the console."""
    assert silicone({"caps": (2, 300.0), "strips": (5, 800.0)}, spare=0.5) == pytest.approx((0.6 + 4.0) * 1.5)
    assert "4.60 ml" in capsys.readouterr().out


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
        (0, 3.35, 0.1): True,  # behind the stop
        arc(60, rr): True,  # the arc's corner, over the ridge
        arc(60, rr, LEG.wall - 0.5): True,  # from wall to wall (user, Dec 23, 2026: straight bridges, no waves needed)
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
    parts = LEG.printed()
    assert set(parts) == {"part", "supports"}  # the silicone's leg: enforcers under its tenon and its pegs (user, Dec 28, 2026)
    found = [s.bounding_box() for s in parts["supports"].solids()]
    assert len(found) == 3 and all(b.min.Z == pytest.approx(0) for b in found)
    for b in (b for b in found if b.size.X < 3.0):  # a peg's: from the bed into it, from the arm to its end
        assert abs(b.center().X) > LEG.width / 2 and b.max.Z > LEG.thick / 2 - LEG.peg / 2 + LEG.peg_flat + 0.4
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
