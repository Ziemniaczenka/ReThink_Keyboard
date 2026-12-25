"""A case too long for the printer, in pieces that join along X (Dec 25, 2026; user: "propose how to split the kb in parts"; a proposal,
nothing of it printed). The finished case (Case.body) is cut at each Seam's x and the joint worked into both faces. In K:

    dowels    loose L SnapShroom double pins along X, their sockets at beta 0 in both faces: the best tested angle. "dowel": the long one
              (SnapShroom's plate 9, version 42: a shaft 6 long that fits closely, taller arms), which also puts the two faces level: where
              they show (rear strip, palm rest). "plain": the table's L, where there's only the 8.65 under the plate. No pins on the pieces:
              a pin sticking out sideways would print in the air. Printed lying; plugged in with the flat side up
    keys      dog bones (seen from above) dropped into both pieces from above, under the keyboard, which keeps them in: they carry the pull
              when the keyboard is lifted by one end (the snap fits alone would open). Straight shoulders, not a dovetail: a bow tie's play
              along X is its gap over the sine of its slope
    tongue    a ridge with 45° sides along the seam between those, on the right piece, its groove in the left one: level under the
              keyboard too, no overhang
    reveal    a shadow line all round the outside (user, Dec 8: on split cases): a small step or gap doesn't show in it

pieces: the split's Parts, from the left. problems(): what doesn't work (a joint in a room, a piece too big for the printer).
"""

from dataclasses import dataclass, replace
from functools import cached_property

from build123d import Align, Axis, Box, Compound, Part, Plane, Pos, Rot, extrude, fillet, make_face, offset, Polyline

from rethink_case.case import Case
from rethink_case.checks import problems as faults_of

UP_FROM_BASE = (Align.CENTER, Align.CENTER, Align.MIN)


@dataclass(frozen=True)
class Key:
    """A dog bone, its middle on the seam: half its length along X, etc."""

    half: float = 11.0
    neck: float = 6.0  # half of the narrow part's length
    neck_w: float = 9.0
    head_w: float = 15.0
    height: float = 4.6
    top: float = -0.15  # z: 0.1 under the case's level under the plate
    pull: float = 0.05  # the gap at the shoulders (they pull), each; elsewhere `side`
    side: float = 0.15
    floor: float = 0.2
    pry: tuple[float, float] = (3.0, 6.0)  # the pocket longer at its left end: room for a screwdriver under the key's undercut

    def _outline(self, grow: float = 0.0, pull: float = 0.0):
        h, n, a, b = self.half + grow, self.neck - pull, self.neck_w / 2 + grow, self.head_w / 2 + grow
        right = [(n, a), (n, b), (h, b), (h, -b), (n, -b), (n, -a)]
        return make_face(Polyline(*[(x, y) for x, y in right], *[(-x, y) for x, y in reversed(right)], close=True))

    def part(self) -> Part:
        """At the origin of its place: its top at z 0."""
        body = extrude(self._outline(), amount=-self.height)
        body = fillet(body.edges().filter_by(Axis.Z).filter_by(lambda e: abs(abs(e.center().X) - self.half) < 1e-6), 1.0)
        nick = Pos(-self.half, 0, -self.height) * Rot(0, 45, 0) * Box(2.2, self.pry[1] - 1.0, 2.2)  # the screwdriver's
        return Part((body - nick).wrapped)

    def negative(self, up: float = 0.3) -> Part:
        body = extrude(Plane.XY.offset(-self.height - self.floor) * self._outline(self.side, self.pull), amount=self.height + self.floor + up)
        x = self.half + self.side
        pry = Pos(-x - self.pry[0] / 2 + 0.05, 0, -self.height - self.floor) * Box(self.pry[0] + 0.1, self.pry[1], self.height + self.floor + up, align=UP_FROM_BASE)
        return Part((body + pry).wrapped)


