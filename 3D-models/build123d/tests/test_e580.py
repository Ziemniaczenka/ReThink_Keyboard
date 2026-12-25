"""The E580 (a stand-in keyboard, Dec 25, 2026) and the split of a case too long for the printer (split.py)."""

import pytest
from build123d import Box, Part, Pos

from rethink_case.cases import e480_case as small
from rethink_case.cases.e580_case import COUPON, MODEL, SEAM, e580_case, e580_split
from rethink_case.keyboards.e480_keyboard import e480
from rethink_case.keyboards.e580_keyboard import NUMPAD, SHIFT, WIDTH, e580
from rethink_case.split import Key, Tongue

BIG = 1000.0


def left_of(shape, x: float) -> Part:
    """What of the shape is left of x."""
    return Part((shape & Pos(x - BIG / 2, 0, 0) * Box(BIG, BIG, BIG)).wrapped)


def difference(a, b) -> float:
    return sum(0.0 if (rest := p - q) is None else rest.volume for p, q in ((a, b), (b, a)))


def test_e580_keyboard():
    """NUMPAD wider than the E480's, the same left of it."""
    kb, other = e580().body(), e480().body()
    a, b = kb.bounding_box(), other.bounding_box()
    assert kb.is_valid and len(kb.solids()) == 1
    assert a.size.X == pytest.approx(b.size.X + NUMPAD) and a.max.X == pytest.approx(WIDTH / 2) and a.size.Y == pytest.approx(b.size.Y)
    assert difference(left_of(kb, 90.0 + SHIFT), Pos(SHIFT, 0, 0) * left_of(other, 90.0)) < 1e-2


def test_e580_layout():
    """The boards and the battery where the E480's are, from the plate's left edge."""
    here, there = small.layout(MODEL), small.layout(small.MODEL)
    for name in ("ab_at", "cb_at"):
        assert (here[name].position - there[name].position).X == pytest.approx(SHIFT)
        assert here[name].position.Y == pytest.approx(there[name].position.Y) and here[name].position.Z == pytest.approx(there[name].position.Z)
    assert here["battery"] == pytest.approx((there["battery"][0] + SHIFT, *there["battery"][1:]))


def test_split_key():
    """The key in its pocket: free, 0.05 at each shoulder: pulled further it holds."""
    key, x = Key(), 0.0
    part, pocket = key.part(), key.negative()
    assert part.is_valid and len(part.solids()) == 1 and difference(part & pocket, part) < 1e-6
    case = Pos(0, 0, -5) * Box(60, 40, 10) - pocket
    left, right = (Part((case & Pos(s * 50, 0, 0) * Box(100, 100, 100)).wrapped) for s in (-1, 1))
    for piece, s in ((left, -1), (right, 1)):
        assert (free := (Pos(s * (key.pull - 0.01), 0, 0) * piece) & part) is None or free.volume < 1e-6
        assert ((Pos(s * (key.pull + 0.1), 0, 0) * piece) & part).volume > 1.0
    assert ((Pos(x, 0, 3.0) * part) & case) is None or ((Pos(x, 0, 3.0) * part) & case).volume < 1e-6  # out, straight up


def test_split_tongue():
    """The tongue in its groove: 0.1 at right angles to its slopes, more at its top."""
    t = Tongue()
    ridge, groove = t.ridge(0.0, -10.0, 10.0), t.ridge(0.0, -10.0, 10.0, grown=True)
    out = Part((ridge & Pos(-50, 0, 0) * Box(100, 100, 100)).wrapped)
    assert difference(out & groove, out) < 1e-6
    wall = Pos(-5, 0, t.z) * Box(10, 40, 12) - groove
    assert out.distance_to(wall) == pytest.approx(t.gap, abs=0.01)


@pytest.mark.slow
def test_e580_as_the_e480():
    """The case left of the last tab: the E480's, moved."""
    at = 85.0
    a, b = left_of(e580_case().body, at + SHIFT), Pos(SHIFT, 0, 0) * left_of(small.e480_case().body, at)
    strip = Pos(70.0, -146.0, -7.0) * Box(60.0, 12.0, 5.0)  # the front strip at the seam's left: moved
    assert difference(a - strip, b - strip) < 1.0


@pytest.mark.slow
def test_e580_split():
    split = e580_split()
    assert split.problems() == []
    main, numpad = split.pieces
    assert main.bounding_box().size.X < 300.0  # both nozzles reach it: the supports' PLA is on the second
    for part in split.coupon(SEAM, *COUPON):
        assert len(part.solids()) == 1 and part.is_valid
