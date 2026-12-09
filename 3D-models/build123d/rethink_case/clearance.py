"""Gaps around the parts in the case, by the way each face of their keepout prints.

A printed case is true where its walls stand upright and sags where it bridges or overhangs. So each
face of a keepout gets its gap from its direction and `up`, the printer's up in the part's own frame:

    side     faces that print upright
    ceiling  where the case is over the keepout: bridges and overhangs sag
    floor    where the case is under the keepout

A sloped face gets a mix by the cosine of its angle to up. Two sets (user, Dec 9; the Fusion prototype had
0.15 at the sides, 0.05 above and below the boards, about 0.25 over most parts):

    BOARD     the board itself: it's held by these, so tight: 0.15 to the walls, 0.1 over it, 0.05 under it
    PARTS     around the parts on it: room only, and the case over them is a long bridge that sags:
              0.15 at the sides, 0.25 over them, 0.15 under them
    KEYBOARD  the keyboard: 0.15 to the walls, 0.05 under it (it rests on the ledge), 0.3 over it: the lips
              over its tabs and its rear strip (the prototype's 0.3: it tilts in under them)

Case printed on its back: a board's front and rear get the ceiling and floor gaps, its faces 0.15.

`up` in a part's frame: the variant knows where the part sits in the keyboard frame K and the Frames
(frames.py) know the printer's up in K.
"""

from dataclasses import dataclass

from build123d import Vector


@dataclass(frozen=True)
class Gaps:
    """How far a keepout reaches past its part, towards each side of the part's frame."""

    x0: float  # towards -X
    x1: float  # towards +X
    y0: float  # towards -Y
    y1: float  # towards +Y
    z0: float  # under the part (towards -Z)
    z1: float  # over it (towards +Z)

    @property
    def corners(self) -> list[tuple[float, float]]:
        """The corners of the gap rectangle in XY: a footprint's points moved to each of them grow it."""
        return [(-self.x0, -self.y0), (self.x1, -self.y0), (self.x1, self.y1), (-self.x0, self.y1)]

    def beyond(self, side: str) -> float:
        """The gap over ("top") or under ("bottom") the part."""
        return self.z1 if side == "top" else self.z0


@dataclass(frozen=True)
class Clearance:
    """The gaps of a keepout, by how its faces print (see the module docstring)."""

    side: float = 0.15
    ceiling: float = 0.1
    floor: float = 0.05

    def gap(self, outward, up) -> float:
        """The gap of a keepout face whose normal (pointing into the case) is `outward`."""
        c = Vector(*outward).normalized().dot(Vector(*up).normalized())
        return self.side + (self.ceiling - self.side) * max(c, 0.0) + (self.floor - self.side) * max(-c, 0.0)

    def gaps(self, up=(0, 0, 1)) -> Gaps:
        """The gaps towards -X, +X, -Y, +Y, -Z, +Z of the part's frame, for the printer's `up` in that frame."""
        sides = ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1))
        return Gaps(*(round(self.gap(d, up), 6) for d in sides))


BOARD = Clearance(side=0.15, ceiling=0.1, floor=0.05)  # a board: held by the case
PARTS = Clearance(side=0.15, ceiling=0.25, floor=0.15)  # the parts on a board, a battery: room only
KEYBOARD = Clearance(side=0.15, ceiling=0.3, floor=0.05)  # under the case's lips: it tilts in


GAP_TOLERANCE = 0.05  # mm: side gaps closer to each other than this are all made the largest


def grow(face, gaps: Gaps):
    """A flat face at z = 0 grown by the side gaps (towards -X by x0, +X by x1, -Y by y0, +Y by y1): its
    Minkowski sum with the gap rectangle. Equal gaps: an offset with square corners. Unequal ones (printed
    tilted): the offset by the smallest, then swept over the rest of the rectangle (solidsweep, cached).
    Gaps that differ by less than GAP_TOLERANCE: all the largest. The difference doesn't print, and the edges
    of a hundredth of a mm the sweeps would make upset OCCT: two valid sweeps of the T420's adapter board at
    kb_angle 6 (gaps 0.1395, 0.1448, 0.15) fused into an invalid solid."""
    from build123d import Axis, Circle, Kind, Pos, extrude, offset

    from rethink_case import cache

    sides = (gaps.x0, gaps.x1, gaps.y0, gaps.y1)
    g = max(sides) if max(sides) - min(sides) < GAP_TOLERANCE else min(sides)
    edges = face.edges()
    if g <= 0:
        grown = face
    elif len(edges) == 1 and edges[0].geom_type.name == "CIRCLE":  # a post: offset() splits the circle in
        circle = edges[0]  # two edges, and solidsweep can't cut the face extruded from it (Dec 9): a fresh circle
        grown = Pos(circle.arc_center) * Circle(circle.radius + g).faces()[0]
    else:
        grown = offset(face, g, kind=Kind.INTERSECTION).faces()[0]
    rest = tuple(max(side - g, 0.0) for side in sides)
    if max(rest) < 1e-6:
        return grown
    prism = Pos(-rest[0], -rest[2], 0) * extrude(grown, amount=1, dir=(0, 0, 1))
    if rest[0] + rest[1] > 1e-6:
        prism = cache.solid_sweep(prism, (rest[0] + rest[1], 0, 0))
    if rest[2] + rest[3] > 1e-6:
        prism = cache.solid_sweep(prism, (0, rest[2] + rest[3], 0))
    return prism.faces().sort_by(Axis.Z)[0]  # its bottom face, at z = 0
