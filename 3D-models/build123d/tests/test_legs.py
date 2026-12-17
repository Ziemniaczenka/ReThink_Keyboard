"""The legs (rethink_case/legs.py, plan H1): the TPU strip and its slot, the folding leg and its pocket, the coupon.
With the T420's values (cases/t420.py)."""

import math
from dataclasses import replace

import pytest
from build123d import Vector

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
    assert _one_valid_solid(leg.body()) and _one_valid_solid(leg.pad_part())
    assert (leg.body() & leg.pad_part()) is None or (leg.body() & leg.pad_part()).volume < 1e-6  # they only touch


def test_leg_folded_flush_open_reaches():
    leg = LEG.body() + LEG.pad_part()
    folded = (LEG.pose(0) * leg).bounding_box()
    assert folded.min.Z == pytest.approx(0, abs=1e-6) and folded.max.Z == pytest.approx(LEG.thick, abs=1e-6)
    opened = (LEG.pose(LEG.open_angle) * leg).bounding_box()
    assert opened.min.Z == pytest.approx(-LEG.reach, abs=1e-3)


def _into_case(shape, angle):
    """How much of `shape` (in L), the leg turned `angle`, is in the case (over the underside, not in the pocket)."""
    inside = (LEG.pose(angle) * shape) & _box(-50, 50, -50, 50, 0, 30)
    out = inside - LEG.negative() if inside else None
    return out.volume if out else 0.0


def test_leg_swings_in_its_pocket_onto_the_stop():
    """Folded to open, the leg (but its pegs, turning in their holes, and the click's ridge) never meets the case; a
    degree past open it does: the stop."""
    for angle in [0, 15, 30, 45, 60, 75, 90, LEG.open_angle]:
        assert _into_case(LEG.plain(), angle) < 1e-4, angle
    assert _into_case(LEG.plain(), LEG.open_angle + 1) > 0.1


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
        (w + 0.3, 0, 0.1): False,  # the lead-in
        (w + 0.3, 0, 0.7): True,  # the wall under the hole over the lead-in
        (0, 2.9, 0.1): True,  # behind the stop
        arc(60, rr): True,  # the arc's corner, over the ridge
        arc(60, rr, LEG.wall - 0.5): False,  # beside it the pocket as before
        arc(45, rr): True,  # the arc the ridge rides on
        arc(0, rr): False,  # the notch closed (the rear face)
        arc(LEG.open_angle, rr): False,  # the notch open (the ceiling)
        (0, -LEG.front - 1.0, 0.5): False,  # the finger's scoop
        (0, -LEG.front - LEG.finger[1] - 0.6, 0.5): True,  # past it
        (0, at, 0.5): False,  # the strip's mouth
        (0, at + S.width / 2 - 0.05, 0.5): True,  # a hook
        (S.length / 2 + 2, at, 0.7): True,  # the lip under a tab
        (S.length / 2 + 2, at, 2.0): False,  # the tabs' room
        (S.length / 2 + 2, at, S.room_top + 0.2): True,  # the ceiling over it
    }
    wrong = {p: m for p, m in expected.items() if block.is_inside(Vector(*p)) != m}
    assert not wrong
