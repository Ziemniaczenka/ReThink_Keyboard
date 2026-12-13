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
               all cut at once
    standoffs  under each screwed post the case stays solid, unless a bay's way passes there: standoffs() says
               which. That post's boss then goes onto the bar that fills the way (as in the prototype)

Features (M5):

    bars       (BarSpec) a separate print that holds a bay's part once it's in: a strap across its way out
               against its edge, lips over the edge, snap fits (snapfit.py: the socket in the bar, the pin
               standing on the case), a notch in the case to lift it by, room for cables. It goes in after the
               part, from above, and comes out upwards once the keyboard is off. A tray (the battery's) is a
               bar too: it fills a bay's bigger hole (Bay.hole) around the part. So are the panels (the CB's
               top and rear panels, printed on their outer faces, with windows in a second material: the pin
               on the panel, the socket in the case). The case gets a pocket for each (BAR_GAP all round but
               under it: it rests on the case), the pins or sockets, and the room that belongs to it
    cuts       (CaseSpec.cuts) other negatives by name: cable channels
    profile    (Profile, M7 first try) the top in front of the keyboard: a smooth surface z = f(x, y) cut into
               the block (dropping towards the front, dips), the case's convex corners round the keyboard's
               opening rounded, a fillet along the outer top edges
    feet       (Feet) what it stands on: rubber pressed into slots along the front, swappable legs at the rear
               (snap fits: the pin on the leg, the socket in the case), one set per angle: legs(angle)
    logo       (CaseSpec.logo, logo.py) grooved into the underside: a "stealth" logo (user, Dec 11)

Checks (checks.py and here): valid, the parts at rest don't touch it, no way out cuts the case's top outside
the keyboard's opening, rooms closer than a wall, standoffs, overhangs, the printer.

To compare cases (angles, print directions): summary(). A test print of one place: crop().
"""

import math
from dataclasses import dataclass, replace
from functools import cached_property
from itertools import accumulate, combinations, product

from build123d import Align, Box, Compound, Cylinder, Face, Kind, Location, Part, Plane, Pos, RectangleRounded, Shape, Vector, extrude, offset

from rethink_case import cache
from rethink_case.checks import H2D, Printer, fits, overhangs, problems
from rethink_case.clearance import KEYBOARD
from rethink_case.frames import Frames, on_bed
from rethink_case.keyboard import Keyboard, Post, Prism
from rethink_case.logo import Logo
from rethink_case.moves import Move, Slide

EPS = 1e-6
UP_FROM_BASE = (Align.CENTER, Align.CENTER, Align.MIN)
BELOW = (Align.CENTER, Align.CENTER, Align.MAX)
SHELL = 0.8  # mm of walls, top and bottom skins all round, for the filament estimate (2 perimeters of 0.4)
INFILL = 0.15  # inside the shell
BAR_GAP = 0.1  # mm: around a bar in its pocket, and over it (under it none: it rests on the case)
PETG = 1.27  # g/cm³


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


@dataclass(frozen=True, eq=False)
class Bay:
    """A part in the case. `at` puts the part's own frame into K, `removal` takes it out from there (moves in K,
    the first one first: the way in is the same backwards).

    part  a Board (parts/board.py) or a Battery (parts/battery.py): anything with keepout(up=...) and shape()
    hole  a bigger room than the part needs, in K (a Prism): it fits other parts of its kind (other batteries),
          and a tray (a BarSpec) fills what this part doesn't
    """

    name: str
    part: object
    at: Location
    removal: tuple[Move, ...] = ()
    hole: Prism | None = None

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

        room = swept(self.keepout(up), list(self.removal))
        return Part((room + _prism(self.hole)).clean().wrapped) if self.hole else room

    def placed(self, shape: Shape, moves: list[Move] | None = None) -> Shape:
        """`shape` (in K) where the moves take it (default: the whole way out)."""
        for move in self.removal if moves is None else moves:
            shape = Pos(*move.vector) * shape if isinstance(move, Slide) else shape.rotate(move.axis, move.angle)
        return shape


@dataclass(frozen=True)
class BarSpec:
    """A bar (or a tray) that holds a bay's part (see the module docstring). Everything in K.

    bay     the bay whose part it holds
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
    snap    the snap fit's size (snapfit's table: "S", "M", "L")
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
    outside: tuple = ()  # pieces of it outside the case's outline (a handle standing proud): kept, not cut to it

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
    """The case's top in front of the keyboard and its outer edges (M7, first try; user, Dec 10: lower near the
    arrows, no sharp corners round the space bar, a general fillet). A smooth surface z = f(x, y) is cut into
    the block: from `start` to the front face the top drops `drop`, faster towards the front (u²); each dip
    lowers it `depth` more between x0 and x1, eased in over `ease` beside them and behind them."""

    start: float  # y in K: the keyboard opening's front edge (the palm rest starts here)
    drop: float = 2.5  # how much lower the top is at the front face
    dips: tuple[tuple[float, float, float], ...] = ()  # (x0, x1, depth) each, in K
    ease: float = 12.0  # mm: a dip fades out over this, beside it and behind it
    corners: tuple[tuple[float, float, int, int], ...] = ()  # the case's convex corners at the opening: (x, y)
    # and which way the case lies from there (sx, sy: -1 or 1), in K
    corner: float = 2.0  # their radius, seen from above
    ledge: float = 2.3  # the corners are rounded from here up (the plate's top)
    edge: float = 1.0  # the fillet along the outer top edges, the rear one too (0: none). The top panel's
    # flange (1.6) keeps 0.6 at the rear edge

    def z(self, x: float, y: float, top: float, front: float) -> float:
        """The surface's z at (x, y): over `top` behind the start (nothing is cut there)."""
        u = min(max((self.start - y) / (self.start - front), 0.0), 1.0)
        z = top - self.drop * u * u  # level at the start: it meets the flat top there
        behind = _smooth(min(max((self.start - y) / self.ease, 0.0), 1.0))
        for x0, x1, depth in self.dips:
            beside = 1.0 - _smooth(min(max(x0 - x, x - x1, 0.0) / self.ease, 1.0))
            z -= depth * beside * behind
        return z


