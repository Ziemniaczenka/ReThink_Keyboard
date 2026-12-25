"""A case too long for the printer, in pieces that join along X (Dec 25, 2026; user: "propose how to split the kb in parts"; the fourth
version of the joint, the user's: chevron teeth, bow ties on them, a shelf that hides them from below; nothing of it printed). The finished
case (Case.body) is cut at each Seam's x and the joint worked into both faces. In K:

    teeth     chevrons: seen from above square teeth `deep` into each other on both sides of the seam; seen from the side their flanks
              stand at 60 degrees, in front of the middle leaning one way, behind it the other: the pieces slide together along X and go
              nowhere in Y or Z (leaning one way only they'd slide along the slope). Their ends touch the other piece: the stop
    shelf     (user's sketch, Dec 25) under all the teeth, on the right piece, whose teeth stand on it: from the shadow line only the
              shelf is seen, no tooth. Its end in one plane with the teeth's, touching too; the left piece's teeth lie on it. Under it
              the left piece's skin, as far as the shadow line. Supports under the shelf and in the left piece's slot for it
    keys      bow ties (seen from above, 45 degree shoulders), one over the end of each tooth, dropped into both pieces from above,
              under the keyboard, which keeps them in: they carry the pull when the keyboard is lifted by one end. Their play along X is
              the shoulders' gap x 1.41
    dowels    loose L SnapShroom double pins along X, their sockets at beta 0 in both faces: the best tested angle. "dowel": the long one
              (SnapShroom's plate 9, version 42: a shaft 6 long that fits closely, taller arms), which also puts the two faces level: where
              they show (rear strip, palm rest). "plain": the table's L. No pins on the pieces: a pin sticking out sideways would print in
              the air. Printed lying; plugged in with the flat side up
    reveal    a shadow line all round the outside, the bottom too, not under the keyboard: a small step doesn't show in it. Behind it no
              light comes through (user, Dec 25): a lip on the right piece, as thick as the shelf (at the bottom the two are one),
              reaches under the left one's skin. It goes over the front dowel too: there the main piece's socket is open to the lip's
              notch and the lip is its ceiling (user, Dec 25)
    gaps      (user, Dec 25: only the shadow line doesn't touch, one level everywhere) 0 at all ends along X and between the shelf and
              what lies on it; `gap` at the teeth's flanks, `lip_gap` between the lip and the skin, and under the lip on top, which
              hangs free while it prints
    skin      1.2 of case at least between the outside and the joint (user, Dec 25: over it the palm rest was 0.8)

pieces: the split's Parts, from the left. problems(): what doesn't work (a joint in a room, a piece too big for the printer).
"""

from dataclasses import dataclass, replace
from functools import cached_property

from build123d import Align, Axis, Box, Compound, Kind, Part, Plane, Pos, Rot, extrude, fillet, make_face, offset, Polyline

from rethink_case.case import Case
from rethink_case.checks import problems as faults_of

UP_FROM_BASE = (Align.CENTER, Align.CENTER, Align.MIN)
BIG = 400.0


def _yz(points, x0: float, x1: float) -> Part:
    """The outline (y, z) from x0 to x1."""
    return Part(extrude(Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * make_face(Polyline(*points, close=True)), amount=x1 - x0).wrapped)


def _and(a, b) -> Part | None:
    """What both have, None: nothing."""
    both = None if a is None or b is None else a & b
    return None if both is None or both.volume < 1e-6 else Part(both.wrapped)


def _minus(a, cuts) -> Part | None:
    cuts = [c for c in cuts if c is not None]
    return a if a is None or not cuts else Part((a - cuts).wrapped)


