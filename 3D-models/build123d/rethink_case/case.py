"""The case: one body around the keyboard and the parts under it, modeled in the keyboard frame K.

The skeleton (M3), what the features (M5) go into:

    bays       each part under the keyboard (Bay): where its own frame sits in K, its way out from there
    rooms      the keyboard's pocket (keyboard.py) and every bay's keepout swept along its way out (moves.py),
               with the gaps for the way the case prints: the printer's up in K (frames.py, clearance.py)
    layers     where a room's top comes closer than `min_layer` under another room's bottom, the layer of case
               between them goes too: it wouldn't print well and would hold nothing
    stack-up   the top: the keyboard's lip_top. The bottom: parallel to the desk (kb_angle), `floor` under the
               lowest room, `pocket_floor` under a part's pocket (the CB's USB-C), and low enough for the
               screw heads to sink in (its "set by" says which)
    outline    a rectangle with round corners around every room, the walls added: `side` left and right,
               `front`, `rear`. The underside's outer edge chamfered (`edge`)
    body       the outline from the bottom up to the top, less the rooms, the layers and the screws' holes,
               all cut at once; the convex corners inside rounded (walls.round, Case.rounded)
    standoffs  under each screwed post the case stays solid, unless a bay's way passes there: standoffs() says
               which. That post's boss then goes onto the bar that fills the way (as in the prototype)

Features (M5):

    bars       (BarSpec) a separate print that holds a bay's part once it's in: a strap across its way out
               against its edge, lips over the edge, snap fits (snapshroom.py: the socket in the bar, the pin
               standing on the case), a notch in the case to lift it by, room for cables. It goes in after the
               part, from above, and comes out upwards once the keyboard is off. A tray (the battery's) is a
               bar too: it fills a bay's bigger hole (Bay.hole) around the part. So are the panels (the CB's
               top and rear panels, printed on their outer faces, with windows in a second material: the pin
               on the panel, the socket in the case). The case gets a pocket for each (BAR_GAP all round but
               under it: it rests on the case), the pins or sockets, and the room that belongs to it
    cuts       (CaseSpec.cuts) other negatives by name: cable channels
    profile    (Profile, M7 second try) the palm rest in front of the keyboard, the sides with it, a chamfer
               between them (lofted sections cut from the block), a fillet along the outer top edges. Round the
               keyboard's opening (Profile.opening): behind the sides the rim (the opening's outline at the top,
               its corners rounded) chamfered as the sides are; the palm rest's edge rounded. The opening's
               corners in front are the keyboard's own (rounded in its model)
    legs       (CaseSpec.legs, legs.py: Legs) what it stands on: silicone strips in slots along the front and the
               rear, folding legs at the rear corners (user, Dec 16-18; the snap-on legs and rubber cords, Feet,
               dropped Dec 18): their negatives cut from the body, the parts placed (strips(), folding_legs())
    logo       (CaseSpec.logo, logo.py) grooved into the underside: a "stealth" logo (user, Dec 11)

Checks (checks.py and here): valid, the parts at rest don't touch it, no way out cuts the case's top outside
the keyboard's opening, rooms closer than a wall, standoffs, overhangs, the printer.

To compare cases (angles, print directions): summary(). A test print of one place: crop().
"""

import copy
import math
from dataclasses import dataclass, replace
from functools import cached_property
from itertools import accumulate, combinations, product

from build123d import Align, Axis, Box, Compound, Cylinder, Edge, Face, Kind, Location, Part, Plane, Pos, RectangleRounded, Shape, Solid, Vector, Wire, extrude, offset, revolve

from rethink_case import cache
from rethink_case.checks import H2D, Printer, faults, fits, overhangs, problems
from rethink_case.clearance import KEYBOARD
from rethink_case.frames import Frames, on_bed
from rethink_case.keyboard import Keyboard, Post, Prism
from rethink_case.legs import Legs
from rethink_case.logo import Logo
from rethink_case.moves import Move, Slide

EPS = 1e-6
UP_FROM_BASE = (Align.CENTER, Align.CENTER, Align.MIN)
BELOW = (Align.CENTER, Align.CENTER, Align.MAX)
SHELL = 0.8  # mm of walls, top and bottom skins all round, for the filament estimate (2 perimeters of 0.4)
INFILL = 0.15  # inside the shell
BAR_GAP = 0.1  # mm: around a bar in its pocket, and over it (under it none: it rests on the case)
PETG = 1.27  # g/cm³
SOCKET_UP = dict(preload90=0.2, gap_side=0.85)  # the case's sockets that open up (user, Dec 23, 2026: a bar's second pin and the top
# panel's crushed one arm at the first push). A bar's first pin finds its socket's middle by itself; the second can't, the bar is held:
# a pin 0.1 to the side bends one arm 0.1 further, and the table's slot (gap_side 0.6: 0.65 for a bend of 0.6) stops it there, so the
# pin crushes it. 0.3 more to give, and the first push as on SnapShroom's plates 8 to 11 (preload90 0.2; M has 0.25, MF's 0.3 broke
# 2 of 3). The pins are the released ones: bars printed before fit
LOGO_COVER = 0.8  # mm of case over the logo's groove at least (4 layers of 0.2): its ceiling, a bridge


@dataclass(frozen=True)
class Walls:
    """The case's thicknesses (mm). The defaults give the Fusion prototype's T420 case outline (294 x 170)."""

    side: float = 2.85  # left and right of the rooms (3.0 from the keyboard's plate)
    front: float = 8.55  # in front of the rooms: the palm rest's edge (its profile: M7)
    rear: float = 1.45  # behind the rearmost room (the Control Board's USB-C): flat, the plug's recess goes in (M5)
    floor: float = 1.5  # under every room, at least
    pocket_floor: float = 0.8  # under a part's pocket (BoardSpec.pockets: the CB's USB-C), at least (user, Dec 9)
    corner: float = 3.0  # the outline's corners, seen from above
    min_layer: float = 1.0  # a level layer of case thinner than this between two rooms goes (5 layers of 0.2)
    edge: float = 0.0  # the underside's outer edge chamfered by this (user, Dec 10: no sharp edge; Dec 11: a chamfer; 0: none)
    round: float = 0.0  # the convex corners inside rounded by this (Case.rounded; user, Dec 13: round the bars and the
    # FFC tunnel; 0: none)
    rim: float = 0.0  # the convex level edges inside where a floor drops down a wall rounded by this, or half of it
    # (Case.rounded; user, Dec 13: not a ceiling's, not where something fits; 0: none)
    corners: tuple[float, ...] = ()  # instead of both: the convex vertical corners inside, the biggest of these radii that
    # comes out clean (corners.py; user, Dec 23, the E480); (): none


@dataclass(frozen=True, eq=False)
class Bay:
    """A part in the case. `at` puts the part's own frame into K, `removal` takes it out from there (moves in K,
    the first one first: the way in is the same backwards).

    part  a Board (parts/board.py) or a Battery (parts/battery.py): anything with keepout(up=...) and shape()
    hole  a bigger room than the part needs, in K (a Prism): it fits other parts of its kind (other batteries),
          and a tray (a BarSpec) fills what this part doesn't
    rooms, swept  a way out that is tilted: only the first `swept` moves are swept, `rooms` (Prisms in K) give the room
          for the rest (user, Dec 21: the adapter board; level boxes, one ceiling, not a tilted sweep's slopes)
    """

    name: str
    part: object
    at: Location
    removal: tuple[Move, ...] = ()
    hole: Prism | None = None
    rooms: tuple[Prism, ...] = ()
    swept: int | None = None  # None: all of them

    def up(self, up) -> tuple[float, float, float]:
        """The printer's `up` (given in K) in the part's own frame."""
        frame, u = Plane(self.at), Vector(*up)
        return (u.dot(frame.x_dir), u.dot(frame.y_dir), u.dot(frame.z_dir))

    def shape(self) -> Shape:
        """The part where it sits, in K."""
        return self.at * self.part.shape()

    def keepout(self, up=(0, 0, 1), pockets: bool = True) -> Part:
        """Its keepout where it sits, in K, with the gaps for the printer's `up` (in K). pockets=False:
        without its pockets' blocks (a Board's BoardSpec.pockets)."""
        if pockets or not hasattr(self.part, "pockets"):
            return self.at * self.part.keepout(up=self.up(up))
        return self.at * self.part.keepout(up=self.up(up), pockets=False)

    def pockets(self, up=(0, 0, 1)) -> dict[str, Part]:
        """Its pockets' blocks where it sits, in K, by name: a thinner floor under them (Walls.pocket_floor)."""
        found = self.part.pockets(up=self.up(up)) if hasattr(self.part, "pockets") else {}
        return {name: self.at * block for name, block in found.items()}

    def room(self, up=(0, 0, 1)) -> Part:
        """Its keepout swept along the way out: the room it needs in the case. With its hole."""
        from rethink_case.moves import swept

        room = swept(self.keepout(up), list(self.removal[: self.swept]))
        more = [_prism(p) for p in ((self.hole,) if self.hole else ()) + self.rooms]
        return Part((room + more).clean().wrapped) if more else room

    def placed(self, shape: Shape, moves: list[Move] | None = None) -> Shape:
        """`shape` (in K) where the moves take it (default: the whole way out)."""
        for move in self.removal if moves is None else moves:
            shape = Pos(*move.vector) * shape if isinstance(move, Slide) else shape.rotate(move.axis, move.angle)
        return shape


@dataclass(frozen=True)
class BarSpec:
    """A bar (or a tray) that holds a bay's part (see the module docstring). Everything in K.

    bay     the bay whose part it holds, or "keyboard" (the E480's hooks)
    blocks  its shape: Prisms, Posts or solids, joined. The lowest z0 is its underside: it rests on the case
            there. The case gets a pocket round each, BAR_GAP bigger (Prisms and Posts: over it too, not under
            it; solids: all round), unless `pocket` gives it
    cuts    taken out of it: room for cables
    snaps   each snap fit: (x, y), (x, y, z) or (x, y, z, size), the middle of its socket's block across the
            way in, z the face where the parts meet (default: the underside), size its own (default: `snap`). Socket "bar": the socket in the bar, the pin
            on the case's floor, pointing up. Socket "case" (user, Dec 10: the pins on the bars, the sockets in
            the case): the pin on the part, the socket in the case. The sockets' arms bend along X or Y,
            whichever fits
    pry     notches in the case beside it, deeper than its underside: a screwdriver lifts it from there
    snap    the snap fit's size (SnapShroom's table: "S", "M", "L")
    """

    bay: str
    blocks: tuple[Prism | Post, ...]
    cuts: tuple = ()  # Prisms, Posts or solids (Part) in K
    snaps: tuple[tuple, ...] = ()  # (x, y), (x, y, z) or (x, y, z, size): z its underside there (default: the lowest)
    pry: tuple[Prism, ...] = ()
    snap: str = "M"
    name: str = ""  # default: the bay's name. A bay can have several (the CB: its bar and its panels)
    socket: str = "bar"  # "bar" or "case": which one has the socket (see above)
    insert: tuple[float, float, float] | None = None  # the way the pin goes into its socket, in K (default: up
    # into the bar for socket "bar", down into the case for "case")
    print_up: tuple[float, float, float] = (0.0, 0.0, 1.0)  # up while it prints, in K: (0, 0, 1) on its underside
    windows: tuple = ()  # its second material (translucent caps over lights): solids of their own, in its export
    room: tuple = ()  # more case taken away for it: tunnels for light, the travel of its moving parts
    lifts: bool = True  # False: it doesn't come out straight up (a tongue under the case's top, a slider)
    floor: bool = True  # False: it goes down through the case's bottom (a piece of the wall): no floor under it
    arms: tuple[float, float, float] | None = None  # the way its snaps' arms should bend, tried first
    pocket: tuple = ()  # its pocket in the case, when growing its blocks isn't right (a panel in the rear face:
    # its pins start on the pocket's floor, so that floor is the panel's face)
    over: tuple = ()  # rooms over it that join its pocket (fused with it: their walls go on from the pocket's; user,
    # Dec 13: a room of its own, a little bigger, left 0.05 ledges round the pocket's top)
    outside: tuple = ()  # pieces of it outside the case's outline (a handle standing proud): kept, not cut to it
    supports: tuple = ()  # support enforcers for its print (in K): under what hangs in the air as it prints (a
    # panel's tongue; user, Dec 15), exported with it (printing.printed_bar)
    bridges: tuple = ()  # narrow bridges in it (in K): a modifier's, so that they slice as bridges, not as overhang walls
    # (the top panel's button's; user, Dec 23, 2026)

    @property
    def key(self) -> str:
        return self.name or self.bay

    @property
    def underside(self) -> float:
        return min(b.z0 if isinstance(b, (Prism, Post)) else b.bounding_box().min.Z for b in self.blocks)

    @property
    def way_in(self) -> tuple[float, float, float]:
        """The way its pins go into their sockets."""
        return self.insert or ((0.0, 0.0, 1.0) if self.socket == "bar" else (0.0, 0.0, -1.0))