@dataclass(frozen=True)
class Tongue:
    """The ridge: its middle's z, how far it stands out, its flat top; `gap` on its slopes, `tip` at its top and ends."""

    z: float = -4.4
    out: float = 2.0
    flat: float = 1.0
    gap: float = 0.1
    tip: float = 0.4

    def ridge(self, x: float, y0: float, y1: float, grown: bool = False) -> Part:
        """On the face at x, towards -X; its foot 0.5 into the piece it's on. grown: its groove."""
        g = self.gap * 2**0.5 if grown else 0.0  # the gap at right angles to a 45° slope
        half, out, end = self.flat / 2 + g, self.out + (self.tip if grown else 0.0), self.tip if grown else 0.0
        foot = half + self.out
        if grown:  # the slopes go on to the groove's floor
            half = max(half - self.tip, 0.05)
        p = [(x + 0.5, foot), (x, foot), (x - out, half), (x - out, -half), (x, -foot), (x + 0.5, -foot)]
        face = Plane((0, y1 + end, self.z), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * make_face(Polyline(*p, close=True))
        return Part(extrude(face, amount=y1 - y0 + 2 * end).wrapped)


@dataclass(frozen=True)
class Seam:
    x: float
    dowels: tuple[tuple[str, float, float], ...]  # "dowel" or "plain", y, z of its axis
    keys: tuple[float, ...]  # y of each
    tongues: tuple[tuple[float, float], ...]  # y from, to
    key: Key = Key()
    tongue: Tongue = Tongue()
    reveal: tuple[float, float] = (1.0, 1.0)  # wide (half in each piece), deep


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

    def negatives(self, seam: Seam, side: int) -> dict[str, Part]:
        """What the joint takes from the piece on that side of the seam, but the reveal."""
        from snapshroom import SnapSocketNegative

        out = {}
        for k, (kind, frame) in enumerate(self._dowels(seam, side), 1):
            p = dowel_params(kind)
            out[f"{kind} {k}"] = Part((frame.location * SnapSocketNegative(p, 0.0)).wrapped)
        half = Pos(seam.x + side * 100.0, 0, 0) * Box(200.0, 400.0, 100.0)
        for k, y in enumerate(seam.keys, 1):
            out[f"key {k}"] = Part(((Pos(seam.x, y, seam.key.top) * seam.key.negative()) & half).wrapped)
        if side < 0:
            for k, (y0, y1) in enumerate(seam.tongues, 1):
                out[f"groove {k}"] = Part((seam.tongue.ridge(seam.x, y0, y1, grown=True) & half).wrapped)
        return out

    def reveal(self, seam: Seam) -> Part:
        """The shadow line: a band as deep as reveal[1] under the case's outside, round the seam."""
        wide, deep = seam.reveal
        cut = Plane((seam.x, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        section = max((self.case.block & cut).faces(), key=lambda f: f.area)
        inner = offset(section, -deep)
        around = [extrude(f, amount=wide / 2, dir=(1, 0, 0), both=True) for f in (section, inner)]
        big = extrude(offset(section, 1.0), amount=wide / 2, dir=(1, 0, 0), both=True)
        return Part((big - around[1]).wrapped)

    @cached_property
    def pieces(self) -> list[Part]:
        """The pieces in K, from the left."""
        out = []
        for i, box in enumerate(self.boxes):
            piece = self.case.crop(*box, printed=False)
            cuts, adds = [], []
            for seam, side in ((self.seams[i - 1], 1) if i else (None, 0), (self.seams[i], -1) if i < len(self.seams) else (None, 0)):
                if seam is None:
                    continue
                cuts += [*self.negatives(seam, side).values(), self.reveal(seam)]
                if side > 0:
                    adds += [seam.tongue.ridge(seam.x, y0, y1) for y0, y1 in seam.tongues]
            piece = Part((piece - cuts).wrapped)
            out.append(Part((piece + adds).clean().wrapped) if adds else Part(piece.clean().wrapped))
        return out

    def loose(self) -> dict[str, Part]:
        """The dowels and keys in their places, in K."""
        from snapshroom import SnapDoublePin

        out = {}
        for n, seam in enumerate(self.seams, 1):
            for k, (kind, frame) in enumerate(self._dowels(seam, 1), 1):  # turned: the flat side up
                out[f"seam {n}: {kind} {k}"] = Part((frame.location * Rot(0, 0, 180) * SnapDoublePin(dowel_params(kind))).wrapped)
            for k, y in enumerate(seam.keys, 1):
                out[f"seam {n}: key {k}"] = Part((Pos(seam.x, y, seam.key.top) * seam.key.part()).wrapped)
        return out

    def problems(self, printer: tuple[float, float] = (325.0, 320.0)) -> list[str]:
        """What's wrong: a joint's cut or its walls in a room (0.8 of case round a socket), an invalid piece, one too big for the
        printer, pieces or keys that meet."""
        from snapshroom import SnapSocket

        found = []
        for n, seam in enumerate(self.seams, 1):
            for side, i in ((-1, n - 1), (1, n)):
                case = self.case.crop(*self.boxes[i], printed=False)
                need = {k: v for k, v in self.negatives(seam, side).items() if not k.startswith("key")}
                need |= {f"{kind} {k}: its walls": Part((f.location * SnapSocket(dowel_params(kind), 0.0).block()).wrapped) for k, (kind, f) in enumerate(self._dowels(seam, side), 1)}
                for k, y in enumerate(seam.keys, 1):  # up to the case's level under the plate; a wall of 1 round it
                    b = seam.key
                    need[f"key {k}"] = Part((Pos(seam.x + side * (b.half + 1.5) / 2, y, b.top - 0.05) * Box(b.half + 1.5, b.head_w + 2.3, 5.8, align=(Align.CENTER, Align.CENTER, Align.MAX))).wrapped)
                for name, tool in need.items():
                    inside = case & tool
                    short = tool.volume - (inside.volume if inside is not None else 0.0)
                    if short > 0.05:
                        found.append(f"seam {n}, {'left' if side < 0 else 'right'} piece: {name}: {short:.1f} mm3 of it not in the case")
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
                if a.split(": ")[-1] != b.split(": ")[-1] and (meet := rows[a] & rows[b]) is not None and meet.volume > 1e-3:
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
        for name, shape in {"case": piece, "fuzzy skin": fuzzy_skin(self.case, crop=box), "supports": supports(self.case, crop=box), "logo bridges": logo}.items():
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
        return out | {"key": (Part(on_bed(Part((Rot(180, 0, 0) * self.seams[0].key.part()).wrapped), Pos()).wrapped), sum(len(s.keys) for s in self.seams))}

    def coupon(self, seam: Seam, y0: float, y1: float, reach: float = 18.0) -> list[Part]:
        """Both sides of the seam from y0 to y1, `reach` deep, as they print, one beside the other: the joint to try first. Without the
        lip over the keyboard's plate: no supports."""
        from rethink_case.frames import on_bed

        n, out = self.seams.index(seam), []
        for side, i in ((-1, n), (1, n + 1)):
            region = Pos(seam.x, (y0 + y1) / 2, 0) * Box(2 * reach, y1 - y0, 100.0)
            back = self.case.keyboard.keepout().bounding_box().max.Y  # the lip's root
            region -= Pos(seam.x, back - 200.0, seam.key.top + 0.1) * Box(2 * reach, 400.0, 100.0, align=UP_FROM_BASE)
            part = Part((self.pieces[i] & region).clean().wrapped)
            part = Part(on_bed(part, self.case.frames.kb_to_print).wrapped)
            out.append(Part((Pos(side * (reach / 2 + 4.0) - part.bounding_box().center().X, 0, 0) * part).wrapped))
        return out