@dataclass(frozen=True)
class Feet:
    """What the case stands on (user, Dec 10: a thin case, its angle set by the rear legs). In front: rubber
    (a square cord or strip) pressed into slots in the underside, sticking out `out`. At the rear: legs, one set
    per angle (Case.legs(angle)), each with a snap fit's pin (the socket in the case), its top in a shallow
    recess (it can't turn), a pad under it (TPU: a second material, or a stick-on rubber foot)."""

    slots: tuple[tuple[float, float], ...]  # the front slots along X: (x0, x1) each, in K
    legs: tuple[tuple[float, float], ...]  # the rear legs: their pins' axes (x, y), in K
    inset: float = 4.0  # the slots' middle line behind the case's front face
    rubber: tuple[float, float] = (3.0, 3.0)  # the rubber's width and height
    out: float = 1.0  # how far it sticks out under the case
    grip: float = 0.15  # the slot's mouth narrower by this each side: it holds the rubber
    leg: tuple[float, float] = (12.0, 12.0)  # a leg's footprint, x by y
    recess: float = 0.6  # a leg's top sits this deep in the case's underside
    pad: float = 1.0  # the pad under a leg
    snap: str = "M"


@dataclass(frozen=True, eq=False)
class CaseSpec:
    name: str
    keyboard: Keyboard
    bays: tuple[Bay, ...]
    walls: Walls = Walls()
    frames: Frames = Frames()
    bars: tuple[BarSpec, ...] = ()
    cuts: tuple[tuple[str, Prism], ...] = ()  # other negatives by name (in K): cable channels
    feet: Feet | None = None
    profile: Profile | None = None
    logo: Logo | None = None  # grooved into the underside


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
        if unknown := [bar.bay for bar in spec.bars if bar.bay not in names]:
            raise ValueError(f"{spec.name}: bars for bays it doesn't have: {unknown}")
        if len({bar.key for bar in spec.bars}) != len(spec.bars):
            raise ValueError(f"{spec.name}: two bars with one name")
        self.spec = spec
        self.notes: list[str] = []  # what a feature had to leave out (a socket that doesn't fit, a fillet that failed)
        self.snap_sizes: dict[str, list[str]] = {}  # bar -> each of its snaps' size (snapfit's table), as `snaps`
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
            if not all(isinstance(m, Slide) for m in bay.removal):  # a turn: the room as a whole
                found[bay.name] = low(self.rooms[bay.name]) - floor
                continue
            ends = list(accumulate((Vector(*m.vector) for m in bay.removal), initial=Vector(0, 0, 0)))
            found[bay.name] = min([low(Pos(e) * bay.keepout(up, pockets=False)) for e in ends] + ([low(_prism(bay.hole))] if bay.hole else [])) - floor
            for name, block in bay.pockets(up).items():
                found[f"{bay.name}: {name}"] = min(low(Pos(e) * block) for e in ends) - self.walls.pocket_floor
        for bar in self.spec.bars:  # its pocket's floor
            if bar.floor:
                found[bar.key] = min(low(_prism(b)) for b in bar.blocks) - floor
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
        """The block with the Profile's surface as its top in front of `start` and its outer top edges filleted
        (OCCT carries a fillet on round a chain of tangent edges: the rear edge too, and the panels there with
        it). The surface meets the flat top at `start` level (zero slope): the front part is cut by it, the back
        part stays as it is, the two are joined there (a cut across the flat top at a small angle is what OCCT's
        booleans get wrong: nothing is cut, no error)."""
        p, (x0, x1, y0, y1) = self.spec.profile, self.extent
        xs = [x0 - 3.0 + (x1 - x0 + 6.0) * i / 60 for i in range(61)]
        ys = [y0 - 3.0 + (p.start + 1.0 - y0 + 3.0) * j / 24 for j in range(25)]
        surface = Face.make_surface_from_array_of_points([[(x, y, p.z(x, y, self.top, y0)) for y in ys] for x in xs])
        above = extrude(surface, amount=30.0, dir=(0, 0, 1))
        bb, big = block.bounding_box(), 1000.0
        front = block & Pos(0, p.start - big / 2, 0) * Box(big, big, big)
        back = block & Pos(0, p.start + big / 2, 0) * Box(big, big, big)
        block = Part((back + (front - above)).clean().wrapped)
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

    def _corners(self) -> list[Part]:
        """The Profile's rounded corners at the keyboard's opening: what goes from the case at each."""
        from build123d import Circle, Rectangle

        p, found = self.spec.profile, []
        for x, y, sx, sy in p.corners:
            r = p.corner
            square = Pos(x + sx * r / 2, y + sy * r / 2) * Rectangle(r, r)
            disc = Pos(x + sx * r, y + sy * r) * Circle(r)
            found.append(Part((Pos(0, 0, p.ledge) * extrude((square - disc).faces()[0], amount=self.top + 10.0 - p.ledge, dir=(0, 0, 1))).wrapped))
        return found

    @cached_property
    def cut(self) -> Part:
        """The case without the snap fits' pins: everything taken away at once."""
        cuts = [*self.rooms.values(), *(layer.solid for layer in self.layers), *self.screw_holes]
        cuts += [*self.bar_pockets.values(), *(_solid(p) for bar in self.spec.bars for p in (*bar.pry, *bar.room))]
        cuts += [_solid(c) for _, c in self.spec.cuts]
        cuts += self._corners() if self.spec.profile else []
        return Part((self.block - cuts).clean().wrapped)

    @cached_property
    def body(self) -> Part:
        """The case (see the module docstring), in K: with the snap fits' pins and sockets."""
        specs = {bar.key: bar for bar in self.spec.bars}
        sockets = [s for k in self.snaps if specs[k].socket == "case" for s in self._sockets(k)]
        pins = [pin for k, pins in self.snap_pins.items() if specs[k].socket == "bar" for pin in pins]
        body = self.cut - sockets if sockets else self.cut
        if self.spec.feet:
            body = body - self.feet_negatives
        if self.logo_cut is not None:
            body = body - self.logo_cut
        return Part((body + pins).clean().wrapped) if pins else Part(body.wrapped)

    @cached_property
    def logo_cut(self) -> Part | None:
        """The logo's groove in the underside (spec.logo: its `up` as you look at the underside), or None. Noted if
        there is less than 1 of case over it (a room comes too close)."""
        logo = self.spec.logo
        if logo is None:
            return None
        n = -self.bottom.z_dir  # out of the underside
        cut = logo.cut(self.bottom_z(logo.x, logo.y), outward=tuple(n))
        over = Pos(*(n * -1.0)) * cut  # 1 further in: case all through
        missing = over - self.cut
        if missing is not None and missing.volume > 1e-3:
            self.notes.append(f"the logo at ({logo.x:g}, {logo.y:g}) has less than 1 of case over it ({missing.volume:.1f} mm3 missing): move it")
        return cut

    # --- Features (M5)
    @cached_property
    def snaps(self) -> dict[str, list[tuple[Location, float]]]:
        """Bar -> where each snap fit goes (the joint's frame, snapfit.mate_location) and the socket's beta. The
        socket in the bar (socket "bar"): the pin goes up into it, beta from the bar's print_up; the snap's (x,
        y) is the middle of the socket's block, which must be inside the bar. The socket in the case: the pin
        goes down into it, beta from the case's print; its block must be inside the case. The arms bend along
        whichever of X, Y, Z across the pin fits (the bar's `arms` tried first), each block clear of the bar's
        others and, in the case, of other bars' sockets. A socket that fits no way is left out, with its pin, and
        noted (`notes`)."""
        from snapfit import SnapSocket, mate_location

        found, taken = {}, []  # taken: the sockets' blocks in the case so far
        for bar in self.spec.bars:
            if bar.socket == "bar":
                inside = _union([_prism(b) for b in bar.blocks])
                inside = inside - [_solid(c) for c in bar.cuts] if bar.cuts else inside
                up = bar.print_up
            else:
                inside, up = self.cut, self.up
            insert, n = bar.way_in, Vector(*bar.way_in).normalized()
            found[bar.key], ways = [], ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
            sizes = self.snap_sizes[bar.key] = []
            for x, y, *rest in bar.snaps:
                point, size = Vector(x, y, rest[0] if rest else bar.underside), rest[1] if len(rest) > 1 else bar.snap
                for arms in ((bar.arms,) if bar.arms else ()) + ways:
                    if abs(Vector(*arms).normalized().dot(n)) > 0.99:
                        continue  # the arms bend across the pin
                    place, beta = mate_location(point, insert=insert, print_up=up, arm_dir=arms)
                    off = (place * SnapSocket(size, beta).block()).bounding_box().center() - point
                    off = off - n * off.dot(n)  # the block's middle off the point, across the way in
                    place, beta = mate_location(point - off, insert=insert, print_up=up, arm_dir=arms)
                    block = place * SnapSocket(size, beta).block()
                    outside = block - inside
                    others = bar.socket == "case" and any((common := block & t) is not None and common.volume > 1e-3 for t in taken)
                    if (outside is None or outside.volume < 1e-3) and not others:
                        break
                else:
                    self.notes.append(f"{bar.key}: the {size} socket at ({x:.1f}, {y:.1f}) doesn't fit in the {bar.socket} (beta {beta:g}): left out")
                    continue
                found[bar.key].append((place, beta))
                sizes.append(size)
                inside = inside - (place * SnapSocket(size, beta).block())  # the next one keeps clear of it
            blocks = [place * SnapSocket(size, beta).block() for (place, beta), size in zip(found[bar.key], sizes)]
            for a, b in combinations(blocks, 2):
                if (common := a & b) is not None and common.volume > 1e-3:
                    raise ValueError(f"{bar.key}: two of its sockets overlap")
            if bar.socket == "case":
                taken += blocks
        return found

    def _sockets(self, key: str) -> list[Part]:
        """The bar's snap fits' socket negatives, where they go."""
        from snapfit import SnapSocketNegative

        return [Part((place * SnapSocketNegative(size, beta)).wrapped) for (place, beta), size in zip(self.snaps[key], self.snap_sizes[key])]

    @cached_property
    def snap_pins(self) -> dict[str, list[Part]]:
        """Bar -> its snap fits' pins: on the case's floor in its pocket (socket "bar"), or on the bar."""
        from snapfit import SnapPin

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
        """Bar -> its pocket in the case: every block BAR_GAP bigger round about and over it, not under it."""
        found = {}
        for bar in self.spec.bars:
            grown = [_lifted(b, BAR_GAP) for b in bar.blocks]
            found[bar.key] = _union([_solid(p) for p in bar.pocket] if bar.pocket else [_prism(b, BAR_GAP) for b in grown])
        return found

    # --- Feet
    def _under(self, x: float, y: float) -> Plane:
        """The underside's frame at (x, y) in K: z up from the desk, x along K's X."""
        return Plane((x, y, self.bottom_z(x, y)), x_dir=(1, 0, 0), z_dir=self.frames.desk_up)

    def _slot_planes(self) -> list[tuple[Plane, float]]:
        """Each front slot: the plane of its cross-section at its left end (x along the underside's Y, y up,
        z along X) and its length."""
        feet, y0 = self.spec.feet, self.extent[2]
        found = []
        for x0, x1 in feet.slots:
            under = self._under(x0, y0 + feet.inset)
            found.append((Plane(under.origin, x_dir=under.y_dir, z_dir=under.x_dir), x1 - x0))
        return found

    @cached_property
    def leg_snaps(self) -> list[tuple[Location, float]]:
        """Each rear leg's snap fit: the joint's frame (the pin goes up into the case) and the socket's beta. The
        arms bend along whichever of X, Y fits; the socket's block must be inside the case, clear of other
        sockets."""
        from snapfit import SnapSocket, mate_location

        feet, up = self.spec.feet, self.frames.desk_up
        others = [s for b in self.spec.bars if b.socket == "case" for s in self._sockets(b.key)]
        inside = self.cut - others if others else self.cut
        found = []
        for x, y in feet.legs:
            point = self._under(x, y).from_local_coords((0, 0, feet.recess))
            for arms in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)):
                place, beta = mate_location(point, insert=up, print_up=self.up, arm_dir=arms)
                outside = (place * SnapSocket(feet.snap, beta).block()) - inside
                if outside is None or outside.volume < 1e-3:
                    break
            else:
                raise ValueError(f"the leg at ({x}, {y}): its {feet.snap} socket doesn't fit in the case")
            found.append((place, beta))
        return found

    @cached_property
    def feet_negatives(self) -> list[Part]:
        """Cut from the body: the front slots (the mouth narrower: it holds the rubber), each leg's recess (its
        footprint BAR_GAP bigger) and socket."""
        from build123d import Polyline, make_face
        from snapfit import SnapSocketNegative

        feet = self.spec.feet
        w, h = feet.rubber
        a, b, d = w / 2 - feet.grip, w / 2, h - feet.out  # the mouth, inside, the depth
        profile = make_face(Polyline((-a, -1.0), (a, -1.0), (a, 0.0), (b, 0.6), (b, d), (-b, d), (-b, 0.6), (-a, 0.0), close=True))
        found = [Part(extrude(plane * profile, amount=length).wrapped) for plane, length in self._slot_planes()]
        lw, ld = feet.leg
        for x, y in feet.legs:
            recess = Box(lw + 2 * BAR_GAP, ld + 2 * BAR_GAP, feet.recess + 1.0, align=UP_FROM_BASE)
            found.append(Part((self._under(x, y).location * Pos(0, 0, -1.0) * recess).wrapped))
        found += [Part((place * SnapSocketNegative(feet.snap, beta)).wrapped) for place, beta in self.leg_snaps]
        return found

    def rubber(self) -> list[Part]:
        """The front rubber in its slots (to look at), in K."""
        from build123d import Rectangle

        w, h = self.spec.feet.rubber
        out = self.spec.feet.out
        return [Part(extrude(plane * Pos(0, (h - 2 * out) / 2) * Rectangle(w, h), amount=length).wrapped) for plane, length in self._slot_planes()]

    def legs(self, angle: float) -> dict[str, tuple[Part, Part]]:
        """The rear legs that tilt the case `angle` degrees more (its rear up) on the desk: leg -> (its body
        with the pin, its pad), in K. Its underside is the desk: through the front rubber's bottom, `angle` to
        the case's underside. angle 0: as high as the rubber."""
        from snapfit import SnapPin

        feet = self.spec.feet
        front = self._slot_planes()[0][0].origin  # on the front rubber's middle line
        t = math.radians(angle)
        lw, ld = feet.leg
        found = {}
        for k, ((x, y), (place, _)) in enumerate(zip(feet.legs, self.leg_snaps), 1):
            under = self._under(x, y)
            dy = under.to_local_coords(front).Y  # the front rubber, in front of the leg
            desk = Plane((0, dy, -feet.out), x_dir=(1, 0, 0), z_dir=(0, math.sin(t), math.cos(t)))
            low = -feet.out + dy * math.tan(t) - lw - ld  # well under the leg
            block = Pos(0, 0, low) * Box(lw, ld, feet.recess - low, align=UP_FROM_BASE)
            above = desk * Box(1000, 1000, 100, align=UP_FROM_BASE)
            pad = desk * Box(1000, 1000, feet.pad, align=UP_FROM_BASE)
            leg = block & above
            body = Part((under.location * (leg - pad)).wrapped) + place * SnapPin(feet.snap)
            found[f"leg {k}"] = (Part(body.clean().wrapped), Part((under.location * (leg & pad)).wrapped))
        return found

    def legs_printed(self, angle: float, spacing: float = 5.0) -> list[tuple[Part, Part]]:
        """The legs for `angle`, each turned onto its pad (the pin up) and on the bed, side by side along X."""
        t = math.radians(angle)
        found, x = [], 0.0
        for (body, pad), (lx, ly) in zip(self.legs(angle).values(), self.spec.feet.legs):
            under = self._under(lx, ly)
            down = under.location * Plane((0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, math.sin(t), math.cos(t))).location
            turn = down.inverse()
            body, pad = turn * body, turn * pad
            bb = (body + pad).bounding_box()
            to_bed = Pos(x - bb.min.X, -bb.center().Y, -bb.min.Z)
            found.append((to_bed * body, to_bed * pad))
            x += bb.size.X + spacing
        return found

    def bars_stuck(self) -> dict[str, float]:
        """Bar -> how much case its way out takes (mm³): lifted straight up past the case's top (the keyboard
        off, the snaps let go: the case without its pins). Empty: every bar comes out. A bar is upright prisms,
        so its way up is each block reaching up past the top (the sockets and cuts inside change nothing)."""
        found = {}
        for bar in self.spec.bars:
            if not bar.lifts:
                continue
            way = _union([_prism(_lifted(b, self.top + 1.0 - b.z1)) for b in bar.blocks])
            hit = way & self.cut
            if hit is not None and hit.volume > 1e-3:
                found[bar.key] = hit.volume
        return found

    def bars_printed(self, spacing: float = 5.0) -> dict[str, tuple[Part, Part | None]]:
        """Bar -> (the part, its windows or None) as it prints: turned so its print_up is up, on the bed."""
        found = {}
        for bar in self.spec.bars:
            turn = Plane((0, 0, 0), x_dir=(1, 0, 0) if abs(bar.print_up[0]) < 0.5 else (0, 1, 0), z_dir=bar.print_up).location.inverse()
            part, windows = turn * self.bars[bar.key], self.windows.get(bar.key)
            bb = (part + windows).bounding_box() if windows is not None else part.bounding_box()
            to_bed = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z)
            found[bar.key] = (to_bed * part, to_bed * (turn * windows) if windows is not None else None)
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

    def crop(self, x0: float, x1: float, y0: float, y1: float, printed: bool = True) -> Part:
        """The body within x0..x1, y0..y1 (in K, its whole height): a test print of one place. printed:
        turned for printing and on the bed, as the case prints."""
        low = min(self.bottom_z(x, y) for x in (x0, x1) for y in (y0, y1)) - 1.0
        box = Pos((x0 + x1) / 2, (y0 + y1) / 2, low) * Box(x1 - x0, y1 - y0, self.top + 1.0 - low, align=UP_FROM_BASE)
        piece = Part((self.body & box).clean().wrapped)
        return Part(on_bed(piece, self.frames.kb_to_print).wrapped) if printed else piece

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
def _prism(prism, grow: float = 0.0) -> Part:
    """A Prism or Post (in K) as a solid, its outline `grow` bigger (square corners). A solid as it is, or
    `grow` bigger all round."""
    if not isinstance(prism, (Prism, Post)):
        return Part(offset(prism, grow, kind=Kind.INTERSECTION).wrapped) if grow else Part(prism.wrapped)
    face = prism.face()
    if grow:
        face = offset(face, grow, kind=Kind.INTERSECTION).faces()[0]
    return Part((Pos(0, 0, prism.z0) * extrude(face, amount=prism.z1 - prism.z0, dir=(0, 0, 1))).wrapped)


def _solid(item) -> Part:
    """A Prism or Post as a solid; a solid as it is."""
    return _prism(item) if isinstance(item, (Prism, Post)) else Part(item.wrapped)


def _smooth(t: float) -> float:
    """0 at 0, 1 at 1, level at both ends."""
    return t * t * (3.0 - 2.0 * t)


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