@dataclass(frozen=True)
class Profile:
    """The palm rest and the sides in front of the keyboard (M7, second try; user, Dec 18). Each stretch of the
    keyboard opening's front edge has the palm rest `palm` under the case's top behind it; from there a curve
    (a quarter ellipse, level at its start) drops to `front` at the front face, `steep` degrees from level there
    (the edge's round turns it vertical). Where two stretches meet, the one further back has its start eased to
    the other's over `ease`, beside the step. The sides (left and right of the opening, the case's top) drop
    with it, from where their stretch starts, to the same `front`: `palm` over the palm rest, less and less. A 45°
    chamfer runs between them, its top edge `chamfer` out of the opening's sides, from `rear` to the front: beside
    the keyboard the opening's wall cuts it, over the palm rest it goes down to the palm rest, and it flattens out
    as the two meet at the front. Behind `rear` the rim takes over (opening(): user, Dec 18, the chamfer all round
    the opening at the top)."""

    starts: tuple[tuple[float, float, float], ...]  # (x0, x1, y) each, left to right, in K: the opening's front
    # edge (its room's), stretch by stretch: the slope starts at y
    sides: float  # |x| of the opening's (its room's) left and right sides
    rear: float  # y where the sides' chamfer hands over to the rim's
    rim: tuple[tuple[float, ...], ...] = ()  # the opening's outline at the case's top behind `rear`: (x, y, r) or
    # (x, y, r, c) in K, from the left side at `rear` round to the right side at `rear`, each corner rounded by r seen
    # from above (0: sharp); c the chamfer's depth on the edge from there to the next point (else `chamfer`). The
    # case in it goes from `ledge` up, as far back as its rounded corners, and the chamfer runs along it
    palm: float = 2.0  # the palm rest this much under the case's top
    front: float = -3.0  # z where the slopes meet the front face
    steep: float = 80.0  # their angle there, degrees from level
    ease: float = 10.0  # mm: beside a step in the front edge
    fade: float = 5.0  # the chamfer is gone this far behind the front face (the case's corners, 3.0 round, and the
    # edge's round meet the palm rest's curve only)
    chamfer: float = 1.0  # 45°: its top edge this far out of the opening's sides, its foot as far into the palm rest
    # past them as the palm rest is lower than the chamfer's depth beside the keyboard
    corner: float = 1.0  # the radius of the front edge's corners seen from above (the room's: the keyboard's own)
    steps: tuple = ()  # the same for each step between two stretches, left to right: a radius, or one for each of its two
    # corners (0: sharp, the case's own corner only: a sharp corner of the opening needs a small one, or OCCT's cut of the
    # whole case silently does nothing: the E480's, Dec 22); default: `corner` at all of them
    round: float = 0.5  # the level edge where the palm rest meets the opening rounded (user, Dec 18: all along; 0: not)
    ledge: float = 2.3  # the opening's walls stand on this (the plate's top)
    edge: float = 1.0  # the fillet along the outer top edges, the rear one too (0: none). The top panel's
    # flange (1.6) keeps 0.6 at the rear edge

    def start(self, x: float) -> float:
        """The y where the palm rest's slope starts at x."""
        for i, (x0, x1, y) in enumerate(self.starts):
            if x0 - 1e-9 <= x <= x1 + 1e-9:
                for j, d in ((i - 1, x - x0), (i + 1, x1 - x)):
                    if 0 <= j < len(self.starts) and self.starts[j][2] < y and d < self.ease:
                        return y + (self.starts[j][2] - y) * _smooth(1.0 - d / self.ease)
                return y
        return self.starts[0][2] if x < self.starts[0][0] else self.starts[-1][2]

    def _ellipse(self, start: float, top: float, face: float) -> tuple[float, float, float]:
        """The quarter ellipse from `start` (level, `palm` under `top`) to the front face (y `face`, z `front`,
        `steep` there): its half axes along y and z and its angle at the front face."""
        a, b = start - face, top - self.palm - self.front
        k = a * math.tan(math.radians(self.steep)) / b
        if k <= 2.0:
            raise ValueError(f"profile: the slope from y {start:.2f} is too short to drop {b:.2f} at {self.steep}°")
        c = 1.0 / (k - 1.0)  # cos of the angle at the front face
        end = math.acos(c)
        return a / math.sin(end), b / (1.0 - c), end

    def curve(self, start: float, top: float, face: float, kind: str = "palm", part: str = "all", n: int = 24) -> list[tuple[float, float]]:
        """(y, z) along the slope from `start` to the front face (y `face`): the palm rest's ("palm"), the side's
        ("side") or the chamfer's carried on as far again past its top edge ("out": the side's height over the
        palm rest twice). The sides come down to the palm rest `fade` in front of the face: `part` "back" is the
        curve till there, "front" the rest (the palm rest's, across)."""
        half_y, half_z, end = self._ellipse(start, top, face)
        level, until = top - self.palm, face + self.fade
        split = math.asin(min((start - until) / half_y, 1.0))
        t0, t1 = {"all": (0.0, end), "back": (0.0, split), "front": (split, end)}[part]
        found = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            y, z = start - half_y * math.sin(t), level - half_z * (1.0 - math.cos(t))
            side = z + self.palm * (1.0 - _smooth(min(max((start - y) / (start - until), 0.0), 1.0)))
            found.append((y, {"palm": z, "side": side, "out": 2.0 * side - z}[kind]))
        return found

    def section(self, x: float, start: float, top: float, face: float, kind: str = "palm", part: str = "all") -> Wire:
        """What goes from the case at x (a closed wire in the YZ plane there): over the curve; behind its start
        over the level (the palm rest's, or the chamfer's carried on: from the rear corners on; the side's from
        the start); in front of the front face (the slope carried on 2.0 past it) for "all" and "front" (that
        one from `fade` in front of the face on: behind it a wall), to `fade` in front of it for "back"."""
        half_y, half_z, end = self._ellipse(start, top, face)
        pts = self.curve(start, top, face, kind, part)
        steep, high = math.radians(self.steep), top + 2.0 * self.palm + 5.0
        at = lambda y, z: Vector(x, y, z)  # noqa: E731
        if part == "front":
            head = [at(pts[0][0], high), at(*pts[0])]
        else:
            flat = {"palm": top - self.palm, "side": top, "out": top + self.palm}[kind]
            back = start if kind == "side" else self.rear
            head = [at(back, high), at(start, flat)] if kind == "side" else [at(back, high), at(back, flat), at(start, flat)]
        if part == "back":
            tail = [at(pts[-1][0], high), head[0]]
        else:
            past = (pts[-1][0] - 2.0, pts[-1][1] - 2.0 * math.tan(steep))
            tail = [at(past[0], past[1]), at(past[0], high), head[0]]
        split = math.asin(min((start - face - self.fade) / half_y, 1.0))
        tangent = lambda t: (0.0, -half_y * math.cos(t), -half_z * math.sin(t))  # noqa: E731
        back = lambda: Edge.make_spline([at(*p) for p in self.curve(start, top, face, kind, "back")], tangents=[(0, -1, 0), tangent(split)])  # noqa: E731
        front = lambda: Edge.make_spline([at(*p) for p in self.curve(start, top, face, kind, "front")], tangents=[tangent(split), tangent(end)])  # noqa: E731
        # "all" in the same two pieces: the palm rest's front part the same curve as beside it (part "front")
        slope = {"all": lambda: [back(), front()], "back": lambda: [back()], "front": lambda: [front()]}[part]()
        edges = [Edge.make_line(p, q) for p, q in zip(head, head[1:])] + slope
        edges += [Edge.make_line(p, q) for p, q in zip([at(*pts[-1])] + tail, tail)]
        return Wire(edges)

    def negatives(self, top: float, face: float, out: float) -> list[Solid]:
        """What goes from the case: the palm rest across (a ruled loft where the start is the same, a smooth one
        through 7 sections where it eases); each side behind `fade` in front of the face: the chamfer (ruled: the
        palm rest's section where its foot is, the "out" one as far past its top edge) and the side's top
        (ruled, from 1.0 inside the chamfer's top edge, where the chamfer is lower, to `out`, past the case); in
        front of that the palm rest's curve across the side (the round of the case's corner meets one surface)."""
        foot, edge = self.sides + self.chamfer - self.palm, self.sides + self.chamfer
        xs = {-foot, foot}
        for x0, x1, _ in self.starts:
            for b in (x0, x1):
                xs |= {v for v in (b - self.ease, b, b + self.ease) if -foot < v < foot}
        xs = sorted(xs)
        found = []
        for a, b in zip(xs, xs[1:]):
            at = [a + (b - a) * k / 6 for k in range(7)]
            starts = [self.start(min(max(v, a + 1e-6), b - 1e-6)) for v in at]
            if max(starts) - min(starts) < 1e-9:
                found.append(Solid.make_loft([self.section(a, starts[0], top, face), self.section(b, starts[0], top, face)], ruled=True))
            else:
                found.append(Solid.make_loft([self.section(v, s, top, face) for v, s in zip(at, starts)]))
        for sx in (-1.0, 1.0):
            start = self.start(sx * foot)
            pair = lambda x0, x1, k0, k1, part: Solid.make_loft(  # noqa: E731
                [self.section(x0, start, top, face, k0, part), self.section(x1, start, top, face, k1, part)], ruled=True
            )
            found.append(pair(sx * foot, sx * (2 * edge - foot), "palm", "out", "back"))
            found.append(pair(sx * (edge - 1.0), sx * out, "side", "side", "back"))
            found.append(pair(sx * foot, sx * out, "palm", "palm", "front"))
        return found

    def opening(self, top: float) -> list[Part]:
        """What goes from the case round the keyboard's opening besides its room (user, Dec 18): inside the rim, as
        far back as its rounded corners, everything from `ledge` up (the case the keys' way out left at the rear
        lip's ends, 1.0 wide beside the sides; the rim's corners rounded; behind them, under the top bar's
        overhang, the case's tongue stays); the 45° chamfer along the rim (`chamfer` deep, as the sides', or the
        edge's own depth); the level edge where the palm rest meets the opening rounded (`round`): the stretches
        and the steps between them, their corners `corner` round as the room's, to `corner` short of the sides
        (there the chamfer comes down to the palm rest)."""
        found = []  # each section (s, z: s into the case from the wall) from e into the room: no tool's face on a wall
        if self.rim:
            y0, y1 = self.rear - 1.0, max(p[1] + p[2] for p in self.rim if p[2] > 0.0)
            inside = Pos(0, 0, self.ledge) * extrude(_chain_face(self.rim), amount=top + 10.0 - self.ledge, dir=(0, 0, 1))
            found.append(Part((inside & Pos(0, (y0 + y1) / 2, 0) * Box(1000.0, y1 - y0, 1000.0)).wrapped))
            depth = [p[3] if len(p) > 3 else self.chamfer for p in self.rim]  # each edge's, from its first point
            found += _along(self.rim, True, lambda e, i: [(-e, top - depth[i], None), (0.0, top - depth[i], None), (depth[i], top, None), (depth[i], top + 1.0, None), (-e, top + 1.0, None)])
        if self.round:
            q, z, h = self.round, top - self.palm, 1.0 - math.sqrt(0.5)
            pts = [(-(self.sides - self.corner), self.starts[0][2], 0.0)]
            steps = self.steps or (self.corner,) * (len(self.starts) - 1)
            for (_, x1, y), (_, _, y1), r in zip(self.starts, self.starts[1:], steps):
                r0, r1 = r if isinstance(r, tuple) else (r, r)
                pts += [(x1, y, r0), (x1, y1, r1)]
            pts.append((self.sides - self.corner, self.starts[-1][2], 0.0))
            arc = (q * h, z - q * h)  # the round's middle: the quarter circle round (q, z - q)
            found += _along(tuple(pts), False, lambda e, i: [(-e, z - q, None), (0.0, z - q, arc), (q, z, None), (q, z + 1.0, None), (-e, z + 1.0, None)])
            found += self._fading(z)
        return found

    def _fading(self, level: float) -> list[Part]:
        """The palm rest's edge's round (`round`, at z `level`) carried on round the opening's front corners, down to nothing where
        the sides' chamfer's foot meets the edge: with a palm rest less than `chamfer` + `corner` under the top that is
        past the corner's start (the E480's; user, Dec 22: it ended there square, a step at x 142.9). None else."""
        r, inner = self.corner, self.sides - self.corner  # the corner's round's middle's |x|
        foot = self.sides + self.chamfer - self.palm
        if foot <= inner + 1e-6:
            return []
        until, found = 0.95 * math.asin(min((foot - inner) / r, 1.0)), []
        for sx, y in ((-1.0, self.starts[0][2]), (1.0, self.starts[-1][2])):
            wires = []
            for k in range(5):
                a, gone = until * k / 4, _smooth(k / 4)
                q, z = max(self.round * (1.0 - gone), 0.05), level + 0.1 * gone  # it leaves the case at the top: no end face
                h, off = q * (1.0 - math.sqrt(0.5)), 0.03 * _smooth(min(k * 0.75, 1.0))  # `off` into the room: where the
                # round ran out into the corner's wall in one direction, OCCT left faces of nothing
                at = lambda s, up: Vector(sx * (inner + (r + s) * math.sin(a)), y + r - (r + s) * math.cos(a), up)  # noqa: E731
                pts = [at(-0.05 - off, z - q), at(-off, z - q), at(q - off, z), at(q - off, z + 1.0), at(-0.05 - off, z + 1.0)]
                edges = [Edge.make_line(p, w) for p, w in zip(pts, pts[1:] + pts[:1])]
                edges[1] = Edge.make_three_point_arc(pts[1], at(h - off, z - h), pts[2])
                wires.append(Wire(edges))
            found.append(Part(Solid.make_loft(wires).wrapped))
        return found


@dataclass(frozen=True, eq=False)
class CaseSpec:
    name: str
    keyboard: Keyboard
    bays: tuple[Bay, ...]
    walls: Walls = Walls()
    frames: Frames = Frames()
    bars: tuple[BarSpec, ...] = ()
    cuts: tuple[tuple[str, Prism], ...] = ()  # other negatives by name (in K): cable channels
    legs: Legs | None = None
    profile: Profile | None = None
    logo: Logo | None = None  # grooved into the underside
    pin_up: tuple[float, float, float] | None = None  # the case's print the pins on the bars are placed for (in K;
    # default: this one): the flat case's, so a bar is the same at every angle, only its sockets turn (user, Dec 13)
    sharp: tuple[Prism, ...] = ()  # places (in K) where the edges stay sharp: no corner or rim round in them (user,
    # Dec 16: a ledge's round not wanted)
    fills: tuple = ()  # Prisms or solids: case put back after everything is cut (in K): lips over a board's edge (the E480's AB)


@dataclass
class Layer:
    """A layer of case thinner than min_layer between two rooms: it goes."""

    under: str  # the room under it (its top face)
    over: str  # the room over it (its bottom face)
    thickness: float
    solid: Part

    @property
    def area(self) -> float:
        return self.solid.volume / self.thickness


