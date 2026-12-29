"""The ReThink logo, grooved into a face that prints on the bed (user, Dec 11).

A "stealth" logo: the groove is a layer or two deep, so its ceiling prints as a bridge over it, and the bridge's
lines look unlike the bed's surface round it. On the case's underside (it prints on its bottom) and on the CB's top
panel (it prints on its top face).

The logo is a copy of docs/assets/ReThink_logo.svg (assets/ReThink_logo.svg), kept apart from the docs so either can
change on its own. build123d's import_svg reads its letters as faces (lines and a few Bezier curves). Each outline is
drawn again (_redrawn): the SVG has edges 0.0002 long, and OCCT's self-intersection check gives up on a body with those
in it. Its lines stay lines; each run of curves that meet without a corner becomes one smooth spline through points
about 0.25 apart (user, Dec 13: the R and the e were polygons, their faces showed); points closer than 0.02 are one.
"""

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from build123d import Compound, Edge, Face, GeomType, Part, Plane, Pos, Vector, Wire, extrude, import_svg

LOGO = Path(__file__).parent / "assets" / "ReThink_logo.svg"
DEPTH = 0.4  # two layers of 0.2 (the top panel's; the cases' undersides 0.2: LOGO_BOTTOM)


@lru_cache
def logo_faces(width: float) -> Compound:
    """The logo's faces, `width` wide, its middle at the origin, in the XY plane, read as usual (x right, y up)."""
    faces = [f for shape in import_svg(LOGO) for f in shape.faces()]
    logo = Compound([Face(_redrawn(f.outer_wire()), [_redrawn(w) for w in f.inner_wires()]) for f in faces])
    logo = logo.scale(width / logo.bounding_box().size.X)  # first: scale() works on the geometry, not its place
    b = logo.bounding_box()
    return Pos(-b.center().X, -b.center().Y) * logo


def _redrawn(wire: Wire, step: float = 0.25, close: float = 0.02, corner: float = 20.0) -> Wire:
    """The wire drawn again without its tiny edges (mm in the SVG): its lines as they are; each run of curves that
    meet at less than `corner` degrees one spline through points about `step` apart (smooth: no faces show); points
    closer than `close` as one."""
    runs = []  # each edge's points along it, and whether it is a line
    for e in wire.order_edges():
        line = e.geom_type == GeomType.LINE
        k = 1 if line else max(4, math.ceil(e.length / step))
        runs.append(([e.position_at(i / k) for i in range(k + 1)], line))
    if len(runs) > 1:  # the first edge's way round: its end towards the second
        ends = (runs[1][0][0], runs[1][0][-1])
        if min((runs[0][0][0] - q).length for q in ends) < min((runs[0][0][-1] - q).length for q in ends):
            runs[0][0].reverse()
    points, corners = [], []  # corners[i]: the outline turns at points[i] (a line or a spline ends there)
    for run, line in runs:
        if not points:
            points, corners = [run[0]], [line]
        elif (run[-1] - points[-1]).length < (run[0] - points[-1]).length:
            run = run[::-1]  # each edge on from where the last one ended
        if len(points) > 1 and (line or _turn(points[-1] - points[-2], run[1] - run[0]) > corner):
            corners[-1] = True  # where it meets the last edge: at a line, or where two curves turn
        for p in run[1:]:
            if (p - points[-1]).length > close:  # else one point: a tiny edge goes
                points.append(p)
                corners.append(False)
        corners[-1] = corners[-1] or line
    if (points[0] - points[-1]).length <= close:  # closed: the last point is the first
        points.pop()
        corners[0] = corners[0] or corners.pop()
    if not corners[0] and len(points) > 2:  # where the outline closes: a corner if it turns
        corners[0] = _turn(points[0] - points[-1], points[1] - points[0]) > corner
    if not any(corners):  # one smooth loop
        return Wire([Edge.make_spline(points, periodic=True)])
    start = corners.index(True)
    points, corners = points[start:] + points[:start], corners[start:] + corners[:start]
    points.append(points[0])
    corners.append(True)
    edges, i = [], 0
    while i < len(points) - 1:
        j = next(k for k in range(i + 1, len(points)) if corners[k])
        run = points[i : j + 1]
        edges.append(Edge.make_line(run[0], run[1]) if len(run) == 2 else Edge.make_spline(run))
        i = j
    return Wire(edges)


def _turn(a: Vector, b: Vector) -> float:
    """The angle between two directions, in degrees."""
    return a.get_angle(b) if a.length > 1e-12 and b.length > 1e-12 else 0.0  # get_angle: degrees


BRIDGES = 167.0  # degrees from the logo's reading direction: the lines that bridge its grooves best (user, Dec 23, 2026: the slicer's
# own angle made some very long). Measured on the T420's sliced layer (121 wide, strokes that touch bridged as one): the longest 20,
# 19 to 22 from 162 to 183; 30 to 69 at most other angles


@dataclass(frozen=True)
class Logo:
    """The logo `width` wide, its middle at (x, y) in K seen along the face's normal, its top towards `up` (in
    K) as you look at the face from outside; grooved `depth` into it."""

    x: float
    y: float
    width: float
    up: tuple[float, float, float] = (0.0, 1.0, 0.0)
    depth: float = DEPTH

    def bridge_angle(self, outward=(0.0, 0.0, 1.0)) -> float:
        """The slicer's bridge angle (degrees from K's X, 0 to 180, seen from above) for its grooves in a face pointing `outward`."""
        n = Vector(*outward).normalized()
        u = Vector(*self.up)
        u = (u - n * u.dot(n)).normalized()
        a = math.radians(BRIDGES)
        line = u.cross(n) * math.cos(a) + u * math.sin(a)
        return math.degrees(math.atan2(line.Y, line.X)) % 180.0

    def cut(self, z: float, outward=(0.0, 0.0, 1.0)) -> Part:
        """The groove's negative, on the face through (x, y, z) whose normal points `outward` (out of the part):
        from 1 outside the face to `depth` into the part."""
        n = Vector(*outward).normalized()
        u = Vector(*self.up)
        u = (u - n * u.dot(n)).normalized()  # in the face
        plane = Plane(origin=(self.x, self.y, z), x_dir=u.cross(n), z_dir=n)  # its y_dir is u: it reads right
        face = plane.location * logo_faces(self.width)
        return Part((Pos(*(n * 1.0)) * extrude(face, amount=self.depth + 1.0, dir=tuple(-n))).wrapped)
