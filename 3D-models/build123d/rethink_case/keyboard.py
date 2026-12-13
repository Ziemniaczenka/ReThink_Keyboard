"""Keyboards: a ThinkPad keyboard module as a few prisms, its keepout (the pocket), and a fit gauge to print.

The KEYBOARD FRAME K (frames.py: the case is modeled in it):
    X       to the right, Y to the rear, Z up
    origin  in the middle of the plate's width, on its rear edge, at the plate's bottom face
A keyboard is a few blocks. Each is a prism: an outline in XY (points in order, or a circle for a post),
from z0 to z1. The numbers come from a measured keyboard.

keepout()    the pocket in the case: every block grown by the gaps (clearance.py, KEYBOARD), then swept
             along the keyboard's way out (moves.py), and the room that stays free in the case (open over
             the keys, cable channels), grown but not swept.
fit_gauge()  a quick print to check the pocket on the real keyboard, put in as into the case: a wall and a
             ledge all round, the case's lips (over the tabs, over the rear strip) up to lip_top, a boss
             under each screwed post with the screw's hole and head pocket (parts/screws.py), tied to the
             wall by a rib. Printed flat, as it lies: its underside is where the screw heads sink in. The
             wall is as thick everywhere: its outline is grown along the slides of the way out too.
screws()     the screws in place, from below into the posts; screw_negatives(): their holes.
datums       "mezzanine": where the adapter board plugs in (see Keyboard._datums).
"""

from dataclasses import dataclass

from build123d import Align, Axis, Box, Circle, Cylinder, Face, Kind, Location, Part, Plane, Pos, Shape, Wire, extrude, offset

from rethink_case import cache
from rethink_case.clearance import KEYBOARD, Clearance, grow
from rethink_case.moves import Move, Slide, swept
from rethink_case.parts.screws import Screw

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
class Rounded(Prism):
    """A box with its corners rounded by r, seen from above: true arcs (user, Dec 10: no segments). Its points
    are the box's corners."""

    r: float = 0.0

    def face(self) -> Face:
        from build123d import RectangleRounded

        xs, ys = [x for x, _ in self.points], [y for _, y in self.points]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        return Pos((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2) * RectangleRounded(w, h, self.r).faces()[0]


def rounded(name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, r: float) -> Prism:
    """A box with its corners rounded by r, seen from above (true arcs)."""
    r = min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)
    if r <= 0.01:
        return box(name, x0, y0, x1, y1, z0, z1)
    return Rounded(name, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), z0, z1, r)


@dataclass(frozen=True)
class Filleted(Prism):
    """A Prism with its corners rounded seen from above (user, Dec 10: nothing to catch on during assembly):
    radii[i] at points[i], 0 sharp; the reflex corners too. A fillet OCCT can't make (a radius longer than an
    edge allows) is tried at half the radius, then a quarter, then left sharp: corner by corner."""

    radii: tuple[float, ...] = ()

    def face(self) -> Face:
        face = super().face()
        for (x, y), r in sorted(zip(self.points, self.radii), key=lambda pr: -pr[1]):  # the big ones first
            for k in range(3 if r > 0 else 0):
                corner = [v for v in face.vertices() if abs(v.X - x) < 1e-6 and abs(v.Y - y) < 1e-6]
                try:
                    face = face.fillet_2d(r * 0.5**k, corner)
                    break
                except (RuntimeError, ValueError):
                    continue
        return face


def filleted(name: str, points, z0: float, z1: float, radii) -> Prism:
    """A Prism from its outline's points (in order), each corner rounded by its radius (one for all, or one each)."""
    points = tuple(points)
    radii = tuple(radii) if isinstance(radii, (tuple, list)) else (radii,) * len(points)
    return Filleted(name, points, z0, z1, radii)