class Case:
    """A case from its spec (see the module docstring). Every stage is built on first use and kept."""

    def __init__(self, spec: CaseSpec):
        names = ["keyboard", *(b.name for b in spec.bays)]
        if len(set(names)) != len(names):
            raise ValueError(f"{spec.name}: two bays with one name (or one called 'keyboard')")
        if unknown := [bar.bay for bar in spec.bars if bar.bay not in (*names, "keyboard")]:
            raise ValueError(f"{spec.name}: bars for bays it doesn't have: {unknown}")
        if len({bar.key for bar in spec.bars}) != len(spec.bars):
            raise ValueError(f"{spec.name}: two bars with one name")
        self.spec = spec
        self.notes: list[str] = []  # what a feature had to leave out (a socket that doesn't fit, a fillet that failed)
        self.snap_sizes: dict[str, list[str]] = {}  # bar -> each of its snaps' size (SnapShroom's table), as `snaps`
        self.keyboard = spec.keyboard
        self.frames = spec.frames
        self.walls = spec.walls
        self.up = tuple(spec.frames.print_up)  # the printer's up in K: every gap follows it

    # --- Rooms
    @cached_property
    def rooms(self) -> dict[str, Part]:
        """name -> the room it needs: "keyboard" (its pocket, swept along its way in) and every bay's."""
        rooms = {"keyboard": self.keyboard.keepout(up=self.up)}
        return rooms | {b.name: b.room(self.up) for b in self.spec.bays}

    @cached_property
    def layers(self) -> list[Layer]:
        """The thin layers of case between two rooms: a level top face of one under a level bottom face of
        another (or of itself), less than min_layer apart, over the area they share seen from above."""
        tops = {name: _level(room, +1) for name, room in self.rooms.items()}
        bottoms = {name: _level(room, -1) for name, room in self.rooms.items()}
        found = []
        for under, over in product(self.rooms, repeat=2):
            for top, bottom in product(tops[under], bottoms[over]):
                z0, z1 = top.center().Z, bottom.center().Z
                if not EPS < z1 - z0 < self.walls.min_layer:
                    continue
                if not _near_xy(top.bounding_box(), bottom.bounding_box()):
                    continue
                shared = (Pos(0, 0, -z0) * top) & (Pos(0, 0, -z1) * bottom)
                if shared is None or shared.area < 1e-3:
                    continue
                solid = Pos(0, 0, z0) * extrude(shared, amount=z1 - z0, dir=(0, 0, 1))
                found.append(Layer(under, over, z1 - z0, Part(solid.wrapped)))
        return found

    # --- Stack-up
    @cached_property
    def lowest(self) -> dict[str, float]:
        """How far down each thing needs the case's underside, along the desk's up (D's z): every room less
        the floor, a bay's pockets less the pocket floor ("control board: USB-C"), every screw's head less
        its sink. A bay whose way out is slides only: its keepout at each end of them (the lowest point of
        a straight sweep is at one of its ends), without its pockets, and each pocket on its own."""
        to_desk, floor, up = self.frames.kb_to_desk, self.walls.floor, self.up

        def low(shape: Shape) -> float:
            return (to_desk * shape).bounding_box().min.Z

        found = {"keyboard": low(self.rooms["keyboard"]) - floor}
        for bay in self.spec.bays:
            if not all(isinstance(m, Slide) for m in bay.removal[: bay.swept]):  # a turn: the room as a whole
                found[bay.name] = low(self.rooms[bay.name]) - floor
                continue
            ends = list(accumulate((Vector(*m.vector) for m in bay.removal[: bay.swept]), initial=Vector(0, 0, 0)))
            found[bay.name] = min([low(Pos(e) * bay.keepout(up, pockets=False)) for e in ends] + [low(_prism(p)) for p in (*((bay.hole,) if bay.hole else ()), *bay.rooms)]) - floor
            for name, block in bay.pockets(up).items():
                found[f"{bay.name}: {name}"] = min(low(Pos(e) * block) for e in ends) - self.walls.pocket_floor
        for bar in self.spec.bars:  # its pocket's floor
            if bar.floor:
                found[bar.key] = min(low(_prism(b)) for b in bar.blocks) - floor
        for k, hole in enumerate(self.keyboard.insert_negatives(), 1):
            found[f"insert {k}"] = low(hole) - floor
        screw = self.keyboard.spec.screw
        for k, place in enumerate(self.keyboard.screw_places(), 1):
            head = place * Pos(0, 0, -screw.sink) * screw.body()  # the head with the sink under it
            found[f"screw {k}"] = (to_desk * head).bounding_box().min.Z
        return found

    @cached_property
    def bottom(self) -> Plane:
        """The case's underside: parallel to the desk, as low as the lowest thing needs. Its z_dir is up."""
        u = self.frames.desk_up
        return self.frames.floor_plane(origin=u * min(self.lowest.values()))

    @property
    def set_by(self) -> str:
        """What sets the bottom."""
        return min(self.lowest, key=self.lowest.get)

    def bottom_z(self, x: float, y: float) -> float:
        """The underside's z (in K) at (x, y)."""
        n, o = self.bottom.z_dir, self.bottom.origin
        return o.Z - ((x - o.X) * n.X + (y - o.Y) * n.Y) / n.Z

    @property
    def top(self) -> float:
        return self.keyboard.spec.lip_top

    # --- Outline and body
    @cached_property
    def extent(self) -> tuple[float, float, float, float]:
        """x0, x1, y0, y1 of the outline: every room and the keyboard, the walls added."""
        w = self.walls
        boxes = [room.bounding_box() for room in self.rooms.values()] + [self.keyboard.body().bounding_box()]
        return (
            min(b.min.X for b in boxes) - w.side,
            max(b.max.X for b in boxes) + w.side,
            min(b.min.Y for b in boxes) - w.front,
            max(b.max.Y for b in boxes) + w.rear,
        )

    @cached_property
    def outline(self) -> Face:
        """The case seen from above, at z = 0."""
        x0, x1, y0, y1 = self.extent
        return Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, self.walls.corner).faces()[0]

    def heights(self) -> dict[str, float]:
        """The case's height (along the desk's up) at the middle of its front and of its rear edge."""
        x0, x1, y0, y1 = self.extent
        to_desk = self.frames.kb_to_desk
        found = {}
        for name, y in (("front", y0), ("rear", y1)):
            top, under = (to_desk * Pos(0, y, self.top)).position.Z, (to_desk * Pos(0, y, self.bottom_z(0, y))).position.Z
            found[name] = top - under
        return found

    @cached_property
    def screw_holes(self) -> list[Part]:
        """The screws' holes, their head pockets through the underside."""
        places = self.keyboard.screw_places()
        depth = max([p.position.Z - self.bottom_z(p.position.X, p.position.Y) for p in places], default=0) + 1.0
        return self.keyboard.screw_negatives(depth=depth)

    @cached_property
    def block(self) -> Part:
        """The outline from the underside up to the top: the case before anything is taken away."""
        x0, x1, y0, y1 = self.extent
        low = min(self.bottom_z(x, y) for x in (x0, x1) for y in (y0, y1)) - 1.0
        block = Pos(0, 0, low) * extrude(self.outline, amount=self.top - low, dir=(0, 0, 1))
        block = Part((block - self.bottom.location * Box(4000, 4000, 1000, align=BELOW)).wrapped)
        block = self._edged(block) if self.walls.edge else block
        return self._profiled(block) if self.spec.profile else block

    def _edged(self, block: Part) -> Part:
        """The block with the underside's outer edge chamfered by walls.edge (user, Dec 11: a chamfer prints
        better than a fillet there)."""
        n = self.bottom.z_dir
        solid = block.solids()[0]
        under = max((f for f in solid.faces() if f.geom_type.name == "PLANE" and f.normal_at(f.center()).dot(n) < -0.999), key=lambda f: f.area)
        try:
            chamfered = solid.chamfer(self.walls.edge, None, under.edges())
            if chamfered.is_valid:
                return Part(Compound([chamfered]).wrapped)  # Part(solid.wrapped) has no volume
        except ValueError:  # OCCT says no
            pass
        self.notes.append(f"the {self.walls.edge} chamfer round the underside failed, left out")
        return block

    def _profiled(self, block: Part) -> Part:
        """The block with the Profile's palm rest, sides and chamfers (Profile.negatives) taken away and its outer
        top edges filleted (OCCT carries a fillet on round a chain of tangent edges: the rear edge too, and the
        panels there with it; the front face's top edge too, which turns the slopes vertical there)."""
        p, (x0, x1, y0, y1) = self.spec.profile, self.extent
        bb = block.bounding_box()
        block = Part((block - p.negatives(self.top, y0, max(-x0, x1) + 3.0)).clean().wrapped)
        if not p.edge:
            return block
        wire, floor = self.outline.outer_wire(), bb.min.Z + 2.0
        outer = []
        for e in block.edges():
            at = e.position_at(0.5)
            if at.Z > floor and abs(e.tangent_at(0.5).Z) < 0.9 and wire.distance_to(Vector(at.X, at.Y, 0)) < 0.05:
                outer.append(e)
        try:
            filleted = block.fillet(p.edge, outer)
            if filleted.is_valid:
                return Part(Compound([filleted]).wrapped)  # Part(solid.wrapped) has no volume
        except ValueError:  # OCCT says no
            pass
        self.notes.append(f"profile: the {p.edge} fillet along the top edges failed, left out")
        return block

    @cached_property
    def cut(self) -> Part:
        """The case without the snap fits' pins: everything taken away at once."""
        cuts = [*self.rooms.values(), *(layer.solid for layer in self.layers), *self.screw_holes]
        cuts += [*self.bar_pockets.values(), *(_solid(p) for bar in self.spec.bars for p in (*bar.pry, *bar.room))]
        cuts += [_solid(c) for _, c in self.spec.cuts]
        cuts += self.spec.profile.opening(self.top) if self.spec.profile else []
        cuts += self.keyboard.insert_negatives(above=1.0)
        body = Part((self.block - cuts).clean().wrapped)
        biggest = max(self.rooms.values(), key=lambda r: r.volume)
        if (left := body & biggest) is not None and left.volume > 1.0:  # OCCT can give the block back uncut, "valid" (the E480, Dec 22)
            raise ValueError(f"{self.spec.name}: the cut failed: {left.volume:.0f} mm3 of case left in the biggest room")
        fills = [*self.keyboard.fills(), *(_prism(f) for f in self.spec.fills)]  # the case in the keyboard's notches, the boards' lips
        return Part((body + fills).clean().wrapped) if fills else body

    @cached_property
    def body(self) -> Part:
        """The case (see the module docstring), in K: with the snap fits' pins and sockets, the legs' slots and pockets, the logo."""
        specs = {bar.key: bar for bar in self.spec.bars}
        pins = [pin for k, pins in self.snap_pins.items() if specs[k].socket == "bar" for pin in pins]
        body = copy.deepcopy(self.plain) - self.logo_cut if self.logo_cut is not None else self.plain  # a copy: see rounded
        return Part((body + pins).clean().wrapped) if pins else Part(body.wrapped)

    @cached_property
    def rounded(self) -> Part:
        """`cut` with its convex edges inside rounded (user, Dec 13: no sharp edges round the bars and the FFC tunnel;
        a round takes case away, so nothing fits worse). First the corners (walls.round, _corner_rounds): each
        vertical convex edge between two walls, flat or round, inside the outline (not its outer faces), under the
        top, over the underside, away from the snap fits' sockets, loses what lies between its walls and a circle
        that touches both: r, r/2 or r/4, as its walls allow (else it stays sharp). Then the rims (walls.rim,
        _rim_rounds): each level convex edge where a floor drops down a wall, the same way, rim or rim/2 in chains of
        one radius (user, Dec 13: at least 0.5, 1 where it fits), fading out where a chain ends in sight (user, Dec
        13: no round's end to see): not a ceiling's (one level to bridge, user Dec 11), not where a bar sits (its
        fit). Where a corner's round rises from a rim's end (a window's corner over its sill: user, Dec 13, vertical
        meeting horizontal), the rim's round turns up into it: both the smaller radius (the corners once more, that
        one smaller, if the rim's is). Each kind cut at once (OCCT's fillet doesn't manage this many on one body);
        where OCCT's checks find a fault, the pieces there stay out (else noted, all left out)."""
        r, rim = self.walls.round, self.walls.rim
        if not r and not rim and not self.walls.corners:
            return self.cut
        from snapshroom import SnapSocket

        specs = {bar.key: bar for bar in self.spec.bars}
        blocks = [(place * SnapSocket(socket_params(size, beta), beta).block()).bounding_box() for k, snaps in self.snaps.items() if specs[k].socket == "case" for (place, beta), size in zip(snaps, self.snap_sizes[k])]
        bottom = self.cut.bounding_box().min.Z  # the bosses under the keyboard's posts: they sit on them (standoffs())
        blocks += [(Pos(p.x, p.y, (bottom + p.z0) / 2) * Box(7.0, 7.0, p.z0 - bottom)).bounding_box() for p in self.keyboard.posts]
        outline = self.outline.outer_wire()
        parts = [_solid(b).bounding_box() for bar in self.spec.bars for b in bar.blocks]  # where they fit
        sharp = [_solid(p).bounding_box() for p in self.spec.sharp]  # where the user wants none
        blocks, parts = blocks + sharp, parts + sharp

        def cut(shape: Part, tools: list, what: str, notes: list) -> Part:  # where OCCT finds a fault, those pieces stay out
            for _ in range(3):
                if not tools:
                    return shape
                # on a copy: OCCT's Boolean can change its argument (case.cut came out invalid, Dec 13)
                done = Part((copy.deepcopy(shape) - tools).clean().wrapped)
                bad = faults(done)
                if not bad:
                    return done
                kept = [t for t in tools if not any(t.bounding_box().intersects(b, tolerance=0.05) for b in bad)]
                if not kept or len(kept) == len(tools):
                    break
                tools = kept
            notes.append(f"the {what} inside failed, left out")
            return shape

        if self.walls.corners:  # only the clean ones (corners.py), none where something fits: sockets, panels, the switch's slider
            from rethink_case.corners import corner_rounds

            fits = blocks + [_solid(b).bounding_box() for bar in self.spec.bars if not bar.lifts and bar.name.split(": ")[-1] != "envelope" for b in bar.blocks]
            fits += [f.bounding_box() for f in self.keyboard.fills()]

            def skip(p: Vector, z0: float, z1: float) -> bool:
                if z1 > self.top - 0.01 or z0 < self.bottom_z(p.X, p.Y) + 0.05 or outline.distance_to(p) < 0.6:
                    return True
                return any(k.min.X - 0.5 < p.X < k.max.X + 0.5 and k.min.Y - 0.5 < p.Y < k.max.Y + 0.5 and k.min.Z - 0.5 < z1 and z0 < k.max.Z + 0.5 for k in fits)

            return cut(self.cut, [piece for *_, piece in corner_rounds(self.cut, self.walls.corners, skip)], "rounds of the corners", self.notes)

        caps = {}  # a corner (_corner_rounds' made) -> its round no bigger: the rim's that turns up into it
        for _ in range(3):
            notes, made, seen = [], {}, {}
            shape = self.cut
            if r:
                shape = cut(shape, _corner_rounds(shape, (r, r / 2, r / 4), outline, self.top, self.bottom_z, blocks, caps, made), f"{r} round of the corners", notes)
            if rim:
                shape = cut(shape, _rim_rounds(shape, (rim, rim / 2), outline, self.top, self.bottom_z, blocks, parts, seen), f"{rim} round of the rims", notes)
            refit = {}
            for (x, y, z), smaller in seen.get("refit", []):  # a rim's round turns up a corner's: its radius, smaller
                for key, radius in made.items():
                    if abs(key[0] - x) < 1e-3 and abs(key[1] - y) < 1e-3 and abs(key[2] - z) < 1e-3 and radius > smaller + 1e-9:
                        refit[key] = min(smaller, refit.get(key, smaller))
            if not refit:
                break
            caps.update(refit)
        self.notes.extend(notes)
        return shape

    @cached_property
    def plain(self) -> Part:
        """The case without its logo and the pins on it: the snap fits' sockets and the legs' negatives cut."""
        specs = {bar.key: bar for bar in self.spec.bars}
        sockets = [s for k in self.snaps if specs[k].socket == "case" for s in self._sockets(k)]
        body = copy.deepcopy(self.rounded) - sockets if sockets else self.rounded  # a copy: see rounded
        return Part((body - list(self.legs_negatives.values())).wrapped) if self.spec.legs else Part(body.wrapped)

    @cached_property
    def logo_cut(self) -> Part | None:
        """The logo's groove in the underside (spec.logo: its `up` as you look at the underside), or None. Noted if
        there is less than LOGO_COVER of case over it (a room or a socket comes too close)."""
        logo = self.spec.logo
        if logo is None:
            return None
        n = -self.bottom.z_dir  # out of the underside
        cut = logo.cut(self.bottom_z(logo.x, logo.y), outward=tuple(n))
        over = Pos(*(n * -LOGO_COVER)) * cut - cut  # from the groove's floor LOGO_COVER further in: case all through
        missing = over - self.plain
        if missing is not None and missing.volume > 1e-3:
            self.notes.append(f"the logo at ({logo.x:g}, {logo.y:g}) has less than {LOGO_COVER:g} of case over it ({missing.volume:.1f} mm3 missing): move it")
        return cut

    # --- Features (M5)
    @cached_property
    def snaps(self) -> dict[str, list[tuple[Location, float]]]:
        """Bar -> where each snap fit goes (the joint's frame, snapshroom.mate_location) and the socket's beta. The
        socket in the bar (socket "bar"): the pin goes up into it, beta from the bar's print_up; the snap's (x,
        y) is the middle of the socket's block, which must be inside the bar. The socket in the case: the pin
        goes down into it, beta from the case's print; its block must be inside the case. The arms bend along
        whichever of X, Y, Z across the pin fits (the bar's `arms` tried first), each block clear of the bar's
        others and, in the case, of other bars' sockets. A socket that fits no way is left out, with its pin, and
        noted (`notes`).

        The pins on the bars are placed for spec.pin_up (the flat case's print): the block's middle at (x, y) there,
        its arms chosen there. Printed another way the socket turns round its pin (snapshroom: below beta 90 the
        print's up sets the arms) and the pin stays (user, Dec 13: the pins don't depend on the angle); a socket
        that doesn't fit then is left out and noted."""
        from snapshroom import SnapSocket, mate_location

        found, taken = {}, []  # taken: the sockets' blocks in the case so far
        for bar in self.spec.bars:
            if bar.socket == "bar":
                inside = _union([_prism(b) for b in bar.blocks])
                inside = inside - [_solid(c) for c in bar.cuts] if bar.cuts else inside
                up = pin_up = bar.print_up
            else:
                inside, up = self.cut, self.up
                pin_up = self.spec.pin_up or up
            insert, n = bar.way_in, Vector(*bar.way_in).normalized()
            found[bar.key], ways = [], ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
            sizes = self.snap_sizes[bar.key] = []
            fit = socket_params if bar.socket == "case" else (lambda size, beta: size)

            def fits(block) -> bool:
                outside = block - inside
                others = bar.socket == "case" and any((common := block & t) is not None and common.volume > 1e-3 for t in taken)
                return (outside is None or outside.volume < 1e-3) and not others

            for x, y, *rest in bar.snaps:
                point, size = Vector(x, y, rest[0] if rest else bar.underside), rest[1] if len(rest) > 1 else bar.snap
                for arms in ((bar.arms,) if bar.arms else ()) + ways:
                    if abs(Vector(*arms).normalized().dot(n)) > 0.99:
                        continue  # the arms bend across the pin
                    place, beta = mate_location(point, insert=insert, print_up=pin_up, arm_dir=arms)
                    off = (place * SnapSocket(fit(size, beta), beta).block()).bounding_box().center() - point
                    off = off - n * off.dot(n)  # the block's middle off the point, across the way in
                    pin = point - off  # the pin's axis
                    place, beta = mate_location(pin, insert=insert, print_up=pin_up, arm_dir=arms)
                    if fits(place * SnapSocket(fit(size, beta), beta).block()):
                        break
                else:
                    self.notes.append(f"{bar.key}: the {size} socket at ({x:.1f}, {y:.1f}) doesn't fit in the {bar.socket} (beta {beta:g}): left out")
                    continue
                if (Vector(*pin_up) - Vector(*up)).length > 1e-9:  # printed another way: the socket turns round the pin
                    place, beta = mate_location(pin, insert=insert, print_up=up, arm_dir=arms)
                    if not fits(place * SnapSocket(fit(size, beta), beta).block()):
                        self.notes.append(f"{bar.key}: the {size} socket at ({x:.1f}, {y:.1f}) doesn't fit in the {bar.socket} at beta {beta:g} (its pin stays where the flat case has it): left out")
                        continue
                found[bar.key].append((place, beta))
                sizes.append(size)
                inside = inside - (place * SnapSocket(fit(size, beta), beta).block())  # the next one keeps clear of it
            blocks = [place * SnapSocket(fit(size, beta), beta).block() for (place, beta), size in zip(found[bar.key], sizes)]
            for a, b in combinations(blocks, 2):
                if (common := a & b) is not None and common.volume > 1e-3:
                    raise ValueError(f"{bar.key}: two of its sockets overlap")
            if bar.socket == "case":
                taken += blocks
        return found

    def _sockets(self, key: str) -> list[Part]:
        """The bar's snap fits' socket negatives, where they go."""
        from snapshroom import SnapSocketNegative

        in_case = next(b for b in self.spec.bars if b.key == key).socket == "case"
        return [Part((place * SnapSocketNegative(socket_params(size, beta) if in_case else size, beta)).wrapped) for (place, beta), size in zip(self.snaps[key], self.snap_sizes[key])]

    @cached_property
    def snap_pins(self) -> dict[str, list[Part]]:
        """Bar -> its snap fits' pins: on the case's floor in its pocket (socket "bar"), or on the bar."""
        from snapshroom import SnapPin

        return {k: [Part((place * SnapPin(size)).wrapped) for (place, _), size in zip(snaps, self.snap_sizes[k])] for k, snaps in self.snaps.items()}

    @cached_property
    def bars(self) -> dict[str, Part]:
        """Bar -> the part, in K: its blocks joined, less its cuts and its sockets (or with its pins), inside the
        case's outline and above its underside."""
        return {bar.key: self._bar(bar) for bar in self.spec.bars}

    def _bar(self, bar: BarSpec, pins: bool = True) -> Part:
        solid = _union([_prism(b) for b in bar.blocks])
        cuts = [_solid(c) for c in bar.cuts]
        if bar.socket == "bar":
            cuts += self._sockets(bar.key)
        elif pins and self.snap_pins[bar.key]:
            solid = solid + self.snap_pins[bar.key]
        solid = (solid - cuts if cuts else solid) & self.block
        if bar.outside:
            solid = solid + [_solid(o) for o in bar.outside]
        return Part(solid.clean().wrapped)

    def bars_touching(self) -> dict[tuple[str, str], float]:
        """(bar, the case or a part at rest) -> the volume they share (mm³): the bars without their pins against
        the case without its pins and sockets. Empty: nothing touches. Bars against each other too."""
        from rethink_case.checks import overlaps

        bars = {bar.key: self._bar(bar, pins=False) for bar in self.spec.bars}
        return overlaps(bars, {"case": self.cut, **self.parts()}) | overlaps(self.bars)

    @cached_property
    def windows(self) -> dict[str, Part]:
        """Bar -> its second material's solids (translucent caps), in K."""
        return {bar.key: Part(_union([_solid(w) for w in bar.windows]).wrapped) for bar in self.spec.bars if bar.windows}

    @cached_property
    def bar_pockets(self) -> dict[str, Part]:
        """Bar -> its pocket in the case: every block BAR_GAP bigger round about and over it, not under it, with
        the rooms over it (BarSpec.over)."""
        found = {}
        for bar in self.spec.bars:
            grown = [_lifted(b, BAR_GAP) for b in bar.blocks]
            pocket = [_solid(p) for p in bar.pocket] if bar.pocket else [_prism(b, BAR_GAP) for b in grown]
            found[bar.key] = _union(pocket + [_solid(o) for o in bar.over])
        return found

    # --- Legs (legs.py)
    def _under(self, x: float, y: float, turn: float = 0.0) -> Plane:
        """The underside's frame at (x, y) in K: z up from the desk, x along K's X (or turned `turn` degrees from it)."""
        flat = Plane((x, y, self.bottom_z(x, y)), x_dir=(1, 0, 0), z_dir=self.frames.desk_up)
        return flat.rotated((0, 0, turn)) if turn else flat

    @cached_property
    def leg_frames(self) -> dict[str, Plane]:
        """Each strip's and folding leg's frame U on the underside (legs.py), by name ("strip, front 1", ...,
        "strip, rear 1", ..., "leg 1", ...): the front strips `inset` behind the front face."""
        legs, y0 = self.spec.legs, self.extent[2]
        found = {f"strip, front {k}": self._under(x, y0 + legs.inset) for k, x in enumerate(legs.front, 1)}
        found |= {f"strip, rear {k}": self._under(*at) for k, at in enumerate(legs.rear, 1)}
        return found | {f"leg {k}": self._under(x, y) for k, (x, y) in enumerate(legs.folding, 1)}

    @cached_property
    def legs_negatives(self) -> dict[str, Part]:
        """What the case loses for each strip (its slot: the mouth less the hooks, the tabs' room) and folding leg
        (its pocket, the click's track and notches, the holes, the finger's scoop), in K, by name."""
        legs = self.spec.legs
        strip = legs.strip.negative()
        # a leg left of the middle: its holes' roofs mirrored (FoldingLeg.hole_top: the inner hole's, the outer one's)
        leg = {side: legs.leg.negative(left=side) for side in {u.origin.X < 0 for name, u in self.leg_frames.items() if name.startswith("leg")}}
        return {name: Part((u.location * (leg[u.origin.X < 0] if name.startswith("leg") else strip)).wrapped) for name, u in self.leg_frames.items()}

    def strips(self) -> dict[str, Part]:
        """The strips in their slots, in K, by name."""
        part = self.spec.legs.strip.part()
        return {name: Part((u.location * part).wrapped) for name, u in self.leg_frames.items() if name.startswith("strip")}

    def folding_legs(self, open: bool = False, plain: bool = False) -> dict[str, tuple[Part, Part]]:
        """Each folding leg in K, folded or open: (its PETG, its cap). `plain`: the PETG without its pegs and ridge
        (what must never meet the case)."""
        leg = self.spec.legs.leg
        pose = leg.pose(leg.open_angle if open else 0.0)
        body, cap = leg.plain() if plain else leg.body(), leg.cap_part()
        return {name: (Part((u.location * pose * body).wrapped), Part((u.location * pose * cap).wrapped)) for name, u in self.leg_frames.items() if name.startswith("leg")}

    def legs_in_the_way(self) -> dict[tuple[str, str], float]:
        """(a strip's or a leg's negative, a room, a bar's pocket or a snap fit's socket) -> the volume they share (mm³):
        the slot opens into it, a hole through the floor (the E480's USB-C, Dec 22). Empty: none does."""
        others = {**{f"room: {k}": r for k, r in self.rooms.items()}, **{f"pocket: {k}": p for k, p in self.bar_pockets.items()}}
        others |= {f"socket: {k} {i}": s for k in self.snaps for i, s in enumerate(self._sockets(k), 1)}
        found = {}
        for (name, leg), (other, shape) in product(self.legs_negatives.items(), others.items()):
            if _boxes_meet(leg.bounding_box(), shape.bounding_box(), 0.0) and (common := leg & shape) is not None and common.volume > 1e-3:
                found[(name, other)] = common.volume
        return found

    def leg_tilt(self) -> float:
        """Degrees the case leans back on the desk with its legs open: on the front strips' and the caps' lowest
        points (seen along X: the front strips' line to the caps')."""
        strip = min(p.bounding_box().min.Z for name, p in self.strips().items() if "front" in name)
        front_y = self.extent[2] + self.spec.legs.inset
        points = [v for _, cap in self.folding_legs(open=True).values() for v in cap.vertices()]
        return max(math.degrees(math.atan2(strip - v.Z, v.Y - front_y)) for v in points)

    def bars_stuck(self) -> dict[str, float]:
        """Bar -> how much case its way out takes (mm³): lifted straight up past the case's top (the keyboard
        off, the snaps let go: the case without its pins). Empty: every bar comes out. A bar is upright prisms,
        so its way up is each block reaching up past the top (the sockets and cuts inside change nothing, but for a cut
        open all the way down: what stands in it, the rest under a hook, stays under the bar)."""
        found = {}
        for bar in self.spec.bars:
            if not bar.lifts:
                continue
            way = _union([_prism(_lifted(b, self.top + 1.0 - b.z1)) for b in bar.blocks])
            open_below = [_prism(c) for c in bar.cuts if isinstance(c, Prism) and c.z0 < bar.underside]
            hit = (way - open_below if open_below else way) & self.cut
            if hit is not None and hit.volume > 1e-3:
                found[bar.key] = hit.volume
        return found

    def bar_place(self, key: str) -> Location:
        """Where a bar (and its windows, its supports) goes to print, from K: turned so its print_up is up, in the
        middle of the bed, on it."""
        bar = next(b for b in self.spec.bars if b.key == key)
        turn = Plane((0, 0, 0), x_dir=(1, 0, 0) if abs(bar.print_up[0]) < 0.5 else (0, 1, 0), z_dir=bar.print_up).location.inverse()
        shapes = [turn * self.bars[key]] + ([turn * self.windows[key]] if key in self.windows else [])
        bb = Compound(shapes).bounding_box()
        return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * turn

    def bars_printed(self, spacing: float = 5.0) -> dict[str, tuple[Part, Part | None]]:
        """Bar -> (the part, its windows or None) as it prints: turned so its print_up is up, on the bed."""
        found = {}
        for bar in self.spec.bars:
            place, windows = self.bar_place(bar.key), self.windows.get(bar.key)
            found[bar.key] = (place * self.bars[bar.key], place * windows if windows is not None else None)
        return found

    def bars_plate(self, spacing: float = 5.0) -> Part:
        """Every bar as it prints, side by side along Y (one plate; windows left out)."""
        placed, y = [], 0.0
        for part, _ in self.bars_printed().values():
            bb = part.bounding_box()
            placed.append(Pos(0, y - bb.min.Y, 0) * part)
            y += bb.size.Y + spacing
        return Part(Part(placed).wrapped) if placed else Part()

    # --- Checks
    def parts(self) -> dict[str, Shape]:
        """The parts at rest, in K: the keyboard, its screws, every bay's part."""
        found = {"keyboard": self.keyboard.body()}
        found |= {f"screw {k}": s for k, s in enumerate(self.keyboard.screws(), 1)}
        return found | {b.name: b.shape() for b in self.spec.bays}

    def standoffs(self, d: float = 7.0) -> dict[str, list[str]]:
        """Each screwed post -> the rooms that take case away under it (empty: the case is solid there). Under
        it: a column `d` wide from the screw head's bearing face up to the gap under the post, less the hole."""
        under = KEYBOARD.gaps(self.up).z0  # the gap under the keyboard (its pocket's default clearance)
        found = {}
        for post, place, hole in zip(self.keyboard.posts, self.keyboard.screw_places(), self.screw_holes):
            z0 = place.position.Z
            z1 = post.z0 - under - 1e-3
            column = Pos(post.x, post.y, z0) * Cylinder(d / 2, z1 - z0, align=UP_FROM_BASE) - hole
            missing = column - self.body
            if missing is None or missing.volume < 1e-3:
                found[post.name] = []
                continue
            found[post.name] = [name for name, room in self.rooms.items() if (column & room).volume > 1e-3] or ["?"]
        return found

    def cuts_top(self, skin: float = 0.05) -> dict[str, float]:
        """Bay -> how much of the case's top skin its room takes outside the keyboard's opening (mm³): a way out
        that comes up through the top where it shows. Empty: none does."""
        slab = Pos(0, 0, self.top - skin) * extrude(self.outline, amount=skin, dir=(0, 0, 1))
        skin_left = slab - self.rooms["keyboard"]
        found = {}
        for bay in self.spec.bays:
            cut = skin_left & self.rooms[bay.name]
            if cut is not None and cut.volume > 1e-4:
                found[bay.name] = cut.volume
        return found

    def thin_walls(self, limit: float = 1.0) -> list[tuple[str, str, float]]:
        """Pairs of rooms closer than `limit` that don't touch (counting the layers that join them):
        (one, other, distance)."""
        joined = {frozenset((layer.under, layer.over)) for layer in self.layers}
        found = []
        for (a, ra), (b, rb) in combinations(self.rooms.items(), 2):
            if frozenset((a, b)) in joined:
                continue
            if not _near_xy(ra.bounding_box(), rb.bounding_box(), limit):
                continue
            d = ra.distance_to(rb)
            if EPS < d < limit:
                found.append((a, b, d))
        return found

    def cutters(self) -> dict[str, Shape]:
        """Everything the body is cut by, by name: the rooms, the layers, the screw holes, the bars' pockets, pry
        notches and rooms, the cuts, the profile, the sockets, the legs' negatives (what small_features() names)."""
        found = {f"room: {k}": v for k, v in self.rooms.items()}
        found |= {f"layer: {layer.under} / {layer.over}": layer.solid for layer in self.layers}
        found |= {f"screw hole {k}": h for k, h in enumerate(self.screw_holes, 1)}
        found |= {f"insert hole {k}": h for k, h in enumerate(self.keyboard.insert_negatives(above=1.0), 1)}
        found |= {f"pocket: {k}": v for k, v in self.bar_pockets.items()}
        found |= {f"{bar.key}: {getattr(p, 'name', None) or f'room {k}'}": _solid(p) for bar in self.spec.bars for k, p in enumerate((*bar.pry, *bar.room), 1)}
        found |= {f"cut: {name}": _solid(c) for name, c in self.spec.cuts}
        if self.spec.profile:
            p, (x0, x1, y0, _) = self.spec.profile, self.extent
            found |= {f"profile {k}": n for k, n in enumerate(p.negatives(self.top, y0, max(-x0, x1) + 3.0), 1)}
            found |= {f"opening {k}": n for k, n in enumerate(p.opening(self.top), 1)}
        found |= {f"socket: {k} {i}": sk for k in self.snaps for i, sk in enumerate(self._sockets(k), 1)}
        return found | ({f"legs: {k}": v for k, v in self.legs_negatives.items()} if self.spec.legs else {})

    def small_features(self, area: float = 1.0, width: float = 0.3, shape: Shape | None = None, own: bool = False) -> list[dict]:
        """The body's small faces (checks.small_faces; user, Dec 18: slivers, jogs and blocks where two features
        nearly meet, on every keyboard): for each its place (a point on the face, in K), area, width, the cutters
        whose surface it lies on or touches (`by`; empty: the block's own outside) and whether it is a cutter's
        own small face (`own`: a socket's chamfer, a hook's end, the same face in the cutter alone). Those are left
        out unless `own`; so are the logo's grooves. `shape`: another shape than the body (a crop)."""
        from rethink_case.checks import small_faces

        cutters = self.cutters()
        boxes = {name: c.bounding_box() for name, c in cutters.items()}
        logo = self.logo_cut.bounding_box() if self.logo_cut is not None else None
        theirs: dict[str, list[tuple[Face, float]]] = {}

        def of(name: str) -> list[tuple[Face, float]]:  # a cutter's own small faces, their areas
            if name not in theirs:
                theirs[name] = [(f, a) for f, a, _ in small_faces(cutters[name], area, width)]
            return theirs[name]

        found = []
        for face, a, w in small_faces(shape if shape is not None else self.body, area, width):
            bb = face.bounding_box()
            at = bb.center()
            if logo is not None and _near_point(logo, at, 0.01):
                continue
            near = [name for name in cutters if _boxes_meet(boxes[name], bb, 0.01)]
            by = [name for name in near if cutters[name].distance_to(face) < 1e-3]  # it lies on them, or touches them
            mine = any(abs(a - qa) <= 0.05 * qa + 1e-4 and face.distance_to(q) < 1e-3 for name in by for q, qa in of(name))
            if own or not mine:
                found.append({"at": (round(at.X, 2), round(at.Y, 2), round(at.Z, 2)), "area": round(a, 4), "width": round(w, 3), "by": by, "own": mine, "face": face})
        return found

    def summary(self, limit: float = 45.0, printer: Printer = H2D) -> dict:
        """Numbers to compare cases: heights on the desk, what sets the bottom (the room or screw head
        that needs it lowest), volume, filament (an estimate: SHELL all round and INFILL inside), its size
        turned for printing, and what prints steeper than `limit` from vertical: ceilings (level: bridges
        between walls, else supports) and slopes."""
        body = self.body
        ok, size = fits(body, self.frames.kb_to_print, printer)
        steep = overhangs(body, self.up, limit)
        shell = body.area * SHELL
        return {
            "valid": not problems(body),
            "front": self.heights()["front"],
            "rear": self.heights()["rear"],
            "set_by": self.set_by,
            "volume": body.volume / 1000,  # cm³
            "filament": (shell + INFILL * max(body.volume - shell, 0.0)) / 1000 * PETG,  # g
            "size": (size.X, size.Y, size.Z),
            "fits": ok,
            "ceilings": sum(o.area for o in steep if o.worst > 89.0),  # mm²
            "slopes": sum(o.area for o in steep if o.worst <= 89.0),  # mm²
            "faces": len(body.faces()),
        }

    def crop(self, x0: float, x1: float, y0: float, y1: float, z0: float | None = None, printed: bool = True) -> Part:
        """The body within x0..x1, y0..y1 (in K, its whole height; from z0 up if given: a slice of the top, the
        walls' start and the ceilings over them, user Dec 15): a test print of one place. printed: turned for
        printing and on the bed, as the case prints (its slicer's helpers: printing.py, crop=)."""
        piece = Part((self.body & self.crop_box(x0, x1, y0, y1, z0)).clean().wrapped)
        return Part(on_bed(piece, self.frames.kb_to_print).wrapped) if printed else piece

    def crop_box(self, x0: float, x1: float, y0: float, y1: float, z0: float | None = None) -> Part:
        """What crop() keeps (in K): x0..x1, y0..y1, from 1 under the underside there (or from z0) to 1 over the
        top."""
        low = min(self.bottom_z(x, y) for x in (x0, x1) for y in (y0, y1)) - 1.0 if z0 is None else z0
        return Pos((x0 + x1) / 2, (y0 + y1) / 2, low) * Box(x1 - x0, y1 - y0, self.top + 1.0 - low, align=UP_FROM_BASE)

    def stackup(self) -> list[tuple[str, float, float]]:
        """What's where in z (K): the keyboard and every part (the highest first), every room (up to the case's
        top: above it they're open), the case at its front and rear. Rows of (what, lowest, highest)."""
        x0, x1, y0, y1 = self.extent
        rows = [("keyboard", *_z(self.keyboard.body()))]
        rows += [(f"screw {k}", *_z(s)) for k, s in enumerate(self.keyboard.screws(), 1)]
        rows += [(bay.name, *_z(bay.shape())) for bay in self.spec.bays]
        rows.sort(key=lambda r: -r[2])
        for name, room in self.rooms.items():
            z0, z1 = _z(room)
            rows.append((f"room: {name}", z0, min(z1, self.top)))
        rows.append((f"case at its front (the underside set by {self.set_by})", self.bottom_z(0, y0), self.top))
        rows.append(("case at its rear", self.bottom_z(0, y1), self.top))
        return rows


