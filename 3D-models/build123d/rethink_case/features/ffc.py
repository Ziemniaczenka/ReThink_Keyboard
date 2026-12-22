"""An FFC cable's path as solids (user, Dec 22, 2026: "model the path of the FFC cable"): between two sockets that look the
same way (+Y), the second one further right: out of the first, folded to the right, folded back, up a ramp into the
second. Every bend is a flat 45° fold of radius BEND; no bend sharper than the ramp's.

    out     along +Y at the first socket's height to the fold (its line at 45°, across the cable)
    run     along +X, 2 BEND under it
    back    along +Y, 2 BEND over the run again, then through `ramp`'s (y, z) into the second socket
"""

import math
from dataclasses import dataclass
from functools import cached_property

from build123d import Edge, Face, Part, Vector, Wire, extrude

THICK = 0.3  # an FFC at its ends (with the stiffener); 0.12 to 0.2 in between
BEND = 0.5  # a fold's radius, to the cable's middle: not creased
FOLD = math.pi * BEND * math.sqrt(2)  # a fold's length along the cable: it crosses the fold at 45°


@dataclass(frozen=True)
class FoldedCable:
    """In K. The middle of the cable's face at each socket: `start` and `end`; `width`; the run's front edge `front` (y)."""

    start: tuple[float, float, float]
    end: tuple[float, float, float]
    width: float
    front: float
    ramp: tuple[tuple[float, float], ...] = ()  # (y, z) between the second fold and the end, on the way
    inserted: float = 3.0  # each end in its socket: in `length` only

    @property
    def rear(self) -> float:
        """The run's rear edge (y)."""
        return self.front + self.width

    @property
    def run_z(self) -> float:
        return self.start[2] - 2 * BEND

    @cached_property
    def slope(self) -> list[tuple[float, float]]:
        """(y, z) along the way back, from the second fold's rear end to the socket."""
        return [(self.rear, self.start[2]), *self.ramp, self.end[1:]]

    @property
    def length(self) -> float:
        """Along its middle, the ends in the sockets too."""
        middle = self.front + self.width / 2
        flat = (middle - self.start[1]) + (self.end[0] - self.start[0]) + (self.rear - middle)
        return flat + 2 * FOLD + sum(math.dist(p, q) for p, q in zip(self.slope, self.slope[1:])) + 2 * self.inserted

    @property
    def steepest(self) -> float:
        """The ramp's steepest piece, degrees from level."""
        return max(math.degrees(math.atan2(abs(q[1] - p[1]), q[0] - p[0])) for p, q in zip(self.slope, self.slope[1:]))

    def pieces(self) -> list[Part]:
        """Its solids: out, fold, run, fold, back, the ramp's."""
        h, w, (sx, sy, sz), ex, c, d = THICK / 2, self.width, self.start, self.end[0], self.front, self.rear
        a, b, e, f = sx - w / 2, sx + w / 2, ex - w / 2, ex + w / 2

        def flat(points, z):
            return Part(extrude(Face(Wire.make_polygon([(x, y, z - h) for x, y in points], close=True)), amount=THICK, dir=(0, 0, 1)).wrapped)

        def fold(x, side):  # round the line (x, c)..(x + w, d), its bulge to the left rear (-1) or the right front (1)
            out, middle = Vector(side, -side, 0) / math.sqrt(2), Vector(x, c, sz - BEND)
            at = lambda r, turn: middle + out * (r * math.cos(turn)) + Vector(0, 0, r * math.sin(turn))  # noqa: E731
            q, r0, r1 = math.pi / 2, BEND - h, BEND + h
            edges = [Edge.make_three_point_arc(at(r1, q), at(r1, 0), at(r1, -q)), Edge.make_line(at(r1, -q), at(r0, -q)),
                     Edge.make_three_point_arc(at(r0, -q), at(r0, 0), at(r0, q)), Edge.make_line(at(r0, q), at(r1, q))]  # fmt: skip
            return Part(extrude(Face(Wire(edges)), amount=w * math.sqrt(2), dir=(1, 1, 0)).wrapped)

        def slanted(p, q):
            points = [(e, p[0], p[1] - h), (e, q[0], q[1] - h), (e, q[0], q[1] + h), (e, p[0], p[1] + h)]
            return Part(extrude(Face(Wire.make_polygon(points, close=True)), amount=w, dir=(1, 0, 0)).wrapped)

        return [
            flat(((a, sy), (b, sy), (b, d), (a, c)), sz),
            fold(a, -1),
            flat(((a, c), (e, c), (f, d), (b, d)), self.run_z),
            fold(e, 1),
            flat(((e, c), (f, d), (e, d)), sz),
            *(slanted(p, q) for p, q in zip(self.slope, self.slope[1:])),
        ]