@dataclass(frozen=True)
class KeyboardSpec:
    """One keyboard module (see the module docstring for the frame).

    blocks     the prisms and posts it's made of
    lip_top    the top of the case's lips around it (over the tabs, over the rear strip): the fit gauge's top
    extras     room that moves with it (grown and swept like the blocks)
    room       room in the case that stays free and doesn't move: open over the keys, cable channels
               (grown, not swept)
    connector  the block the adapter board plugs into from below: the "mezzanine" datum is on its underside
    screws     the posts a screw goes into from below, `engage` mm deep (the rest of it is the case's boss)
    removal    its way out of the case, from where it sits: moves (moves.py), the first one first
    source     where the numbers come from
    """

    name: str
    blocks: tuple[Block, ...]
    lip_top: float
    extras: tuple[Block, ...] = ()
    room: tuple[Block, ...] = ()
    connector: str = ""
    screws: tuple[str, ...] = ()
    screw: Screw | None = None
    engage: float = 2.0
    removal: tuple[Move, ...] = ()
    source: str = ""


def _prism(face: Face, z0: float, z1: float) -> Part:
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0, dir=(0, 0, 1))


def _union(solids: list) -> Part:
    return Part((solids[0] + solids[1:]).clean().wrapped) if len(solids) > 1 else Part(solids[0].wrapped)


def _slid(face: Face, dx: float, dy: float) -> Face:
    """Everything the face covers on its way along (dx, dy): the sweep of a thin prism, its bottom face."""
    if abs(dx) + abs(dy) < 1e-6:
        return face
    return cache.solid_sweep(_prism(face, 0, 1), (dx, dy, 0)).faces().sort_by(Axis.Z)[0]