@dataclass(frozen=True)
class Key:
    """A bow tie, its middle at a tooth's end: half its length along X, etc."""

    half: float = 6.0
    neck: float = 2.0  # half of the narrow part's length; then 45 degrees out to head_w
    neck_w: float = 4.0
    head_w: float = 7.0
    height: float = 3.4
    top: float = -0.15  # z: 0.1 under the case's level under the plate
    pull: float = 0.05  # the gap at the shoulders, square to them (they pull), each; elsewhere `side`
    side: float = 0.15
    floor: float = 0.2
    pry: tuple[float, float] = (2.0, 3.6)  # the pocket longer at its left end: room for a screwdriver under the key's undercut

    def _outline(self, grow: float = 0.0, pull: float = 0.0):
        h, a, b = self.half + grow, self.neck_w / 2 + grow, self.head_w / 2 + grow
        n = self.neck + grow - pull * 2**0.5
        right = [(n, a), (n + b - a, b), (h, b), (h, -b), (n + b - a, -b), (n, -a)]
        return make_face(Polyline(*right, *[(-x, y) for x, y in reversed(right)], close=True))

    def part(self) -> Part:
        """At the origin of its place: its top at z 0."""
        body = extrude(self._outline(), amount=-self.height)
        body = fillet(body.edges().filter_by(Axis.Z).filter_by(lambda e: abs(abs(e.center().X) - self.half) < 1e-6), 0.6)
        nick = Pos(-self.half, 0, -self.height) * Rot(0, 45, 0) * Box(1.7, self.pry[1] - 0.6, 1.7)  # the screwdriver's
        return Part((body - nick).wrapped)

    def negative(self, up: float = 0.3) -> Part:
        body = extrude(Plane.XY.offset(-self.height - self.floor) * self._outline(self.side, self.pull), amount=self.height + self.floor + up)
        x = self.half + self.side
        pry = Pos(-x - self.pry[0] / 2 + 0.05, 0, -self.height - self.floor) * Box(self.pry[0] + 0.1, self.pry[1], self.height + self.floor + up, align=UP_FROM_BASE)
        return Part((body + pry).wrapped)


@dataclass(frozen=True)
class Tooth:
    """One tooth: `side` the piece it's on (+1 the right one: it stands out to the left). Its front and rear flank: y at height MID, and
    how they lean (y per z: 1 is "/" seen from +X, the front at the left). top: z it ends at (None: `rim` under the outside)."""

    side: int
    front: float
    rear: float
    lean: tuple[float, float]
    top: float | None = -0.05
    key: bool = True

    MID = -4.4  # no annotation: not a field

    def y(self, z: float, grow: float = 0.0) -> tuple[float, float]:
        """Its flanks at that height, `grow` out square to them."""
        a, b = self.lean
        return (self.front + a * (z - self.MID) - grow * (1 + a * a) ** 0.5, self.rear + b * (z - self.MID) + grow * (1 + b * b) ** 0.5)

    def prism(self, x0: float, x1: float, grow: float = 0.0, over: float = 0.0) -> Part:
        """From x0 to x1, from far under the case to its top (`over` higher)."""
        low, high = -12.0, 6.0 if self.top is None else self.top + over
        (a, b), (c, d) = self.y(low, grow), self.y(high, grow)
        return _yz([(a, low), (b, low), (d, high), (c, high)], x0, x1)


LEAN = 1 / 3**0.5  # y per z of a flank at 60 degrees to the bed (user, Dec 25: 60 if it's easier than 45: 1.9 of tooth beside each key
# instead of 1.0, gentler overhangs; 0.2 of play in Z instead of 0.14, the dowels hold that)


def chevron(front: float, rear: float, middle: float, n: int, lean_by: float = LEAN) -> tuple[Tooth, ...]:
    """n teeth (odd) from y front to rear at height MID, in turns on the right piece (the first and the last) and on the left, leaning away
    from the middle one going up; that one `middle` wide."""
    width, half = (rear - front - middle) / (n - 1), n // 2
    ys = [front + k * width for k in range(half + 1)] + [rear - k * width for k in range(half, -1, -1)]
    lean = [-lean_by] * (half + 1) + [lean_by] * (half + 1)
    return tuple(Tooth(1 if k % 2 == 0 else -1, ys[k], ys[k + 1], (lean[k], lean[k + 1])) for k in range(n))