# --- helpers
def socket_params(size: str, beta: float):
    """The case's sockets that open up (beta from 80), as SnapShroom's `size` but SOCKET_UP; the others as in its table.
    Only the sockets: the pins stay the released ones."""
    from snapshroom import SIZES

    return replace(SIZES[size], **SOCKET_UP) if beta >= 80.0 and size in SIZES else size


def _flat(v: Vector) -> Vector | None:
    """v seen from above, unit (None: straight up or down)."""
    v = Vector(v.X, v.Y, 0)
    return v.normalized() if v.length > 1e-9 else None


def _turn(v: Vector, angle: float) -> Vector:
    """v turned counterclockwise (seen from above) by `angle` radians."""
    c, s = math.cos(angle), math.sin(angle)
    return Vector(c * v.X - s * v.Y, s * v.X + c * v.Y, v.Z)


@dataclass
class _Wall:
    """A wall at a vertical corner, seen from above at the corner p: flat ("line", at `level`: out . x for its points
    x) or round about a vertical axis ("arc": middle c, radius R, case on side s, 1 inside the circle, -1 outside;
    way 1 counterclockwise, -1 not)."""

    face: Face
    kind: str
    out: Vector  # out of the case at p
    along: Vector  # away from p along the wall
    c: Vector | None = None
    R: float = 0.0
    s: int = 1
    way: int = 1
    level: float = 0.0

    def at(self, p: Vector, dist: float) -> Vector:
        """The point `dist` along the wall from p (at p's height)."""
        if self.kind == "line":
            return p + self.along * dist
        return self.c + _turn(p - self.c, self.way * dist / self.R)

    def out_at(self, q: Vector) -> Vector:
        return self.out if self.kind == "line" else _flat(q - self.c) * self.s

    def key(self) -> tuple:
        k = (self.kind, round(self.along.X, 4), round(self.along.Y, 4))
        return k + ((round(self.c.X, 4), round(self.c.Y, 4), round(self.R, 4)) if self.kind == "arc" else ())


