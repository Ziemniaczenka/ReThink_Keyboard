"""The E580 (a stand-in keyboard, Dec 25, 2026) and the split of a case too long for the printer (split.py)."""

from functools import cached_property
from types import SimpleNamespace

import pytest
from build123d import Axis, Box, Part, Plane, Pos, Polyline, Spline, extrude, make_face

from rethink_case.cases import e480_case as small
from rethink_case.cases.e580_case import COUPON, MODEL, SEAM, e580_case, e580_split
from rethink_case.keyboards.e480_keyboard import e480
from rethink_case.keyboards.e580_keyboard import NUMPAD, SHIFT, WIDTH, e580
from rethink_case.split import Key, Split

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


class Slab:
    """What Split needs of a case, quickly: the E580's section at the seam (a curve through points of its palm rest's), 60 long."""

    extent = (81.0, 141.0, -150.7, 21.0)
    top = 4.5
    FRONT = [(-149.7, -8.7), (-150.7, -7.7), (-150.7, -4.0), (-146.0, -0.24), (-142.0, 1.09), (-136.0, 2.31), (-130.0, 3.0), (-122.15, 3.3)]
    REAR = [(20.0, 4.5), (21.0, 3.5), (21.0, -7.7), (20.0, -8.7)]
    POCKET = [(-122.15, 3.3), (-122.15, 2.0), (-122.75, 2.0), (-122.75, 1.05), (-122.15, 1.05), (-122.15, -0.05), (1.95, -0.05), (1.95, 3.3), (-1.27, 3.58), (-0.35, 4.5)]

    def _slab(self, points) -> Part:
        """From the palm rest's end round to its start at the front, straight; then its curve."""
        palm = self.FRONT[2:]
        outline = [Spline(*palm), Polyline(palm[-1], *points, *self.REAR, *self.FRONT[:3])]
        return Part(extrude(Plane((81, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * make_face(outline), amount=60).wrapped)

    @cached_property
    def body(self) -> Part:
        return self._slab(self.POCKET[1:])

    @cached_property
    def block(self) -> Part:
        return self._slab([(-58.25, 3.3), (-58.25, 4.5)])

    keyboard = SimpleNamespace(keepout=lambda: Pos(111, (1.95 - 122.6) / 2, 1.6) * Box(60, 1.95 + 122.6, 3.3))

    def bottom_z(self, x, y) -> float:
        return -8.7

    def crop(self, x0, x1, y0, y1, printed=True) -> Part:
        return Part((self.body & Pos((x0 + x1) / 2, (y0 + y1) / 2, 0) * Box(x1 - x0, y1 - y0, 100)).wrapped)


@pytest.fixture(scope="module")
def slab() -> Split:
    return Split(Slab(), (SEAM,))


def meets(a, b) -> float:
    return 0.0 if (both := a & b) is None else both.volume


def test_split_key():
    """The key in its pocket: free, 0.05 square to each shoulder: pulled further it holds."""
    key, x = Key(), 0.0
    part, pocket = key.part(), key.negative()
    assert part.is_valid and len(part.solids()) == 1 and difference(part & pocket, part) < 1e-6
    case = Pos(0, 0, -5) * Box(60, 40, 10) - pocket
    left, right = (Part((case & Pos(s * 50, 0, 0) * Box(100, 100, 100)).wrapped) for s in (-1, 1))
    play = key.pull * 2**0.5
    for piece, s in ((left, -1), (right, 1)):
        assert meets(Pos(s * (play - 0.01), 0, 0) * piece, part) < 1e-6
        assert meets(Pos(s * (play + 0.1), 0, 0) * piece, part) > 0.5
    assert meets(Pos(x, 0, 3.0) * part, case) < 1e-6  # out, straight up


def test_split_joint(slab):
    """The pieces: one solid each, nothing in a room, the keys and dowels in their places."""
    assert slab.problems() == []
    assert len([k for k in slab.loose() if "key" in k]) == len(SEAM.keyed) == 9


def test_split_slides_along_x_only(slab):
    """The teeth: together and apart along X; held in Y, Z and on both diagonals (one lean only would slide along its slope)."""
    left, right = slab.pieces
    for out in (0.0, 0.5, 2.0, 5.0, 9.0):
        assert meets(left, Pos(out, 0, 0) * right) < 1e-3
    far = 0.3
    for y, z in ((far, 0), (-far, 0), (0, far), (0, -far), (far, far), (far, -far), (-far, far), (-far, -far)):
        assert meets(left, Pos(0, y, z) * right) > 5.0, (y, z)


def test_split_no_light(slab):
    """The shadow line: with the pieces 0.1 apart no straight line goes through the seam, up or along Y, where it's seen."""
    left, right = slab.pieces
    parts = [left, Pos(0.1, 0, 0) * right, *slab.loose().values()]

    def blocked(at, way) -> bool:
        return any(part.find_intersection_points(Axis(at, way)) for part in parts)

    for k in range(12):
        x = SEAM.x + SEAM.reveal * (0.9 * k / 11 - 0.45)  # what's seen in the line
        for y in [-149.0 + 1.5 * n for n in range(113)]:  # up through the case
            assert blocked((x, y, -50.0), (0, 0, 1)), (x, y)


def test_split_teeth_hidden_from_below(slab):
    """User's sketch, Dec 25: up through the shadow line at the bottom only the right piece's shelf is seen, at one depth, no tooth."""
    left, right = slab.pieces
    front, rear = SEAM.shelves(-8.7 + SEAM.over_shelf)[-1]
    for k in range(60):
        y = front + 0.3 + (rear - front - 0.6) * k / 59
        for x in (SEAM.x - 0.2, SEAM.x + 0.1, SEAM.x + 0.2):
            up = Axis((x, y, -20.0), (0, 0, 1))
            assert min(p.Z for p, _ in right.find_intersection_points(up)) == pytest.approx(-8.7 + SEAM.rim, abs=1e-4), (x, y)
            assert min((p.Z for p, _ in left.find_intersection_points(up)), default=9.0) > -8.7 + SEAM.over_shelf - 1e-4


def test_split_flush(slab):
    """User, Dec 25: the teeth touch: at their ends, the shelf's too, in one plane on each side, and where they lie on the shelf; only the
    shadow line doesn't."""
    left, right = slab.pieces
    back = Pos(0.01, 0, 0) * left  # 0.01 into the right piece: over all the teeth's ends and the shelf's
    assert meets(back, right) > 0.01 * 400
    assert meets(left, right) < 1e-3
    assert meets(Pos(0, 0, -0.01) * left, right) > 0.01 * 200  # the left teeth on the shelf
    outer = slab._band(SEAM, 0.0, SEAM.skin, SEAM.x - SEAM.reveal / 2, SEAM.x + SEAM.reveal / 2)
    assert meets(outer, left) + meets(outer, right) < 1e-3


def test_split_one_level(slab):
    """User, Dec 25: no two levels 0.1 or so apart, on the teeth or beside the shadow line: no strip that narrow between two edges but
    in the dowels' sockets (SnapShroom's) and where the palm rest's curve is cut (two short pieces of it)."""
    for piece in slab.pieces:
        for f in piece.faces():
            c, narrow = f.center(), 2 * f.area / sum(e.length for e in f.edges())
            if abs(c.X - SEAM.x) > SEAM.deep + 0.5 or any(abs(c.Y - y) < 4.9 for _, y, _ in SEAM.dowels) or not f.geom_type.name == "PLANE":
                continue
            assert narrow > SEAM.gap + 0.05, (c, narrow)


def test_split_lip_over_the_dowels(slab):
    """User, Dec 25: no exception at the front dowel: the lip goes over and under both, the pins clear of it."""
    lip = slab.lip(SEAM)
    for name, pin in slab.loose().items():
        if "key" not in name:
            assert pin.distance_to(lip) > 0.2, name
    for _, y, z in SEAM.dowels:
        for way in (1, -1):
            assert lip.find_intersection_points(Axis((SEAM.x - 1.0, y, z), (0, 0, way))), (y, way)


def test_split_skin(slab):
    """User, Dec 25: 1.2 of case at least over the joint (0.8 before): nothing of it nearer to the outside, but the shadow line itself."""
    outer = slab._band(SEAM, 0.0, 1.2 - 1e-3, SEAM.x - 20.0, SEAM.x + 20.0)
    for side in (-1, 1):
        for name, cut in (slab.cuts(SEAM, side) | slab.negatives(SEAM, side)).items():
            if name != "shadow line":
                assert meets(cut, outer) < 1e-3, (side, name)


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
    coupon = split.coupon(SEAM, *COUPON)
    for name in ("left side", "right side"):
        assert len(coupon[name].solids()) == 1 and coupon[name].is_valid