@dataclass(frozen=True)
class Seam:
    x: float
    dowels: tuple[tuple[str, float, float], ...]  # "dowel" or "plain", y, z of its axis
    teeth: tuple[Tooth, ...]
    key: Key = Key()
    deep: float = 4.0  # the teeth, on each side of the seam: 8 into each other
    gap: float = 0.1  # square to the teeth's flanks: half off the tooth, half off its slot, so each flank is one plane across the seam
    reveal: float = 0.5  # the shadow line: wide (half in each piece; user, Dec 25: 1.0 before); as deep as the skin, in the right piece to the lip
    skin: float = 1.2  # the case outside the joint
    lip: float = 1.5  # past the seam
    shelf: float = 1.0  # the lip under the teeth, as far as they go: thick, the lip too
    lip_gap: float = 0.2  # between them and the skin; under the lip, but at the bottom: a layer

    @property
    def rim(self) -> float:
        """How far the lip, the shelf and the right piece's teeth stay under the outside: the skin over them and the gap."""
        return self.skin + self.lip_gap

    @property
    def over_shelf(self) -> float:
        """The shelf's top over the outside at the bottom: the left piece's teeth lie on it."""
        return self.rim + self.shelf

    def shelves(self, z: float, grow: float = 0.0) -> list[tuple[float, float]]:
        """The shelf's y from, to: under each row of teeth, its ends where their flanks (`grow` out) meet its top (z)."""
        rows: list[list[Tooth]] = []
        for t in sorted(self.teeth, key=lambda t: t.front):
            if rows and abs(rows[-1][-1].rear - t.front) < 1e-6:
                rows[-1].append(t)
            else:
                rows.append([t])
        return [(r[0].y(z, grow)[0], r[-1].y(z, grow)[1]) for r in rows]

    def tip_x(self, tooth: Tooth) -> float:
        return self.x - tooth.side * self.deep

    def key_at(self, tooth: Tooth) -> tuple[float, float]:
        """x, y of the tooth's key: at the tooth's end, in the middle of what's upright in it."""
        return self.tip_x(tooth), sum(tooth.y(self.key.top - (self.key.height + self.key.floor) / 2)) / 2

    @property
    def keyed(self) -> list[tuple[int, Tooth]]:
        return [(k, t) for k, t in enumerate(self.teeth, 1) if t.key]


def dowel_params(kind: str):
    """SnapShroom's L; "dowel": plate 9's version 42 (experimental there: "work, the lying one doesn't pivot, the force is nice")."""
    from snapshroom import SIZES

    return {"plain": SIZES["L"], "dowel": replace(SIZES["L"], arm_h=3.8, arm_t=1.0, shaft_l=6.0, shaft_gap=0.05)}[kind]