def _wall_at(w: Face, p: Vector) -> _Wall | None:
    """Wall `w` at its vertical corner p (p at a height on the corner's edge), or None (another kind of face)."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface

    from build123d import GeomType

    if w.geom_type == GeomType.PLANE:
        n = w.normal_at()
        if abs(n.Z) > 1e-6:
            return None
        out = _flat(n)
        d = Vector(-out.Y, out.X, 0)
        o = BRepAdaptor_Surface(w.wrapped).Plane().Location()
        return _Wall(w, "line", out, d if w.distance_to(p + d * 0.02) < 1e-4 else -d, level=out.X * o.X() + out.Y * o.Y())
    if w.geom_type != GeomType.CYLINDER:
        return None
    cyl = BRepAdaptor_Surface(w.wrapped).Cylinder()
    if abs(cyl.Axis().Direction().Z()) < 0.999:
        return None
    c, R = Vector(cyl.Location().X(), cyl.Location().Y(), 0), cyl.Radius()  # c at z 0: at() keeps p's height
    radial = _flat(p - c)
    out = _flat(w.normal_at(p))
    s = 1 if out.dot(radial) > 0 else -1
    wall = _Wall(w, "arc", out, Vector(-radial.Y, radial.X, 0), c, R, s, 1)
    if w.distance_to(wall.at(p, 0.02)) > 1e-4:
        wall = _Wall(w, "arc", out, Vector(radial.Y, -radial.X, 0), c, R, s, -1)
    return wall


def _meet(p: Vector, w1: _Wall, w2: _Wall) -> Vector:
    """Where walls w1 and w2 meet, seen from above (at z 0), nearest p: the corner from the walls themselves, not from
    its edge's ends (they may lie a few micrometres off: a round would then touch beside the wall, a sliver face)."""
    if w1.kind == "line" and w2.kind == "line":
        a, b = w1.out, w2.out
        det = a.X * b.Y - a.Y * b.X
        return Vector((w1.level * b.Y - a.Y * w2.level) / det, (a.X * w2.level - w1.level * b.X) / det, 0) if abs(det) > 1e-9 else p
    if w1.kind == "arc" and w2.kind == "arc":
        span = w2.c - w1.c
        dist = span.length
        if dist < 1e-9:
            return p
        u = span / dist
        a = (w1.R**2 - w2.R**2 + dist**2) / (2.0 * dist)
        h = w1.R**2 - a**2
        found = [w1.c + u * a + Vector(-u.Y, u.X, 0) * k * math.sqrt(h) for k in (1, -1)] if h >= 0 else []
    else:
        line, arc = (w1, w2) if w1.kind == "line" else (w2, w1)
        foot = arc.c + line.out * (line.level - line.out.dot(arc.c))  # the arc's middle on the line
        h = arc.R**2 - (foot - arc.c).length ** 2
        found = [foot + line.along * k * math.sqrt(h) for k in (1, -1)] if h >= 0 else []
    return min(found, key=lambda q: (q - _flat0(p)).length) if found else p


