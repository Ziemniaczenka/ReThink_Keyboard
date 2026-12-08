"""Gaps around the parts in the case, by the way each face of their keepout prints.

A printed case is true where its walls stand upright and sags where it bridges or overhangs. So each
face of a keepout gets its gap from its direction and `up`, the printer's up in the part's own frame:

    side     faces that print upright: true to about 0.1, and the part mustn't rattle   (user: 0.1)
    ceiling  where the case is over the keepout: bridges and overhangs sag              (user: 0.3)
    floor    where the case is under the keepout                                       (user: 0.3)

A sloped face gets a mix by the cosine of its angle to up. Part lying flat (up = its Z): 0.1 around it,
0.3 above and below. Case printed on its back: the part's front and rear get 0.3, its top and bottom 0.1.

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

    side: float = 0.1
    ceiling: float = 0.3
    floor: float = 0.3

    def gap(self, outward, up) -> float:
        """The gap of a keepout face whose normal (pointing into the case) is `outward`."""
        c = Vector(*outward).normalized().dot(Vector(*up).normalized())
        return self.side + (self.ceiling - self.side) * max(c, 0.0) + (self.floor - self.side) * max(-c, 0.0)

    def gaps(self, up=(0, 0, 1)) -> Gaps:
        """The gaps towards -X, +X, -Y, +Y, -Z, +Z of the part's frame, for the printer's `up` in that frame."""
        sides = ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1))
        return Gaps(*(round(self.gap(d, up), 6) for d in sides))