class Split:
    """A case in pieces at its seams (the module docstring)."""

    def __init__(self, case: Case, seams: tuple[Seam, ...]):
        self.case, self.seams = case, tuple(sorted(seams, key=lambda s: s.x))

    @cached_property
    def boxes(self) -> list[tuple[float, float, float, float]]:
        """Each piece's x0, x1, y0, y1 (Case.crop's): the seams, and past the case's outline."""
        x0, x1, y0, y1 = self.case.extent
        xs = [x0 - 5.0, *(s.x for s in self.seams), x1 + 5.0]
        return [(a, b, y0 - 5.0, y1 + 5.0) for a, b in zip(xs, xs[1:])]

    def _dowels(self, seam: Seam, side: int) -> list[tuple[str, Plane]]:
        """Each dowel's frame: Z into the piece on that side (+1 the right one, -1 the left), Y up."""
        return [(kind, Plane((seam.x, y, z), x_dir=(0, side, 0), z_dir=(side, 0, 0))) for kind, y, z in seam.dowels]

    # --- The joint's shapes (in K)
    def _section(self, seam: Seam):
        """The case's block cut at the seam."""
        found = self.case.block & Plane((seam.x, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        return max(found.faces(), key=lambda f: f.area)

    def _inside(self, seam: Seam, depth: float, x0: float, x1: float) -> Part:
        """What's more than `depth` under the block's outside, from x0 to x1."""
        # TANGENT: as INTERSECTION, which fails at some depths (1.4, 2.2) on the palm rest's curve
        face = offset(self._section(seam), -depth, kind=Kind.TANGENT) if depth else self._section(seam)
        return Part((Pos(x0 - seam.x, 0, 0) * extrude(face, amount=x1 - x0, dir=(1, 0, 0))).wrapped)

    def _band(self, seam: Seam, d0: float, d1: float, x0: float, x1: float) -> Part:
        """From d0 to d1 under the outside."""
        return Part((self._inside(seam, d0, x0, x1) - self._inside(seam, d1, x0 - 1.0, x1 + 1.0)).wrapped)

    def _shelf_z(self, seam: Seam) -> float:
        """The shelf's top."""
        return self.case.bottom_z(seam.x, 0.0) + seam.over_shelf

    def tooth(self, seam: Seam, tooth: Tooth, slot: bool = False) -> Part:
        """The tooth, its foot 0.5 into its piece; slot: what it needs in the other one, its end where the tooth's is."""
        root, end = seam.x + tooth.side * (0.0 if slot else 0.5), seam.tip_x(tooth)
        x0, x1 = min(root, end), max(root, end)
        prism = tooth.prism(x0, x1, seam.gap / 2 if slot else -seam.gap / 2, 0.15 if slot else 0.0)
        depth = seam.over_shelf if tooth.side < 0 else seam.skin if slot else seam.rim
        found = _and(prism, self._inside(seam, depth, x0 - 1.0, x1 + 1.0))
        if tooth.side > 0:  # it stands on the shelf
            found = _and(found, Pos(seam.x, 0, self._shelf_z(seam)) * Box(BIG, BIG, 100.0, align=UP_FROM_BASE))
        return found

    def lip(self, seam: Seam, notch: bool = False) -> Part:
        """The right piece's lip under the shadow line and the shelf under the teeth, 0.5 into it; notch: what they need in the left
        one (nothing at their ends and over the shelf: they touch). No lip over the keyboard's plate (1.2 of case there)."""
        g = seam.lip_gap if notch else 0.0
        x0, x1 = seam.x - seam.lip, seam.x + (0.0 if notch else 0.5)
        core = self._inside(seam, seam.over_shelf + g, x0 - 1.0, x1 + 1.0)
        ring = self._inside(seam, seam.rim - g, x0, x1) - core
        if notch:  # the core down to the shelf's top
            ring = ring - Pos(0, 0, -g) * core
        kb = self.case.keyboard.keepout().bounding_box()
        y0, y1 = kb.min.Y - 0.6 + g, kb.max.Y + 0.6 - g
        ring = _minus(ring, [Pos(seam.x, (y0 + y1) / 2, Tooth.MID + 50.0) * Box(20.0, y1 - y0, 100.0)])
        top = self._shelf_z(seam)
        under = _and(self._inside(seam, seam.rim - g, seam.x - seam.deep, x1), Pos(seam.x, 0, top - 50.0) * Box(BIG, BIG, 100.0))
        shelves = [_and(under, Pos(seam.x, (y0 + y1) / 2, 0) * Box(20.0, y1 - y0, 100.0)) for y0, y1 in seam.shelves(top, seam.gap / 2 if notch else -seam.gap / 2)]
        return Part((ring + shelves).wrapped)

    def negatives(self, seam: Seam, side: int) -> dict[str, Part]:
        """What the dowels and keys take from the piece on that side of the seam."""
        from snapshroom import SnapSocketNegative

        out = {}
        for k, (kind, frame) in enumerate(self._dowels(seam, side), 1):
            out[f"{kind} {k}"] = Part((frame.location * SnapSocketNegative(dowel_params(kind), 0.0)).wrapped)
        for k, tooth in seam.keyed:
            out[f"key {k}"] = Part((Pos(*seam.key_at(tooth), seam.key.top) * seam.key.negative()).wrapped)
        return out

    def cuts(self, seam: Seam, side: int) -> dict[str, Part]:
        """What the teeth, the lip and the shadow line take from it."""
        out = {f"slot {k}": self.tooth(seam, t, slot=True) for k, t in enumerate(seam.teeth, 1) if t.side != side}
        if side < 0:
            out["notch"] = self.lip(seam, notch=True)
        wide = seam.reveal / 2
        xs = (seam.x, seam.x + wide) if side > 0 else (seam.x - wide, seam.x)
        out["shadow line"] = self._band(seam, 0.0, seam.rim if side > 0 else seam.skin, *xs)
        return out

    def adds(self, seam: Seam, side: int) -> dict[str, Part]:
        out = {f"tooth {k}": self.tooth(seam, t) for k, t in enumerate(seam.teeth, 1) if t.side == side}
        return out | ({"lip": self.lip(seam)} if side > 0 else {})

    def helpers(self, seam: Seam, side: int) -> Part | None:
        """Support enforcers for the joint: under the lip and the shelf (`rim` over the bed), under the left piece's teeth and what
        else lies on them (between it and its skin, past that from the bed), and in a slot under the palm rest's skin. The lip on top and the skin over
        its notch (1.5 and 1.2 out) go without."""
        from rethink_case.printing import INTO

        slabs = []
        reach = seam.deep + 0.3
        low = Pos(seam.x, 0, Tooth.MID - 50.0) * Box(BIG, BIG, 100.0)
        if side > 0:
            slabs.append(_and(self._band(seam, 0.0, seam.rim + INTO, seam.x - reach, seam.x + seam.reveal / 2), low))
        else:
            under = _and(self._band(seam, 0.0, seam.over_shelf + INTO, seam.x - seam.deep, seam.x + reach), low)
            slabs += [_and(under, t.prism(seam.x - 5.0, seam.x + reach + 1.0, 0.3)) for t in seam.teeth if t.side < 0]
            slabs.append(_and(under, Pos(seam.x - seam.lip / 2, 0, 0) * Box(seam.lip, BIG, 100.0)))
            high = Pos(seam.x, 0, Tooth.MID + 50.0) * Box(BIG, BIG, 100.0)
            skin = _and(self._band(seam, seam.skin - INTO, seam.skin + 1.0, seam.x - reach, seam.x), high)
            slabs += [_and(skin, t.prism(seam.x - reach - 1.0, seam.x + 1.0)) for t in seam.teeth if t.side > 0 and t.top is None]
        slabs = [s for s in slabs if s is not None]
        return None if not slabs else Part((slabs[0] + slabs[1:] if len(slabs) > 1 else slabs[0]).wrapped)

    def _sides(self, i: int) -> list[tuple[Seam, int]]:
        """Piece i's seams and which side of each it's on."""
        return ([(self.seams[i - 1], 1)] if i else []) + ([(self.seams[i], -1)] if i < len(self.seams) else [])

    @cached_property
    def pieces(self) -> list[Part]:
        """The pieces in K, from the left."""
        out = []
        for i, box in enumerate(self.boxes):
            piece, sides = self.case.crop(*box, printed=False), self._sides(i)
            adds = [p for s, side in sides for p in self.adds(s, side).values()]
            cuts = [p for s, side in sides for p in (*self.cuts(s, side).values(), *self.negatives(s, side).values())]
            out.append(Part(Part(((piece + adds) - cuts).wrapped).clean().wrapped))
        return out

    def loose(self) -> dict[str, Part]:
        """The dowels and keys in their places, in K."""
        from snapshroom import SnapDoublePin

        out = {}
        for n, seam in enumerate(self.seams, 1):
            for k, (kind, frame) in enumerate(self._dowels(seam, 1), 1):  # turned: the flat side up
                out[f"seam {n}: {kind} {k}"] = Part((frame.location * Rot(0, 0, 180) * SnapDoublePin(dowel_params(kind))).wrapped)
            for k, tooth in seam.keyed:
                out[f"seam {n}: key {k}"] = Part((Pos(*seam.key_at(tooth), seam.key.top) * seam.key.part()).wrapped)
        return out

    def problems(self, printer: tuple[float, float] = (325.0, 320.0), wall: float = 0.8, thin: float = 0.2) -> list[str]:
        """What's wrong: a joint's part or its walls in a room (`wall` of case round a socket), a key's pocket too near its tooth's
        flanks, a dowel's socket nearer than `thin` (a layer) to the shadow line, a slot or the notch, or than the skin to the outside
        (it may open into the notch: the lip closes it), a dowel at the lip, an invalid piece, one too big for the printer, pieces or
        keys that meet."""
        from snapshroom import SnapSocket

        found = []
        for n, seam in enumerate(self.seams, 1):
            x0, x1, y0, y1 = self.boxes[n - 1][0], self.boxes[n][1], *self.boxes[n][2:]
            case = self.case.crop(max(x0, seam.x - 20.0), min(x1, seam.x + 20.0), y0, y1, printed=False)
            b = seam.key
            need = self.adds(seam, -1) | self.adds(seam, 1)
            for k, tooth in seam.keyed:  # up to the case's level under the plate; 1 of case round it and under it
                x, y = seam.key_at(tooth)
                need[f"key {k}"] = Part((Pos(x - b.pry[0] / 2, y, b.top - 0.05) * Box(2 * b.half + b.pry[0] + 2.0, b.head_w + 2.0, b.height + b.floor + 1.0, align=(Align.CENTER, Align.CENTER, Align.MAX))).wrapped)
                left = min(s * (tooth.y(z, -seam.gap / 2)[i] - y) - b.head_w / 2 - b.side for z in (b.top, b.top - b.height - b.floor) for i, s in ((0, -1), (1, 1)))
                if left < wall:
                    found.append(f"seam {n}: key {k}: only {left:.2f} of its tooth beside it")
            outer = self._band(seam, 0.0, seam.skin, seam.x - 20.0, seam.x + 20.0)
            for side in (-1, 1):
                away = self.cuts(seam, side)
                for k, (kind, f) in enumerate(self._dowels(seam, side), 1):
                    need[f"{kind} {k}, {side:+d}: its walls"] = Part((f.location * SnapSocket(dowel_params(kind), 0.0).block()).wrapped)
                    socket = self.negatives(seam, side)[f"{kind} {k}"]
                    if _and(socket, outer) is not None:
                        found.append(f"seam {n}: {kind} {k}, {side:+d}: less than {seam.skin:g} of case over or under its socket")
                    for name, cut in away.items():
                        if (near := socket.distance_to(cut)) < thin and not (name == "notch" and _and(socket, cut) is not None):
                            found.append(f"seam {n}, {'left' if side < 0 else 'right'} piece: {kind} {k}: {near:.2f} from the {name}")
            lip = self.lip(seam)
            for name, pin in self.loose().items():
                if name.startswith(f"seam {n}: ") and "key" not in name and (near := pin.distance_to(lip)) < thin:
                    found.append(f"{name}: {near:.2f} from the lip")
            for name, tool in need.items():
                inside = case & tool
                short = tool.volume - (inside.volume if inside is not None else 0.0)
                if short > 0.05:
                    found.append(f"seam {n}: {name}: {short:.1f} mm3 of it not in the case")
        for i, piece in enumerate(self.pieces, 1):
            size = piece.bounding_box().size
            if bad := faults_of(piece):
                found.append(f"piece {i}: {bad}")
            if len(piece.solids()) != 1:
                found.append(f"piece {i}: {len(piece.solids())} solids")
            if size.X > printer[0] or size.Y > printer[1]:
                found.append(f"piece {i}: {size.X:.1f} x {size.Y:.1f}, more than the printer's {printer[0]:g} x {printer[1]:g}")
        rows = {f"piece {i}": p for i, p in enumerate(self.pieces, 1)} | {k: v for k, v in self.loose().items() if "key" in k}
        names = list(rows)
        for i, a in enumerate(names):
            for b in names[i + 1 :]:
                if ("piece" in a or "piece" in b) and (meet := rows[a] & rows[b]) is not None and meet.volume > 1e-3:
                    found.append(f"{a} meets {b}: {meet.volume:.2f} mm3")
        return found

    def printed(self, i: int, label: str) -> Compound:
        """Piece i (from 0) as it prints with the slicer's helpers (as printing.printed()): the fuzzy skin not on the seam's face."""
        from rethink_case.frames import bed_location
        from rethink_case.printing import fuzzy_skin, logo_bridges, supports

        piece, box, logo = self.pieces[i], self.boxes[i], logo_bridges(self.case)
        if logo is not None and not (box[0] < logo.bounding_box().center().X < box[1]):
            logo = None
        place = bed_location(piece, self.case.frames.kb_to_print)
        bodies = []
        held = [s for s in (supports(self.case, crop=box), *(self.helpers(s, side) for s, side in self._sides(i))) if s is not None]
        held = Part((held[0] + held[1:]).wrapped) if len(held) > 1 else held[0] if held else None
        for name, shape in {"case": piece, "fuzzy skin": fuzzy_skin(self.case, crop=box), "supports": held, "logo bridges": logo}.items():
            if shape is not None:
                shape = place * shape
                shape.label = name
                bodies.append(shape)
        return Compound(label=label, children=bodies)

    def loose_printed(self) -> dict[str, tuple[Part, int]]:
        """Each kind of dowel and the key as it prints (lying on its flat side; on its top), and how many."""
        from snapshroom import SnapDoublePin

        from rethink_case.frames import on_bed

        kinds = [kind for s in self.seams for kind, *_ in s.dowels]
        out = {kind: (Part(on_bed(Part((Rot(90, 0, 0) * SnapDoublePin(dowel_params(kind))).wrapped), Pos()).wrapped), kinds.count(kind)) for kind in dict.fromkeys(kinds)}
        return out | {"key": (Part(on_bed(Part((Rot(180, 0, 0) * self.seams[0].key.part()).wrapped), Pos()).wrapped), sum(len(s.keyed) for s in self.seams))}

    def coupon(self, seam: Seam, y0: float, y1: float, reach: float = 18.0) -> dict[str, Part]:
        """Both sides of the seam from y0 to y1, `reach` deep, as they print, one beside the other, and their "supports": the joint to
        try first. Without the lip over the keyboard's plate: no supports there."""
        from rethink_case.frames import bed_location

        n, out, held = self.seams.index(seam), {}, []
        region = Pos(seam.x, (y0 + y1) / 2, 0) * Box(2 * reach, y1 - y0, 100.0)
        back = self.case.keyboard.keepout().bounding_box().max.Y  # the lip's root
        region -= Pos(seam.x, back - 200.0, seam.key.top + 0.1) * Box(2 * reach, 400.0, 100.0, align=UP_FROM_BASE)
        for name, side, i in (("left side", -1, n), ("right side", 1, n + 1)):
            part = Part(Part((self.pieces[i] & region).wrapped).clean().wrapped)
            place = Pos(side * (reach / 2 + 6.0), 0, 0) * bed_location(part, self.case.frames.kb_to_print)
            out[name] = Part((place * part).wrapped)
            held.append(place * _and(self.helpers(seam, side), region))
        return out | {"supports": Part((held[0] + held[1]).wrapped)}