def _corner_circle(p: Vector, w1: _Wall, w2: _Wall, r: float):
    """The circle of radius r in the convex corner at p that touches both walls: (its middle, where it touches each
    wall, how far along each wall that is), or None (no such circle)."""
    if w1.kind == "line" and w2.kind == "line":
        half = math.radians(w1.along.get_angle(w2.along) / 2)
        reach = r / math.tan(half)
        return p + (w1.along + w2.along).normalized() * (r / math.sin(half)), (p + w1.along * reach, p + w2.along * reach), (reach, reach)
    if w1.kind == "arc" and w2.kind == "arc":  # its middle as far from each arc's middle as from the arc, less r
        rho, c = (w1.R - w1.s * r, w2.R - w2.s * r), (_flat0(w1.c), _flat0(w2.c))
        span = c[1] - c[0]
        dist = span.length
        if min(rho) <= 1e-9 or dist < 1e-9 or dist > rho[0] + rho[1] or dist < abs(rho[0] - rho[1]):
            return None
        u = span / dist
        a = (rho[0] ** 2 - rho[1] ** 2 + dist**2) / (2.0 * dist)
        h = math.sqrt(max(0.0, rho[0] ** 2 - a**2))
        best = None
        for q in (c[0] + u * a + Vector(-u.Y, u.X, 0) * h, c[0] + u * a - Vector(-u.Y, u.X, 0) * h):
            touches, reach = [], []
            for w, cw in zip((w1, w2), c):
                touch = cw + _flat(q - cw) * w.R
                s, t = _flat(p - cw), _flat(touch - cw)
                turn = math.atan2(s.X * t.Y - s.Y * t.X, s.dot(t)) * w.way  # along the wall, away from p
                if turn <= 1e-9:
                    break
                touches.append(touch)
                reach.append(turn * w.R)
            else:
                if best is None or sum(reach) < sum(best[2]):
                    best = (q, tuple(touches), tuple(reach))
        return best
    line, arc = (w2, w1) if w1.kind == "arc" else (w1, w2)
    rho = arc.R - arc.s * r  # the middle's distance from the arc's middle
    if rho <= 1e-9:
        return None
    w0 = p - line.out * r - arc.c
    b = w0.dot(line.along)
    disc = b * b - (w0.dot(w0) - rho * rho)
    if disc < 0:
        return None
    for t in sorted((-b - math.sqrt(disc), -b + math.sqrt(disc))):
        if t <= 1e-6:
            continue
        q = p - line.out * r + line.along * t
        touch = arc.c + (q - arc.c).normalized() * arc.R
        u, v = _flat(p - arc.c), _flat(touch - arc.c)
        turn = math.atan2(u.X * v.Y - u.Y * v.X, u.dot(v))  # counterclockwise from p to where it touches
        if turn * arc.way <= 1e-9:
            continue
        on_line, on_arc = p + line.along * t, abs(turn) * arc.R
        if w1.kind == "arc":
            return q, (touch, on_line), (on_arc, t)
        return q, (on_line, touch), (t, on_arc)
    return None


def _corner_piece(p: Vector, walls: list, q: Vector, touches, r: float, m: float = 0.05):
    """What a corner's round takes away, seen from above (at z 0): between the walls (m out of them) and the circle
    (middle q, radius r) that touches them at `touches`."""
    from build123d import Circle, Edge, Wire

    def flat0(v: Vector) -> Vector:
        return Vector(v.X, v.Y, 0)

    corner = flat0(p + (walls[0].out + walls[1].out) * m)

    def path(w: _Wall, touch: Vector, back: bool) -> list:  # the corner to m out of where the circle touches w
        end = flat0(touch + w.out_at(touch) * m)
        if w.kind == "line":
            return [Edge.make_line(end, corner) if back else Edge.make_line(corner, end)]
        u, v = _flat(p - w.c), _flat(touch - w.c)
        start = flat0(w.c + u * (w.R + w.s * m))
        mid = flat0(w.c + _turn(u, math.atan2(u.X * v.Y - u.Y * v.X, u.dot(v)) / 2) * (w.R + w.s * m))
        if back:
            return [Edge.make_three_point_arc(end, mid, start), Edge.make_line(start, corner)]
        return [Edge.make_line(corner, start), Edge.make_three_point_arc(start, mid, end)]

    t0, t1 = flat0(touches[0] + walls[0].out_at(touches[0]) * m), flat0(touches[1] + walls[1].out_at(touches[1]) * m)
    edges = path(walls[0], touches[0], False) + [Edge.make_line(t0, flat0(q)), Edge.make_line(flat0(q), t1)] + path(walls[1], touches[1], True)
    outline = Face(Wire(edges))
    return outline - Pos(q.X, q.Y) * Circle(r)


def _past_round(p: Vector, walls: list, faces_of) -> tuple[Vector, list]:
    """A corner at p (seen from above) where a flat wall meets a small round about a boss (the case inside it) that
    runs on into another flat wall (user, Dec 13: a pocket's round corner cut short by a room's wall stayed sharp):
    the corner where the flat walls would meet instead, so its round takes the small one's place. Else as it is."""
    from OCP.TopoDS import TopoDS

    from build123d import GeomType

    if sorted(w.kind for w in walls) != ["arc", "line"]:
        return p, walls
    arc, line = (walls[0], walls[1]) if walls[0].kind == "arc" else (walls[1], walls[0])
    far = [e for e in arc.face.edges() if e.geom_type == GeomType.LINE and abs(e.tangent_at(0.5).Z) > 0.999 and (_flat0(e.position_at(0)) - p).length > 1e-4]
    if len(far) != 1:
        return p, walls
    q = far[0].position_at(0.5)
    u, v = _flat(p - arc.c), _flat(q - arc.c)
    if arc.s != 1 and arc.R * (1.0 - math.cos(math.atan2(u.X * v.Y - u.Y * v.X, u.dot(v)))) > 0.02:
        return p, walls  # a round of the room's (the case outside it) more than a sliver off its tangent: as it is
    after = [Face(TopoDS.Face(f)) for f in faces_of.FindFromKey(far[0].wrapped) if not f.IsSame(arc.face.wrapped)]
    flat = _wall_at(after[0], q) if len(after) == 1 else None
    if flat is None or flat.kind != "line" or flat.out.dot(arc.out_at(q)) < 1.0 - 1e-6:  # on into it, smoothly
        return p, walls
    if abs(line.out.dot(flat.along)) < 1e-6:  # parallel
        return p, walls
    corner = _meet(p, line, flat)  # where they'd meet: p + along t1, q + along t2
    t1, t2 = (corner - p).dot(line.along), (corner - _flat0(q)).dot(flat.along)
    # behind both ends (round a boss: in the room); a room's round: behind its end, by the flat wall's (the sliver
    # between the round and the flat wall's line inside what the corner's piece takes, 0.05 out of its walls)
    if t2 > -1e-6 or (t1 > -1e-6 if arc.s == 1 else abs(t1) > 0.03):
        return p, walls
    return corner, [line, flat]


def _flat0(v: Vector) -> Vector:
    """v at z 0."""
    return Vector(v.X, v.Y, 0)


def _corner_rounds(shape: Part, radii: tuple[float, ...], outline, top: float, bottom_z, keep_out, caps: dict | None = None, made: dict | None = None) -> list[Part]:
    """What rounds `shape`'s convex vertical corners (Case.rounded): a prism per corner, its whole height (edges above
    each other on the same walls: one corner), what lies between its walls and a circle that touches both: the first
    of `radii` its walls are long enough for, each its reach and 0.05, the next corner along a wall twice its reach
    away (user, Dec 13: two overlapping rounds made a cusp). Walls flat or round about a vertical axis, in any pair
    (user, Dec 13: a flat one meeting a round one stayed sharp); a small round that runs on into a flat wall rounded
    as the corner the flat walls would make (_past_round). The corner where the walls meet (_meet), not at its edge's
    ends. Not on `outline` (the outer wire, seen from above), at the top, the underside (bottom_z(x, y)) or in a box
    of `keep_out`; not where it would leave less than 0.3 of case over or under it (a flake). caps: a corner (x, y
    where its walls meet, its lowest z; to 4 places) -> its round no bigger. made: filled with each corner rounded
    (the same keys) -> its radius, if given."""
    from OCP.BRepOffset import BRepOffset_Analyse
    from OCP.ChFiDS import ChFiDS_TypeOfConcavity
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as EdgeFaces

    from build123d import GeomType

    faces_of = EdgeFaces()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, faces_of)
    convexity = BRepOffset_Analyse(shape.wrapped, 0.01)
    pieces, exact = {}, {}  # (x, y, the walls' keys) -> [(z0, z1, walls)], the corner (where the walls meet)
    for e in shape.edges():
        if e.geom_type != GeomType.LINE or abs(e.tangent_at(0.5).Z) < 0.999:
            continue
        kinds = convexity.Type(e.wrapped)
        if kinds.Size() == 0 or kinds.First().Type() != ChFiDS_TypeOfConcavity.ChFiDS_Convex:
            continue
        a, b = e.position_at(0), e.position_at(1)
        z0, z1 = min(a.Z, b.Z), max(a.Z, b.Z)
        if z1 > top - 0.01 or z0 < bottom_z(a.X, a.Y) + 0.05 or outline.distance_to(Vector(a.X, a.Y, 0)) < 0.6:
            continue
        if any(k.min.X - 0.5 < a.X < k.max.X + 0.5 and k.min.Y - 0.5 < a.Y < k.max.Y + 0.5 and k.min.Z - 0.5 < z1 and z0 < k.max.Z + 0.5 for k in keep_out):
            continue
        faces = [Face(TopoDS.Face(f)) for f in faces_of.FindFromKey(e.wrapped)]
        mid = Vector(a.X, a.Y, (z0 + z1) / 2)
        walls = [_wall_at(f, mid) for f in faces] if len(faces) == 2 else [None]
        if any(w is None for w in walls):
            continue
        p, walls = _past_round(Vector(a.X, a.Y, 0), walls, faces_of)
        p = _meet(p, *walls)
        walls.sort(key=_Wall.key)
        key = (round(p.X, 4), round(p.Y, 4), walls[0].key(), walls[1].key())
        pieces.setdefault(key, []).append((z0, z1, walls))
        exact.setdefault(key, p)
    stacks = []  # (p, z0, z1, [(z0, z1, walls)]): pieces right above each other, one corner
    for key, found in pieces.items():
        found.sort(key=lambda piece: piece[0])
        run = [found[0]]
        for piece in found[1:]:
            if abs(piece[0] - run[-1][1]) < 1e-6:
                run.append(piece)
            else:
                stacks.append((exact[key], run))
                run = [piece]
        stacks.append((exact[key], run))
    def ahead(w: _Wall, p: Vector, z0: float, z1: float) -> float:  # along w from p to the next corner on it, its
        gap = math.inf  # heights overlapping: both rounded, each takes as much (user, Dec 13: two overlapping made a cusp)
        for c, run in stacks:
            if (c - p).length < 1e-6 or run[-1][1] < z0 + 1e-6 or run[0][0] > z1 - 1e-6:
                continue
            if w.kind == "line":
                on, t = abs((c - p).dot(w.out)) < 1e-3, (c - p).dot(w.along)
            else:
                u, v = _flat(p - w.c), _flat(c - w.c)
                on, t = abs((c - w.c).length - w.R) < 1e-3, (math.atan2(u.X * v.Y - u.Y * v.X, u.dot(v)) * w.way) % (2 * math.pi) * w.R
            if on and t > 1e-6:
                gap = min(gap, t)
        return gap

    found = []
    for p, run in stacks:
        z0, z1 = run[0][0], run[-1][1]
        walls = run[0][2]
        angle = walls[0].along.get_angle(walls[1].along)  # degrees: the case's corner
        if not 10.0 < angle < 170.0:
            continue
        gaps = [ahead(walls[k], p, z0, z1) for k in (0, 1)]
        key = (round(p.X, 4), round(p.Y, 4), round(z0, 4))
        for r in radii:
            if caps and r > caps.get(key, math.inf) + 1e-9:
                continue
            circle = _corner_circle(Vector(p.X, p.Y, 0), walls[0], walls[1], r)
            if circle is None:
                continue
            q, touches, reach = circle
            need = [reach[k] + 0.05 for k in (0, 1)]
            if any(2.0 * reach[k] + 0.05 > gaps[k] for k in (0, 1)) or not all(piece[2][k].face.distance_to(piece[2][k].at(Vector(p.X, p.Y, z), need[k])) < 1e-4 for piece in run for k in (0, 1) for z in (piece[0] + 0.02, (piece[0] + piece[1]) / 2, piece[1] - 0.02)):
                continue
            inward = p + (walls[0].along + walls[1].along).normalized() * (0.2 * r)  # in what it takes away
            if any(shape.is_inside(Vector(inward.X, inward.Y, z + s * 0.02)) and not shape.is_inside(Vector(inward.X, inward.Y, z + s * 0.3)) for z, s in ((z1, 1.0), (z0, -1.0))):
                break  # case over it (or under it) thinner than 0.3: a flake would be left there, it stays sharp
            try:
                piece = _corner_piece(p, walls, q, touches, r)
            except Exception:  # OCCT can't make it: the next radius
                continue
            # up: a face drawn clockwise faces down, and extrude follows the face (user, Dec 13: rounds under corners)
            found.append(Part((Pos(0, 0, z0) * extrude(piece, amount=z1 - z0, dir=(0, 0, 1))).wrapped))
            if made is not None:
                made[key] = r
            break
    return found


@dataclass
class _Rim:
    """A level convex edge where a floor drops down a wall (_rim_rounds), and the radii it takes."""

    edge: Edge
    floor: Face
    wall: Face
    radii: list
    ends: list  # at its start and its end: ("smooth" | "mitre", the other rim) or ("end", how it ends)