class Keyboard:
    def __init__(self, spec: KeyboardSpec):
        self.spec = spec
        names = [b.name for b in (*spec.blocks, *spec.extras, *spec.room)]
        if len(set(names)) != len(names):
            raise ValueError(f"{spec.name}: two blocks with one name")
        if spec.connector and spec.connector not in [b.name for b in spec.blocks]:
            raise ValueError(f"{spec.name}: connector {spec.connector!r} isn't one of its blocks")
        posts = {b.name: b for b in spec.blocks if isinstance(b, Post)}
        if any(name not in posts for name in spec.screws):
            raise ValueError(f"{spec.name}: screws {spec.screws}: each must be one of its posts {list(posts)}")
        if spec.screws and spec.screw is None:
            raise ValueError(f"{spec.name}: screws without a screw: which one?")
        self.posts = [posts[name] for name in spec.screws]  # the screwed posts
        self.datums = self._datums()

    def _datums(self) -> dict[str, Location]:
        """mezzanine: the middle of the connector's underside, Z down (out of the keyboard), X along K's X.
        The adapter board's top face goes here, the middle of its mezzanine socket under it (as in the
        prototype: the socket takes the keyboard's plug from below)."""
        if not self.spec.connector:
            return {}
        block = next(b for b in self.spec.blocks if b.name == self.spec.connector)
        c = block.face().center()
        return {"mezzanine": Plane((c.X, c.Y, block.z0), x_dir=(1, 0, 0), z_dir=(0, 0, -1)).location}

    def screw_places(self) -> list[Location]:
        """Where each screw is: its head's bearing face under the post, Z up into the post."""
        reach = self.spec.screw.length - self.spec.engage if self.spec.screw else 0
        return [Location((p.x, p.y, p.z0 - reach)) for p in self.posts]

    def screws(self) -> list[Part]:
        return [loc * self.spec.screw.body() for loc in self.screw_places()]

    def screw_negatives(self, depth: float = 20.0) -> list[Part]:
        """The holes for the screws: through the boss under each post, the head's pocket `depth` mm down."""
        return [loc * self.spec.screw.negative(depth) for loc in self.screw_places()]

    def body(self) -> Part:
        """The keyboard as its blocks: for the viewer and for checks."""
        return _union([_prism(b.face(), b.z0, b.z1) for b in self.spec.blocks])

    def footprint(self) -> Shape:
        """Everything seen from above: the blocks' outlines joined, at z = 0."""
        faces = [b.face() for b in self.spec.blocks]
        return (faces[0] + faces[1:]).clean()

    def keepout(self, clearance: Clearance = KEYBOARD, up=(0, 0, 1), removal: bool = True) -> Part:
        """The pocket: every block and extra grown by the gaps for the printer's `up` (in K; the default: the
        case prints lying flat) and swept along the way out (removal=False: where it sits only), and the
        room, grown only."""
        g = clearance.gaps(up)

        def grown(blocks):
            return [_prism(grow(b.face(), g), b.z0 - g.z0, b.z1 + g.z1) for b in blocks]

        moving = grown((*self.spec.blocks, *self.spec.extras))
        if removal and self.spec.removal:  # block by block: the sweep of a union is the union of the sweeps,
            moving = [swept(m, list(self.spec.removal)) for m in moving]  # and solidsweep likes simple prisms
        return _union(moving + grown(self.spec.room))

    def room_of(self, name: str, clearance: Clearance = KEYBOARD, up=(0, 0, 1)) -> Part:
        """One block's or extra's part of the pocket, as keepout() makes it (grown, swept along the way out): what
        a bar beside it leaves open is then the case's hole (user, Dec 13: post 1's slot in the AB bar)."""
        g = clearance.gaps(up)
        b = next(b for b in (*self.spec.blocks, *self.spec.extras) if b.name == name)
        room = _prism(grow(b.face(), g), b.z0 - g.z0, b.z1 + g.z1)
        return swept(room, list(self.spec.removal)) if self.spec.removal else room

    def placed(self, moves: list[Move] | None = None) -> Part:
        """The keyboard where the moves take it (default: the whole way out), for checks."""
        body = self.body()
        for move in self.spec.removal if moves is None else moves:
            body = Pos(*move.vector) * body if isinstance(move, Slide) else body.rotate(move.axis, move.angle)
        return body

    def fit_gauge(
        self,
        clearance: Clearance = KEYBOARD,
        wall: float = 2.4,  # around the pocket
        ledge: float = 3.0,  # under the plate's edge, inwards
        floor: float = 1.2,  # under the lowest thing under the keyboard; the ribs' height
        boss: float = 10.0,  # the round bosses under the screwed posts
        rib: float = 4.0,  # from the bosses to the wall
    ) -> Part:
        """A quick print to check the pocket (see the module docstring), in K: its underside is the bed."""
        room = self.keepout(clearance)
        g = clearance.gaps()
        bottom = room.bounding_box().min.Z - floor  # the lowest thing under the keyboard
        if self.posts:  # the screw heads sink into the underside
            bottom = min([bottom] + [loc.position.Z - self.spec.screw.under for loc in self.screw_places()])
        top = self.spec.lip_top
        foot = self.footprint()
        dx = sum(m.vector[0] for m in self.spec.removal if isinstance(m, Slide))  # the way out, seen from above
        dy = sum(m.vector[1] for m in self.spec.removal if isinstance(m, Slide))
        outer = _slid(offset(foot, g.x1 + wall, kind=Kind.INTERSECTION).faces()[0], dx, dy)
        inner = offset(foot, -ledge, kind=Kind.INTERSECTION)
        outer_prism = Pos(0, 0, bottom) * extrude(outer, amount=top - bottom, dir=(0, 0, 1))
        gauge = Pos(0, 0, bottom) * extrude(outer - inner, amount=top - bottom, dir=(0, 0, 1))
        ob = outer.bounding_box()
        for p in self.posts:  # a boss up to the post's underside (less the gap), a rib to the nearer wall
            pad = Pos(p.x, p.y, bottom) * Cylinder(boss / 2, p.z0 - g.z0 - bottom, align=BOTTOM)
            to = ob.min.Y if p.y - ob.min.Y < ob.max.Y - p.y else ob.max.Y  # the nearer of front and rear
            bar = Pos(p.x, (p.y + to) / 2, bottom) * Box(rib, abs(to - p.y), floor, align=BOTTOM)
            gauge = gauge + pad + (bar & outer_prism)
        gauge = gauge - room
        for negative in self.screw_negatives():
            gauge = gauge - negative
        return Part(gauge.clean().wrapped)
