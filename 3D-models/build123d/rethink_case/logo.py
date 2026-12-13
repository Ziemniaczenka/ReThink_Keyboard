"""The ReThink logo, grooved into a face that prints on the bed (user, Dec 11).

A "stealth" logo: the groove is a layer or two deep, so its ceiling prints as a bridge over it, and the bridge's
lines look unlike the bed's surface round it. On the case's underside (it prints on its bottom) and on the CB's top
panel (it prints on its top face).

The logo is a copy of docs/assets/ReThink_logo.svg (assets/ReThink_logo.svg), kept apart from the docs so either can
change on its own. build123d's import_svg reads its letters as faces (lines and a few Bezier curves); each outline is
drawn again as a polygon (the curves in short steps, points closer than 0.01 as one): the SVG has edges 0.0002 long,
and OCCT's self-intersection check gives up on a body with those in it.
"""

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from build123d import Compound, Face, GeomType, Part, Plane, Pos, Vector, Wire, extrude, import_svg

LOGO = Path(__file__).parent / "assets" / "ReThink_logo.svg"
DEPTH = 0.4  # two layers of 0.2: the first one leaves it out, the next bridges it


@lru_cache
def logo_faces(width: float) -> Compound:
    """The logo's faces, `width` wide, its middle at the origin, in the XY plane, read as usual (x right, y up)."""
    faces = [f for shape in import_svg(LOGO) for f in shape.faces()]
    logo = Compound([Face(_polygon(f.outer_wire()), [_polygon(w) for w in f.inner_wires()]) for f in faces])
    logo = logo.scale(width / logo.bounding_box().size.X)  # first: scale() works on the geometry, not its place
    b = logo.bounding_box()
    return Pos(-b.center().X, -b.center().Y) * logo


def _polygon(wire: Wire, step: float = 0.25, close: float = 0.01) -> Wire:
    """The wire as a polygon: its lines as they are, its curves in steps of about `step`; points closer than
    `close` (mm in the SVG) as one."""
    runs = []
    for e in wire.order_edges():
        k = 1 if e.geom_type == GeomType.LINE else max(4, math.ceil(e.length / step))
        runs.append([e.position_at(i / k) for i in range(k + 1)])
    if len(runs) > 1:  # the first edge's way round: its end towards the second
        ends = (runs[1][0], runs[1][-1])
        if min((runs[0][0] - q).length for q in ends) < min((runs[0][-1] - q).length for q in ends):
            runs[0].reverse()
    points = []
    for run in runs:
        if points and (run[-1] - points[-1]).length < (run[0] - points[-1]).length:
            run = run[::-1]  # each edge on from where the last one ended
        for p in run:
            if not points or (p - points[-1]).length > close:
                points.append(p)
    if (points[0] - points[-1]).length <= close:
        points.pop()
    return Wire.make_polygon(points, close=True)


@dataclass(frozen=True)
class Logo:
    """The logo `width` wide, its middle at (x, y) in K seen along the face's normal, its top towards `up` (in
    K) as you look at the face from outside; grooved `depth` into it."""

    x: float
    y: float
    width: float
    up: tuple[float, float, float] = (0.0, 1.0, 0.0)
    depth: float = DEPTH

    def cut(self, z: float, outward=(0.0, 0.0, 1.0)) -> Part:
        """The groove's negative, on the face through (x, y, z) whose normal points `outward` (out of the part):
        from 1 outside the face to `depth` into the part."""
        n = Vector(*outward).normalized()
        u = Vector(*self.up)
        u = (u - n * u.dot(n)).normalized()  # in the face
        plane = Plane(origin=(self.x, self.y, z), x_dir=u.cross(n), z_dir=n)  # its y_dir is u: it reads right
        face = plane.location * logo_faces(self.width)
        return Part((Pos(*(n * 1.0)) * extrude(face, amount=self.depth + 1.0, dir=tuple(-n))).wrapped)
