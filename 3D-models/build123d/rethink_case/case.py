"""The case: one body around the keyboard and the parts under it, modeled in the keyboard frame K.

The skeleton (M3), what the features (M5) go into:

    bays       each part under the keyboard (Bay): where its own frame sits in K, its way out from there
    rooms      the keyboard's pocket (keyboard.py) and every bay's keepout swept along its way out (moves.py),
               with the gaps for the way the case prints: the printer's up in K (frames.py, clearance.py)
    layers     where a room's top comes closer than `min_layer` under another room's bottom, the layer of case
               between them goes too: it wouldn't print well and would hold nothing
    stack-up   the top: the keyboard's lip_top. The bottom: parallel to the desk (kb_angle), `floor` under the
               lowest room, and low enough for the screw heads to sink in (its "set by" says which)
    outline    a rectangle with round corners around every room, the walls added: `side` left and right,
               `front`, `rear`
    body       the outline from the bottom up to the top, less the rooms, the layers and the screws' holes,
               all cut at once
    standoffs  under each screwed post the case stays solid, unless a bay's way passes there: standoffs() says
               which. That post's boss then goes onto the bar that fills the way (M5, as in the prototype)

Checks (checks.py and here): valid, the parts at rest don't touch it, no way out cuts the case's top outside
the keyboard's opening, rooms closer than a wall, standoffs, overhangs, the printer.

To compare cases (angles, print directions): summary(). A test print of one place: crop().
"""

from dataclasses import dataclass
from functools import cached_property
from itertools import combinations, product

from build123d import Align, Box, Cylinder, Face, Location, Part, Plane, Pos, RectangleRounded, Shape, Vector, extrude

from rethink_case.checks import H2D, Printer, fits, overhangs, problems
from rethink_case.clearance import KEYBOARD
from rethink_case.frames import Frames, on_bed
from rethink_case.keyboard import Keyboard
from rethink_case.moves import Move, Slide

EPS = 1e-6
UP_FROM_BASE = (Align.CENTER, Align.CENTER, Align.MIN)
BELOW = (Align.CENTER, Align.CENTER, Align.MAX)
SHELL = 0.8  # mm of walls, top and bottom skins all round, for the filament estimate (2 perimeters of 0.4)
INFILL = 0.15  # inside the shell
PETG = 1.27  # g/cm³


@dataclass(frozen=True)
class Walls:
    """The case's thicknesses (mm). The defaults give the Fusion prototype's T420 case (294 x 170 x 13.75)."""

    side: float = 2.85  # left and right of the rooms (3.0 from the keyboard's plate)
    front: float = 8.55  # in front of the rooms: the palm rest's edge (its profile: M7)
    rear: float = 1.45  # behind the rearmost room (the Control Board's USB-C): flat, the plug's recess goes in (M5)
    floor: float = 1.5  # under every room, at least
    corner: float = 3.0  # the outline's corners, seen from above
    min_layer: float = 1.0  # a level layer of case thinner than this between two rooms goes (5 layers of 0.2)


@dataclass(frozen=True, eq=False)
class Bay:
    """A part in the case. `at` puts the part's own frame into K, `removal` takes it out from there (moves in K,
    the first one first: the way in is the same backwards).

    part  a Board (parts/board.py) or a Battery (parts/battery.py): anything with keepout(up=...) and shape()
    """

    name: str
    part: object
    at: Location
    removal: tuple[Move, ...] = ()

    def up(self, up) -> tuple[float, float, float]:
        """The printer's `up` (given in K) in the part's own frame."""
        frame, u = Plane(self.at), Vector(*up)
        return (u.dot(frame.x_dir), u.dot(frame.y_dir), u.dot(frame.z_dir))

    def shape(self) -> Shape:
        """The part where it sits, in K."""
        return self.at * self.part.shape()

    def keepout(self, up=(0, 0, 1)) -> Part:
        """Its keepout where it sits, in K, with the gaps for the printer's `up` (in K)."""
        return self.at * self.part.keepout(up=self.up(up))

    def room(self, up=(0, 0, 1)) -> Part:
        """Its keepout swept along the way out: the room it needs in the case."""
        from rethink_case.moves import swept

        return swept(self.keepout(up), list(self.removal))

    def placed(self, shape: Shape, moves: list[Move] | None = None) -> Shape:
        """`shape` (in K) where the moves take it (default: the whole way out)."""
        for move in self.removal if moves is None else moves:
            shape = Pos(*move.vector) * shape if isinstance(move, Slide) else shape.rotate(move.axis, move.angle)
        return shape


@dataclass(frozen=True, eq=False)
class CaseSpec:
    name: str
    keyboard: Keyboard
    bays: tuple[Bay, ...]
    walls: Walls = Walls()
    frames: Frames = Frames()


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
        self.spec = spec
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
        the floor, every screw's head less its sink."""
        to_desk, floor = self.frames.kb_to_desk, self.walls.floor
        found = {name: (to_desk * room).bounding_box().min.Z - floor for name, room in self.rooms.items()}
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
    def body(self) -> Part:
        """The case (see the module docstring), in K."""
        x0, x1, y0, y1 = self.extent
        low = min(self.bottom_z(x, y) for x in (x0, x1) for y in (y0, y1)) - 1.0
        block = Pos(0, 0, low) * extrude(self.outline, amount=self.top - low, dir=(0, 0, 1))
        under = self.bottom.location * Box(4000, 4000, 1000, align=BELOW)
        block = block - under
        cuts = [*self.rooms.values(), *(layer.solid for layer in self.layers), *self.screw_holes]
        return Part((block - cuts).clean().wrapped)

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