def _rim_rounds(shape: Part, radii: tuple[float, ...], outline, top: float, bottom_z, keep_out, parts, stats: dict | None = None) -> list[Part]:
    """What rounds `shape`'s convex level edges where a floor (a flat face looking up) drops down a wall (flat, or
    round about a vertical axis): Case.rounded. Each loses what lies between the floor, the wall and a circle that
    touches both, along the edge. Rims that run into each other make a chain, one radius all along: the first of
    `radii` every one of them takes (the floor r + 0.05 wide, no drop 2r + 0.1 in: a round from its other side too,
    a knife edge; the wall r tall: a round may take a whole step; round a boss (the case inside the arc) no more
    than its radius). Where two meet at a floor's corner pointing in, the round turns about the corner (_rim_turn);
    at one pointing out (its vertical edge sharp) both end on the plane halfway between their walls (a mitre: a
    ridge). Where a vertical round rises from a rim's end on its wall, square to it (a window's corner over its sill:
    user, Dec 13, vertical meeting horizontal), the round turns up into it about the corner's line (_rim_turn) when
    their radii match (the rim no bigger than the vertical round). Where a chain would end showing (the floor going
    on past its end, or a lip there: user, Dec 13, a round's end showing, a step where the radius changes), where
    case stands over the floor in the round's way near an end (a raised corner on its wall, a vertical round of
    another radius), where an arc would need a mitre or three rims meet: the round fades out on a line
    (_rim_piece), set back from what's in its way. A rim that can't (an arc, a line shorter than 2r and its set back
    for each end) stays sharp, its neighbours fade out there. Not on `outline` (seen from above), at the top, near
    the underside (bottom_z(x, y)), near a box of `keep_out` (the sockets), in a box of `parts` (the bars: where they
    sit, they fit). A ceiling's edges stay sharp: a round there would change what bridges. stats: filled with the
    rims, the chains, the fades (how many set back), the turns up a vertical round (feet; feet_faded: of another
    radius; refit: those bigger than the rim's, their corner (x, y where its walls meet, its foot's z) and the rim's
    radius), the rims rounded per radius and what was dropped, if given."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.BRepOffset import BRepOffset_Analyse
    from OCP.ChFiDS import ChFiDS_TypeOfConcavity
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_VERTEX
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as Ancestors
    from OCP.gp import gp_Pnt

    from build123d import GeomType

    faces_of, edges_of = Ancestors(), Ancestors()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, faces_of)
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_VERTEX, TopAbs_EDGE, edges_of)
    convexity = BRepOffset_Analyse(shape.wrapped, 0.01)
    classifier = BRepClass3d_SolidClassifier(shape.wrapped)
    up = Vector(0, 0, 1)
    stats = stats if stats is not None else {}

    def inside(v: Vector) -> bool:
        classifier.Perform(gp_Pnt(v.X, v.Y, v.Z), 1e-7)
        return classifier.State() == TopAbs_IN

    def near(box, b, m: float) -> bool:
        return box.min.X - m < b.max.X and b.min.X < box.max.X + m and box.min.Y - m < b.max.Y and b.min.Y < box.max.Y + m and box.min.Z - m < b.max.Z and b.min.Z < box.max.Z + m

    def away(edge, u: float) -> Vector:  # along the edge, away from its end u, seen from above
        t = _flat(edge.tangent_at(u))
        return t if u == 0.0 else -t

    def foot(vertex, v: Vector, d: Vector, out: Vector, wall: Face) -> float | None:  # a vertical round (a corner's,
        for x in edges_of.FindFromKey(vertex.wrapped):  # case inside it) rising from a line's end v on its wall, its
            g = Edge(TopoDS.Edge(x))  # other wall square to it (a window's corner over its sill): the round's radius
            if g.geom_type != GeomType.LINE or abs(g.tangent_at(0.5).Z) < 0.999 or max(g.position_at(0).Z, g.position_at(1).Z) < v.Z + 0.01:
                continue
            gf = [Face(TopoDS.Face(f)) for f in faces_of.FindFromKey(g.wrapped)]
            cyl = [f for f in gf if f.geom_type == GeomType.CYLINDER]
            if len(gf) != 2 or len(cyl) != 1 or not any(f.is_same(wall) for f in gf):
                continue
            c = BRepAdaptor_Surface(cyl[0].wrapped).Cylinder()
            R, o = c.Radius(), c.Location()
            axis = Vector(o.X(), o.Y(), v.Z)
            if abs(c.Axis().Direction().Z()) < 0.999 or (axis - (v - out * R)).length > 1e-3 or not inside(axis + up * 0.05):
                continue  # not tangent to the wall at v, or not round the case
            mid = _flat(cyl[0].position_at(0.5, 0.5) - axis)
            if mid is not None and mid.dot((out + d).normalized()) > math.cos(math.radians(1.0)):  # from the wall to
                return R  # one square to it over the line: its corner R along the line from v
        return None

    rims = []
    for e in shape.edges():
        line = e.geom_type == GeomType.LINE
        b = e.bounding_box()
        if not (line or e.geom_type == GeomType.CIRCLE) or b.size.Z > 1e-6 or b.min.Z > top - 0.01:
            continue
        kinds = convexity.Type(e.wrapped)
        if kinds.Size() == 0 or kinds.First().Type() != ChFiDS_TypeOfConcavity.ChFiDS_Convex:
            continue
        faces = [Face(TopoDS.Face(f)) for f in faces_of.FindFromKey(e.wrapped)]
        if len(faces) != 2:
            continue
        ups = [f.geom_type == GeomType.PLANE and f.normal_at().Z > 0.999 for f in faces]
        if sum(ups) != 1:
            continue
        floor, wall = (faces[0], faces[1]) if ups[0] else (faces[1], faces[0])
        if wall.geom_type == GeomType.PLANE:
            if abs(wall.normal_at().Z) > 1e-6:
                continue
        elif wall.geom_type != GeomType.CYLINDER or line or abs(BRepAdaptor_Surface(wall.wrapped).Cylinder().Axis().Direction().Z()) < 0.999:
            continue
        if (not line and e.radius < 0.1) or (line and e.length < 0.05):
            continue
        us = (0.0, 0.25, 0.5, 0.75) if e.is_closed else (0.1, 0.5, 0.9)  # not its ends
        if line:  # nor under a vertical round rising from an end (its foot: the floor goes on under it)
            ends = [(u, e.position_at(u)) for u in (0.0, 1.0)]
            rise = [foot(min(e.vertices(), key=lambda x: (Vector(x) - v).length), v, away(e, u), _flat(wall.normal_at(v)), wall) or 0.0 for u, v in ends]
            us = (min(max(0.1, (rise[0] + 0.1) / e.length), 0.5), 0.5, 1.0 - min(max(0.1, (rise[1] + 0.1) / e.length), 0.5))
        ps = [e.position_at(u) for u in us]
        if any(b.min.Z < bottom_z(p.X, p.Y) + 0.3 or outline.distance_to(Vector(p.X, p.Y, 0)) < 0.6 for p in ps):
            continue
        if any(near(k, b, max(radii) + 0.3) for k in keep_out) or any(near(k, b, 0.05) for k in parts):
            continue
        outs = [_flat(wall.normal_at(p)) for p in ps]  # out of the wall, into the room
        if any(o is None for o in outs):
            continue
        boss = not line and outs[1].dot(_flat(ps[1] - e.arc_center)) > 0  # an arc round case inside it
        takes = []
        for r in radii:
            if boss and e.radius < r - 1e-9:
                continue
            # the floor r + 0.05 wide (a wall may rise behind it), the case under it 2r + 0.1 wide (no drop there: a
            # round from its other side too, a knife edge), the wall r tall (the case's own faces, whichever; a step
            # of r: the round takes it all, down to the floor under it)
            if all(inside(p - o * (r + 0.05) - up * 0.01) and not inside(p - o * (r + 0.05) + up * 0.01) and inside(p - o * (2 * r + 0.1) - up * 0.01) and inside(p - o * 0.01 - up * r) and not inside(p + o * 0.01 - up * r) for p, o in zip(ps, outs)):
                takes.append(r)
        if takes:
            rims.append(_Rim(e, floor, wall, takes, [None, None]))

    def rim_of(edge) -> int | None:
        return next((k for k, rim in enumerate(rims) if rim.edge.wrapped.IsSame(edge.wrapped)), None)

    fades = set()  # (rim, end): its round fades out there (its end would show, or the rims there can't meet)
    turns = {}  # {k, j}: where their round turns about a corner pointing in (the corner, into the case from each wall)
    at = {}  # (rim, end): its end, away from it along the rim, out of the wall there (seen from above)
    for k, rim in enumerate(rims):
        e = rim.edge
        if e.is_closed:
            continue
        for end, u in enumerate((0.0, 1.0)):
            v = e.position_at(u)
            vertex = min(e.vertices(), key=lambda x: (Vector(x) - v).length)  # its end (a vertex's tolerance may be wide)
            others = [rim_of(Edge(TopoDS.Edge(x))) for x in edges_of.FindFromKey(vertex.wrapped) if not x.IsSame(e.wrapped)]
            others = sorted({j for j in others if j is not None})  # the map lists an edge once per face it's on
            d = away(e, u)
            out = _flat(rim.wall.normal_at(v))
            at[(k, end)] = (v, d, out)
            if not others:  # its chain ends here
                if e.geom_type == GeomType.LINE and (R := foot(vertex, v, d, out, rim.wall)) is not None:
                    rim.ends[end] = ("end", "foot", R)  # a vertical round rises from it: the round turns up it (_rim_turn)
                    continue  # where their radii match, else it fades out before it
                past = v - d * 0.03  # what's past the end, in the round's profile and over it (a wall, no lip)
                lo = min(radii)
                under = any(inside(past - out * (i * lo) - up * (h * lo)) for i, h in ((0.2, 0.2), (0.1, 0.4), (0.4, 0.1)))
                over = all(inside(past - out * (f * lo) + up * h) for f in (0.2, 0.8) for h in (0.1 * lo, max(radii) + 0.1))
                rim.ends[end] = ("end", "wall" if under and over else "shows" if under else "clear")
                if under and not over:
                    fades.add((k, end))
                continue
            if len(others) > 1:
                rim.ends[end] = ("end", "three rims")
                fades.add((k, end))
                continue
            j = others[0]
            other = rims[j].edge
            dj = away(other, 0.0 if (other.position_at(0.0) - v).length < (other.position_at(1.0) - v).length else 1.0)
            if d.dot(dj) < -1 + 1e-6:
                kind = "smooth"  # on along the same round
            elif inside(v + (d + dj).normalized() * 0.05 - up * 0.01):
                kind = "mitre"  # the floor's corner points out: a ridge, halfway between the walls
                if e.geom_type != GeomType.LINE or other.geom_type != GeomType.LINE or d.get_angle(dj) < 20.0:
                    rim.ends[end] = ("end", "a corner")  # an arc there, or too sharp: both fade out
                    fades.add((k, end))
                    continue
            else:
                kind = "turn"  # the floor's corner points in: the round turns about the corner (a rolling ball's)
                turns[frozenset((k, j))] = (v, -out, -_flat(rims[j].wall.normal_at(v)))
            rim.ends[end] = (kind, j)

    for rim in rims:  # a vertical round rising from an end: the round turns up into it, so no bigger (else it fades out)
        for end in rim.ends:
            if end is not None and end[:2] == ("end", "foot") and end[2] >= min(radii) - 1e-9:
                rim.radii = [r for r in rim.radii if r <= end[2] + 1e-9]
    alive, dropped, setbacks = set(range(len(rims))), {}, {}
    big = max(radii)
    probes = ((0.5 * big, 0.03), (big + 0.02, 0.03), (0.5 * big, 0.05 + 0.3 * big))  # in, up: where a piece reaches

    def setback(k: int, end: int) -> float:  # how far before its end the round must be gone: case over the floor in its way
        if (k, end) not in setbacks:
            v, d, out = at[(k, end)]
            steps = [0.02] + [0.25 * i for i in range(1, int(min(3.0 * big, rims[k].edge.length) / 0.25) + 1)]
            hits = [x for x in steps if any(inside(v + d * x - out * w + up * h) for w, h in probes)]
            setbacks[(k, end)] = hits[-1] + 0.25 if hits else 0.0
        return setbacks[(k, end)]

    def fading(k: int, r: float) -> list:  # at each end: None, or how far before it the round of r has faded out (user,
        out = []  # Dec 13: no end to see): where its end would show, case stands in its way, it runs into a rim left
        for end, kind in enumerate(rims[k].ends):  # sharp, or up a vertical round of another radius
            if kind is None:
                out.append(None)
            elif kind[:2] == ("end", "foot"):
                out.append(None if abs(kind[2] - r) < 1e-6 else setback(k, end))
            elif (k, end) in fades or (kind[0] != "end" and kind[1] not in alive) or (kind[0] == "end" and setback(k, end) > 0):
                out.append(setback(k, end))
            else:
                out.append(None)
        return out

    while True:  # rims that can't fade out where they must stay sharp; then their neighbours fade there: again
        chain = {k: k for k in alive}

        def root(k: int) -> int:
            while chain[k] != k:
                chain[k] = chain[chain[k]]
                k = chain[k]
            return k

        for k in alive:
            for end in rims[k].ends:
                if end is not None and end[0] != "end" and end[1] in alive:
                    chain[root(k)] = root(end[1])
        groups = {}
        for k in sorted(alive):
            groups.setdefault(root(k), []).append(k)
        sizes, out = {}, {}
        for g, members in groups.items():
            common = [r for r in radii if all(r in rims[k].radii for k in members)]
            if not common:
                out.update((k, "no radius for all") for k in members)
                continue
            for r in common:  # the biggest radius every member can fade out with where it must (a short line: a smaller one)
                bad = {}
                for k in members:
                    ends = fading(k, r)
                    fade = [f for f in ends if f is not None]
                    feet = sum(end[2] for end, f in zip(rims[k].ends, ends) if f is None and end is not None and end[:2] == ("end", "foot"))
                    if fade and rims[k].edge.geom_type != GeomType.LINE:
                        bad[k] = "an arc would fade out"
                    elif fade and rims[k].edge.length < sum(2.0 * r + f for f in fade) + feet:
                        bad[k] = "too short to fade out"
                if not any(why == "too short to fade out" for why in bad.values()):
                    break
            sizes[g] = r
            out.update(bad)
        if not out:
            break
        alive -= set(out)
        for why in out.values():
            dropped[why] = dropped.get(why, 0) + 1
    tools, fade, feet, radii_of, refit = [], [], [0, 0], {}, []
    for g, members in groups.items():
        r = sizes[g]
        ends = {k: [end if f is None else ("fade", f) for f, end in zip(fading(k, r), rims[k].ends)] for k in members}
        up_rounds = [(k, n) for k in members for n, end in enumerate(ends[k]) if end is not None and end[:2] == ("end", "foot")]
        try:
            made = [t for k in members for t in _rim_piece(rims[k], r, ends[k], rims, up)]
            made += [_rim_turn(*turns[pair], r, up) for pair in turns if pair <= set(members)]
            for k, n in up_rounds:  # about the corner's line square to the wall, from the vertical round's side down
                v, d, out = at[(k, n)]
                made.append(_rim_turn(v + d * r, -d, -up, r, out))
        except Exception:  # OCCT can't make one: its chain stays sharp
            dropped["OCCT"] = dropped.get("OCCT", 0) + len(members)
            continue
        tools += made
        fade += [f for k in members for f in fading(k, r) if f is not None]
        feet[0] += len(up_rounds)
        feet[1] += sum(1 for k in members for end in rims[k].ends if end is not None and end[:2] == ("end", "foot")) - len(up_rounds)
        radii_of[r] = radii_of.get(r, 0) + len(members)
        for k in members:  # a vertical round bigger than the chain's: its corner (where its walls meet), its foot, r
            for n, end in enumerate(rims[k].ends):
                if end is not None and end[:2] == ("end", "foot") and end[2] > r + 1e-9:
                    v, d, _ = at[(k, n)]
                    corner = v + d * end[2]
                    refit.append(((corner.X, corner.Y, v.Z), r))
    stats.update(rims=len(rims), chains=len(groups), dropped=dropped, fades=len(fade), set_back=sum(f > 0 for f in fade), feet=feet[0], feet_faded=feet[1], radii=radii_of, refit=refit)
    return tools


def _rim_turn(v: Vector, a: Vector, b: Vector, r: float, up: Vector) -> Part:
    """Where two rims meet at a floor's corner pointing in (_rim_rounds): their round's profile turned about the
    corner's vertical line (`up`), from `a` to `b` (into the case from each wall, seen from above): what a ball rolling
    along both leaves (smooth, round a line or an arc alike). The rims' own pieces end at the corner. The same where a
    rim's round turns up a vertical round of its radius (the corner of a window over its sill): `up` out of the wall
    they're both on, about the corner's line square to it, `a` towards the vertical round, `b` down."""
    from build123d import Axis, Edge, Wire, revolve

    if a.cross(b).dot(up) < 0:
        a, b = b, a  # counterclockwise from a to b
    angle = a.get_angle(b)
    p = lambda rho, z: v + a * rho + up * z  # noqa: E731
    k = 1.0 - math.sqrt(0.5)
    profile = Face(Wire([Edge.make_line(p(0, -r), p(0, 0.05)), Edge.make_line(p(0, 0.05), p(r, 0.05)), Edge.make_line(p(r, 0.05), p(r, 0)),
                         Edge.make_three_point_arc(p(r, 0), p(k * r, -k * r), p(0, -r))]))
    return Part(revolve(profile, Axis(tuple(v), tuple(up)), angle).wrapped)


def _rim_piece(rim: _Rim, r: float, ends: list, rims: list, up: Vector) -> list[Part]:
    """_rim_rounds' pieces for one rim, its `ends` as rim.ends or ("fade", None): along a line (a box less a cylinder,
    on past a mitre's end and cut there; where it fades out, the last 4r (less on a short line) its profile moving out
    of the corner, up and out of the wall, till the circle takes nothing: no end to see), or round an arc (both turned
    about its axis, counterclockwise from its start; the circle cut at the axis: a ball's part round a boss no bigger
    than r)."""
    from build123d import Align, Axis, Box, Edge, GeomType, Solid, Wire, revolve

    e, wall = rim.edge, rim.wall

    def piece(p: Vector, out: Vector) -> Face:  # the profile's box at p, 0.05 out of the floor and the wall
        d = -out
        pts = [p + (out + up) * 0.05, p + d * r + up * 0.05, p + d * r - up * r, p - up * r + out * 0.05]
        return Face(Wire.make_polygon([tuple(q) for q in pts], close=True))

    if e.geom_type == GeomType.LINE:
        a, b = e.position_at(0), e.position_at(1)
        t = (b - a).normalized()
        out = _flat(wall.normal_at(e.position_at(0.5)))
        fade = [end[0] == "fade" for end in ends]
        back = [end[1] if f else 0.0 for end, f in zip(ends, fade)]  # where it has faded out: this far before the end
        foot = [end[2] if end[:2] == ("end", "foot") else 0.0 for end in ends]  # a vertical round's foot: from its corner
        run = min(4.0 * r, ((b - a).length - sum(back) - sum(foot)) / max(1, sum(fade)))  # how long a fade out is
        on = [4.0 * r + 0.2 if end[0] == "mitre" else -run - x if f else -h for end, f, x, h in zip(ends, fade, back, foot)]  # on past a mitre
        start, length = a - t * on[0], (b - a).length + on[0] + on[1]
        tools = []
        if length > 1e-6:
            tool = extrude(piece(start, out), amount=length, dir=tuple(t))
            c = start - out * r - up * r - t * 1.0
            tool = tool - Solid.make_cylinder(r, length + 2.0, Plane(origin=tuple(c), z_dir=tuple(t)))
            for end, v, d in ((ends[0], a, t), (ends[1], b, -t)):
                if end[0] != "mitre":
                    continue
                other = rims[end[1]]
                n_this, n_other = -out, -_flat(other.wall.normal_at(v))  # into the case from each wall
                k = n_this - n_other  # the plane halfway between the walls: as far from one as from the other
                k = k.normalized() * (1.0 if k.dot(d) > 0 else -1.0)  # towards this rim's side
                tool = tool & (Plane(origin=tuple(v), z_dir=tuple(k)) * Box(50.0, 50.0, 50.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
            tools.append(tool)
        shift = 1.15 * r * (1.0 - math.sqrt(0.5))  # out of the wall and up: the circle clear of the corner (past r(1 - 1/√2))
        for f, full, d in ((fade[0], a + t * (run + back[0]), -t), (fade[1], b - t * (run + back[1]), t)):
            if not f:
                continue
            disk = Face(Wire([Edge.make_circle(r, Plane(origin=tuple(full - out * r - up * r), z_dir=tuple(d)))]))
            way = d * run + (out + up) * shift  # the profile from its full round to the end, moving out of the corner
            tools.append(extrude(piece(full, out) - disk, amount=way.length, dir=tuple(way.normalized())))
        return [Part(tool.wrapped) for tool in tools]
    c = e.arc_center
    if e.is_closed:
        p, span = e.position_at(0), 360.0
    else:
        pts = [e.position_at(u) for u in (0.0, 0.5, 1.0)]
        a0, am, a1 = (math.degrees(math.atan2(q.Y - c.Y, q.X - c.X)) for q in pts)
        span = (a1 - a0) % 360.0
        p = pts[0] if (am - a0) % 360.0 < span else pts[2]
        span = span if p is pts[0] else 360.0 - span
    if span < 0.5:
        raise ValueError("a sliver of an arc")
    out, radial = _flat(wall.normal_at(p)), _flat(p - c)
    middle = p - out * r - up * r  # the circle's
    normal = radial.cross(up)
    disk = Face(Wire([Edge.make_circle(r, Plane(origin=tuple(middle), z_dir=tuple(normal)))]))
    gap = (Vector(middle.X, middle.Y, 0) - Vector(c.X, c.Y, 0)).length  # the circle's middle from the axis
    if gap < r - 1e-6:  # the circle crosses the axis: only its part on this side (round a small boss: a ball's part)
        axis_low, axis_high = Vector(c.X, c.Y, middle.Z - r - 1.0), Vector(c.X, c.Y, middle.Z + r + 1.0)
        side = Face(Wire.make_polygon([tuple(q) for q in (axis_low, axis_high, axis_high + radial * (2 * r + 1.0), axis_low + radial * (2 * r + 1.0))], close=True))
        disk = disk & side
    axis = Axis((c.X, c.Y, 0.0), (0, 0, 1))
    return [Part((revolve(piece(p, out), axis, span) - revolve(disk, axis, span)).wrapped)]


def _prism(prism, grow: float = 0.0) -> Part:
    """A Prism or Post (in K) as a solid, its outline `grow` bigger (square corners). A solid as it is, or
    `grow` bigger all round."""
    if not isinstance(prism, (Prism, Post)):
        return Part(offset(prism, grow, kind=Kind.INTERSECTION).wrapped) if grow else Part(prism.wrapped)
    face = prism.face()
    if grow:
        face = offset(face, grow, kind=Kind.INTERSECTION).faces()[0]
    return Part((Pos(0, 0, prism.z0) * extrude(face, amount=prism.z1 - prism.z0, dir=(0, 0, 1))).wrapped)


def _boxes_meet(a, b, m: float) -> bool:
    return a.min.X - m <= b.max.X and b.min.X - m <= a.max.X and a.min.Y - m <= b.max.Y and b.min.Y - m <= a.max.Y and a.min.Z - m <= b.max.Z and b.min.Z - m <= a.max.Z


def _near_point(box, p: Vector, m: float) -> bool:
    return box.min.X - m <= p.X <= box.max.X + m and box.min.Y - m <= p.Y <= box.max.Y + m and box.min.Z - m <= p.Z <= box.max.Z + m


def _solid(item) -> Part:
    """A Prism or Post as a solid; a solid as it is."""
    return _prism(item) if isinstance(item, (Prism, Post)) else Part(item.wrapped)


def _smooth(t: float) -> float:
    """0 at 0, 1 at 1, level at both ends."""
    return t * t * (3.0 - 2.0 * t)


def _turned(v: Vector, degrees: float) -> Vector:
    """v turned about +Z (seen from above: counterclockwise)."""
    a = math.radians(degrees)
    return Vector(v.X * math.cos(a) - v.Y * math.sin(a), v.X * math.sin(a) + v.Y * math.cos(a), 0.0)


def _chain(points) -> list[tuple]:
    """A chain of corners (x, y, r, ...) seen from above, in order, each corner but the ends rounded by its r (0:
    sharp): its pieces in order, ("line", a, b, i) (i: the corner it starts from) and ("arc", centre, r, a, b,
    degrees (+: turning left), the way in, the way out, i)."""
    v = [Vector(p[0], p[1], 0.0) for p in points]
    found, at = [], v[0]
    for i in range(1, len(v) - 1):
        d1, d2 = (v[i] - v[i - 1]).normalized(), (v[i + 1] - v[i]).normalized()
        turn = d1.X * d2.Y - d1.Y * d2.X
        angle = math.atan2(abs(turn), d1.dot(d2))
        r = points[i][2]
        t = r * math.tan(angle / 2.0)
        a, b = v[i] - d1 * t, v[i] + d2 * t
        found.append(("line", at, a, i - 1))
        found.append(("arc", a + Vector(-d1.Y, d1.X, 0.0) * (r * math.copysign(1.0, turn)), r, a, b, math.degrees(math.copysign(angle, turn)), d1, d2, i))
        at = b
    found.append(("line", at, v[-1], len(v) - 2))
    return found


def _chain_face(points) -> Face:
    """The face inside a chain of corners (_chain), closed by a line from its last point to its first."""
    edges = []
    for piece in _chain(points):
        if piece[0] == "line" and (piece[2] - piece[1]).length > 1e-9:
            edges.append(Edge.make_line(piece[1], piece[2]))
        elif piece[0] == "arc" and piece[2] > 1e-9:
            c, _, a, b, degrees = piece[1:6]
            edges.append(Edge.make_three_point_arc(a, c + _turned(a - c, degrees / 2.0), b))
    edges.append(Edge.make_line(Vector(*points[-1][:2], 0.0), Vector(*points[0][:2], 0.0)))
    return Face(Wire(edges))


def _along(points, case_left: bool, section) -> list[Part]:
    """A section carried along a chain of corners (_chain): seen from above, the case on its left (case_left) or
    right. section(e, i) is its outline along the edge from corner i, (s, z, arc) each: s into the case from the
    wall (from -e), z up; arc None (a line to the next) or the (s, z) halfway along an arc to it. Along each line a
    prism; round each arc the section turned about its centre. At a sharp corner with the case outside the turn
    the two edges' prisms, carried on past it, meet in a mitre (their sections may differ); inside a sharp turn
    the two prisms already meet."""

    def face(origin: Vector, out: Vector, rho, outline) -> Face:
        at = [origin + out * rho(s) + Vector(0.0, 0.0, z) for s, z, _ in outline]
        edges = []
        for i, (_, _, arc) in enumerate(outline):
            p, q = at[i], at[(i + 1) % len(at)]
            mid = arc and origin + out * rho(arc[0]) + Vector(0.0, 0.0, arc[1])
            edges.append(Edge.make_three_point_arc(p, mid, q) if mid else Edge.make_line(p, q))
        return Face(Wire(edges))

    side = 1.0 if case_left else -1.0
    normal = lambda d: Vector(-d.Y, d.X, 0.0) * side  # noqa: E731  the case's way from an edge going d

    def prism(a: Vector, b: Vector, outline) -> Part:
        d = (b - a).normalized()
        return Part(extrude(face(a, normal(d), lambda s: s, outline), amount=(b - a).length, dir=d).wrapped)

    found = []
    for piece in _chain(points):
        if piece[0] == "line":
            a, b, i = piece[1:]
            if (b - a).length > 1e-9:
                found.append(prism(a, b, section(0.05, i)))
            continue
        c, r, a, _, degrees, d1, d2, i = piece[1:]
        case = normal(d1)  # the case's way at the arc's start
        outside = case.dot(Vector(-d1.Y, d1.X, 0.0) * math.copysign(1.0, degrees)) < 0.0  # the case outside the turn
        if r < 1e-9:
            if outside:  # a mitre: both prisms carried on past the corner, where they meet
                w = 1.0 + max(max(s for s, _, _ in section(0.05, k)) for k in (i - 1, i))
                found.append(Part((prism(c - d1 * w, c + d1 * w, section(0.05, i - 1)) & prism(c - d2 * w, c + d2 * w, section(0.05, i))).wrapped))
            continue
        rho = (lambda s: r + s) if outside else (lambda s: r - s)
        u = case if outside else case * -1.0  # from the centre to the arc's start
        if degrees < 0.0:  # turned from the arc's end the other way
            u, degrees = _turned(u, degrees), -degrees
        found.append(Part(revolve(face(c, u, rho, section(0.05, i)), Axis(c, (0.0, 0.0, 1.0)), degrees).wrapped))
    return found


def _lifted(block, dz: float):
    """The block with its top dz higher (a solid as it is)."""
    return replace(block, z1=block.z1 + dz) if isinstance(block, (Prism, Post)) else block


def _union(solids: list) -> Part:
    return Part((solids[0] + solids[1:]).clean().wrapped) if len(solids) > 1 else Part(solids[0].wrapped)


def _z(shape: Shape) -> tuple[float, float]:
    b = shape.bounding_box()
    return b.min.Z, b.max.Z


def _level(shape: Shape, sign: int) -> list[Face]:
    """The planar faces of `shape` whose outward normal is +Z (sign 1: its tops) or -Z (sign -1: its bottoms)."""
    found = []
    for face in shape.faces():
        if face.geom_type.name != "PLANE":
            continue
        n = face.normal_at(face.center())
        if abs(n.Z - sign) < 1e-6:
            found.append(face)
    return found


def _near_xy(a, b, by: float = 0.0) -> bool:
    """Do the two boxes overlap seen from above, or come closer than `by`? To rule pairs out fast."""
    return a.min.X - by < b.max.X and b.min.X - by < a.max.X and a.min.Y - by < b.max.Y and b.min.Y - by < a.max.Y
