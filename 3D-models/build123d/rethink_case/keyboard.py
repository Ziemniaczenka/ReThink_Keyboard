"""Keyboards: a ThinkPad keyboard module as a few prisms, its keepout (the pocket), and a fit gauge to print.

The KEYBOARD FRAME K (frames.py: the case is modeled in it):
    X       to the right, Y to the rear, Z up
    origin  in the middle of the plate's width, on its rear edge, at the plate's bottom face
A keyboard is a few blocks. Each is a prism: an outline in XY (points in order, or a circle for a post),
from z0 to z1. The numbers come from a measured keyboard.

keepout()    every block grown by the gaps (clearance.py, BOARD: the case holds the keyboard as it holds
             a board), then swept along the keyboard's way out (moves.py): the pocket in the case.
fit_gauge()  a quick print to check the pocket on the real keyboard: a wall and a ledge all round, a lip
             over the tabs, the screw holes on islands tied to the wall by ribs. Printed flat, as it lies.
             The wall is as thick everywhere: its outline is grown along the slides of the way out too.
"""

from dataclasses import dataclass

from build123d import Align, Axis, Box, Circle, Cylinder, Face, Kind, Part, Pos, Shape, Wire, extrude, offset

from rethink_case import cache
from rethink_case.clearance import BOARD, Clearance, grow
from rethink_case.moves import Move, Slide, swept

BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)


@dataclass(frozen=True)
class Prism:
    """A block with a polygon outline: the plate, the keys, a box underneath..."""

    name: str
    points: tuple[tuple[float, float], ...]  # in order around it, either way
    z0: float
    z1: float

    def face(self) -> Face:
        """Its outline as a face facing up (+Z): faces facing opposite ways don't merge into one."""
        pts = list(self.points)
        area2 = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
        if area2 < 0:  # clockwise: turn it round
            pts.reverse()
        return Face(Wire.make_polygon([(x, y, 0) for x, y in pts], close=True))


@dataclass(frozen=True)
class Post:
    """A round block: a post under the plate that a screw goes into from below."""

    name: str
    x: float
    y: float
    d: float
    z0: float
    z1: float

    def face(self) -> Face:
        return Pos(self.x, self.y) * Circle(self.d / 2).faces()[0]


Block = Prism | Post


def box(name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> Prism:
    return Prism(name, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), z0, z1)


@dataclass(frozen=True)
class KeyboardSpec:
    """One keyboard module (see the module docstring for the frame).

    blocks     the prisms and posts it's made of
    extras     room that isn't the keyboard but must stay free (over the plate's rim: no lip there)
    plate_top  the top of the plate's rim and tabs: the case's lip over the tabs starts above it
    screws     where screws go in from below (M2, into the posts)
    removal    its way out of the case, from where it sits: moves (moves.py), the first one first
    source     where the numbers come from
    """

    name: str
    blocks: tuple[Block, ...]
    plate_top: float
    extras: tuple[Block, ...] = ()
    screws: tuple[tuple[float, float], ...] = ()
    removal: tuple[Move, ...] = ()
    source: str = ""


def _prism(face: Face, z0: float, z1: float) -> Part:
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0, dir=(0, 0, 1))


def _slid(face: Face, dx: float, dy: float) -> Face:
    """Everything the face covers on its way along (dx, dy): the sweep of a thin prism, its bottom face."""
    if abs(dx) + abs(dy) < 1e-6:
        return face
    return cache.solid_sweep(_prism(face, 0, 1), (dx, dy, 0)).faces().sort_by(Axis.Z)[0]


class Keyboard:
    def __init__(self, spec: KeyboardSpec):
        self.spec = spec

    def body(self) -> Part:
        """The keyboard as its blocks: for the viewer and for checks."""
        solids = [_prism(b.face(), b.z0, b.z1) for b in self.spec.blocks]
        return Part((solids[0] + solids[1:]).clean().wrapped)

    def footprint(self) -> Shape:
        """Everything seen from above: the blocks' outlines joined, at z = 0."""
        faces = [b.face() for b in self.spec.blocks]
        return (faces[0] + faces[1:]).clean()

    def keepout(self, clearance: Clearance = BOARD, up=(0, 0, 1), removal: bool = True) -> Part:
        """The pocket: every block and extra grown by the gaps for the printer's `up` (in K; the default: the
        case prints lying flat), then swept along the way out (removal=False: where it sits only)."""
        g = clearance.gaps(up)
        solids = [_prism(grow(b.face(), g), b.z0 - g.z0, b.z1 + g.z1) for b in (*self.spec.blocks, *self.spec.extras)]
        room = Part((solids[0] + solids[1:]).clean().wrapped)
        if removal and self.spec.removal:
            room = swept(room, list(self.spec.removal))
        return room

    def fit_gauge(
        self,
        clearance: Clearance = BOARD,
        wall: float = 2.4,  # around the pocket
        ledge: float = 3.0,  # under the plate's edge, inwards
        floor: float = 1.2,  # under the posts
        lip: float = 1.2,  # over the tabs
        island: float = 10.0,  # the round pads under the posts
        rib: float = 4.0,  # from the pads to the wall
        screw_hole: float = 2.4,  # M2 goes through
    ) -> Part:
        """A quick print to check the pocket (see the module docstring), in K: its underside is the bed."""
        room = self.keepout(clearance)
        g = clearance.gaps()
        bottom = room.bounding_box().min.Z - floor  # the lowest thing under the keyboard stands on the islands
        top = self.spec.plate_top + g.z1 + lip
        foot = self.footprint()
        dx = sum(m.vector[0] for m in self.spec.removal if isinstance(m, Slide))  # the way out, seen from above
        dy = sum(m.vector[1] for m in self.spec.removal if isinstance(m, Slide))
        outer = _slid(offset(foot, g.x1 + wall, kind=Kind.INTERSECTION).faces()[0], dx, dy)
        inner = offset(foot, -ledge, kind=Kind.INTERSECTION)
        outer_prism = Pos(0, 0, bottom) * extrude(outer, amount=top - bottom, dir=(0, 0, 1))
        gauge = Pos(0, 0, bottom) * extrude(outer - inner, amount=top - bottom, dir=(0, 0, 1))
        ob = outer.bounding_box()
        for x, y in self.spec.screws:
            pad = Pos(x, y, bottom) * Cylinder(island / 2, floor, align=BOTTOM)
            to = ob.min.Y if y - ob.min.Y < ob.max.Y - y else ob.max.Y  # the nearer of front and rear
            bar = Pos(x, (y + to) / 2, bottom) * Box(rib, abs(to - y), floor, align=BOTTOM)
            gauge = gauge + pad + (bar & outer_prism)
        gauge = gauge - room
        for x, y in self.spec.screws:
            gauge = gauge - Pos(x, y, bottom) * Cylinder(screw_hole / 2, floor, align=BOTTOM)
        return Part(gauge.clean().wrapped)
