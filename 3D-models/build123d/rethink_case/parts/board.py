"""A circuit board read from its STEP file: its own frame, a simple keepout, and datums.

The BOARD FRAME, set by the board's BoardSpec:
    origin  the middle of the board's bounding box, on its top face
    Z       up: the side that faces up in the case
    X, Y    in the board's plane. Each spec says which way they point (Y: towards the case's rear)
Everything below is in this frame. The variant places the frame in the case (keyboard frame K).

THE KEEPOUT (semi-automatic, the user's way):
    slab   the board's outline grown by the side gap, from the gap under the board to the gap over it
    sides  on each side ONE polygon around the components' footprints (their bounding boxes seen from
           above) and the spec's hand-drawn extras (parts the STEP file doesn't have): their convex
           hull, grown by the gaps, cut back to the slab's outline. As high as the highest of them, plus
           the gap. One level per side, few points: the case over the board prints as one bridge, not
           many steps. Parts that stick out past the board's edge (the switch knob) are added as they are.
    own    components the spec names, and extras marked own, get a block of their own: a tall part (the
           battery connector, the button) doesn't lift the whole side. Own parts that overlap seen from above
           share one block (the battery connector and the room to plug it in).
    pockets  (BoardSpec.pockets) components under the board that get a block of their own, as own, and
           under which the case's floor may be thinner (Walls.pocket_floor): a deep spot like the Control
           Board's USB-C, so the floor under the rest doesn't follow it down (user, Dec 9).
    boxes  (BoardSpec.boxes) instead: on each side ONE box around everything on it, as high as the
           tallest; own blocks and pockets get a box of their own. The simplest negative: one ceiling over
           the board, one floor under its parts, and swept along the way out it stays a few boxes (the
           Control Board, user Dec 9). The slab follows the board's outline (user, Dec 11: the case right
           behind its edge), its notches filled where the boxes over and under the board both reach, and
           each part past the board's edge (USB-C) has its own box: no slot along the rest of that edge (user,
           Dec 10: the board can't be pushed in there). Under the board its ends, outside the parts' box,
           rest on the case; lips and ledges narrower than MIN_LIP go.
    rear_wall  (BoardSpec.rear_wall, with boxes) every box over the board reaches its rear edge (Y+), along its
           outline, as high as the box: the case stands behind the board, no ledge over its rear edge (user,
           Dec 11: it was a slot, and a ceiling of its own for the printer). In keepout() only: regions() keeps
           the boxes as they are.
    rear_lip   (BoardSpec.rear_lip) the case comes down to the slab's top over the board's rear edge, behind
           every part on its top (each grown and swept forward: the board slides back into place under it), at
           most this deep: it holds the rear edge down (user, Dec 18: as the adapter board is held; the CB's rear
           had nothing). Pieces narrower than MIN_LIP across go. With rear_lip_ends only that wide at both
           ends of the band (user, Dec 20: the whole band made the board impossible to put in; two small lips at
           the corners only barely hold it down). In keepout() only.
Prisms only (level tops, upright walls): simple for printing, fast and safe for solidsweep.

THE GAPS: see clearance.py. Two sets: BOARD for the slab (the case holds the board: 0.15 at its edges,
0.1 over it, 0.05 under it) and PARTS for the footprints and levels (0.15 at the sides, 0.25 over, 0.15
under), both for the board lying flat in the printer; other print directions mix them.

DATUMS: a Location for each connector (and LED, button...), on the middle of the component's face where
the mating part comes from. Its Z points that way: out of the connector, towards the cable or plug. Its X
is the board's X, or the board's Y when Z points along X.
"""

from dataclasses import dataclass, field, replace

from build123d import Axis, Box, Compound, Face, GeomType, Location, Part, Plane, Pos, Shape, Vector, Wire, extrude

from rethink_case.clearance import BOARD, PARTS, Clearance, Gaps, grow
from rethink_case.sources import StepItem

DIRECTIONS = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
SIDES = ("top", "bottom")
EPS = 1e-6
MIN_LIP = 2.0  # mm: in a box keepout, narrower lips over the board's edge (or ledges under it) go


# --- Specs
@dataclass(frozen=True)
class Extra:
    """A keepout drawn by hand, in the board frame: parts the STEP file doesn't have, room for a plug...

    side    "top" or "bottom"
    points  its outline (its convex hull is used)
    height  from the board's face, without the gap
    own     False: joins the side's polygon. True: a block of its own
    """

    name: str
    side: str
    points: tuple[tuple[float, float], ...]
    height: float
    own: bool = False


@dataclass(frozen=True)
class BoardSpec:
    """How to read one board from its STEP file.

    board_label  the label of the bare board (the PCB solid)
    x_dir        the board frame's X, in the file's coordinates
    z_dir        the board frame's Z (the side that faces up in the case), in the file's coordinates
    datums       name -> (label, direction): every item whose label path has an entry starting with
                 `label` belongs to it; direction is one of +x, -x, +y, -y, +z, -z (board frame).
                 A name with "{i}" gives one datum per item, numbered 1, 2, ... from the lowest x.
    own          labels of components that get a block of their own (taller than the rest of their side)
    extras       hand-drawn keepouts (Extra)
    moves        label -> the other places the component goes to, as moves from where the file has it
                 (a slide switch's knob): its footprint covers all of them
    pockets      name -> label: components under the board that get a block of their own, with a thinner
                 floor under it (see the module docstring)
    boxes        True: one box per side around all of it instead of the hull (see the module docstring)
    rear_wall    with boxes: the boxes over the board reach its rear edge (see the module docstring)
    rear_lip     the case's lip over the board's rear edge, at most this deep (0: none; see the module docstring)
    rear_lip_ends  with rear_lip: only this wide at both ends of the band (0: all of it)
    headroom     with boxes: side -> the shared box (not the own blocks, not the pockets) this much taller: room
                 for the case's ceiling over it to sag
    """

    name: str
    board_label: str
    x_dir: tuple[float, float, float]
    z_dir: tuple[float, float, float]
    datums: dict[str, tuple[str, str]] = field(default_factory=dict)
    own: tuple[str, ...] = ()
    extras: tuple[Extra, ...] = ()
    moves: dict[str, tuple[tuple[float, float, float], ...]] = field(default_factory=dict)
    pockets: dict[str, str] = field(default_factory=dict)
    boxes: bool = False
    rear_wall: bool = False
    rear_lip: float = 0.0
    rear_lip_ends: float = 0.0
    headroom: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class Footprint:
    """What one component (or extra) needs on one side of the board, without gaps."""

    label: str
    side: str  # "top" or "bottom"
    points: tuple[tuple[float, float], ...]  # outline seen from above (a component: its bounding box)
    reach: float  # how far it sticks out of the board's face
    own: bool
    pocket: str | None = None  # its name in BoardSpec.pockets: a block of its own, a thinner floor under it


@dataclass
class Region:
    """One polygon of the keepout on one side of the board."""

    side: str  # "top" or "bottom"
    area: Shape  # in the board's plane (z = 0), gaps included: a Face (or a Sketch of several)
    height: float  # how far it reaches from the board's face, gap included
    labels: list[str]  # the components and extras in it
    pocket: str | None = None  # BoardSpec.pockets' name: a block of its own, a thinner floor under it


def _matches(item: StepItem, label: str) -> bool:
    return any(part.startswith(label) for part in item.path)


# --- The board
class Board:
    """A board from its STEP items, moved into its own frame (see the module docstring).

    board        the bare board, in the board frame
    components   every other item, in the board frame (label paths kept)
    thickness    of the bare board
    outline      the board's outer outline at z = 0 (holes filled)
    datums       name -> Location
    """

    def __init__(self, spec: BoardSpec, items: list[StepItem]):
        boards = [i for i in items if i.label == spec.board_label]
        if len(boards) != 1:
            raise ValueError(f"{spec.name}: {len(boards)} items labelled {spec.board_label!r}, expected 1")
        self.spec = spec

        # the frame: origin in the middle of the board's box, on the top face
        z = Vector(spec.z_dir).normalized()
        raw = boards[0].shape
        bb = raw.bounding_box()
        half = abs(Vector(*bb.size).dot(z)) / 2  # half the thickness along z (the box is aligned with the file's axes)
        plane = Plane(bb.center() + z * half, x_dir=spec.x_dir, z_dir=spec.z_dir)
        self.from_file = plane.location.inverse()  # file coordinates -> board frame

        self.board = self.from_file * raw
        self.components = [StepItem(i.path, self.from_file * i.shape) for i in items if i is not boards[0]]
        self.extras = list(spec.extras)  # the spec's, and those added by add_extra()
        self._footprints = None  # found on first use
        board_bb = self.board.bounding_box()
        self.thickness = board_bb.size.Z
        if abs(board_bb.max.Z) > 1e-3:
            raise ValueError(f"{spec.name}: the board's top face isn't at z = 0 (z_dir along a file axis?)")
        top = self.board.faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1]
        self.outline = Face(top.outer_wire())
        self.datums = self._datums()
        for label in (*spec.own, *spec.moves):  # a typo would quietly do nothing
            if not any(_matches(c, label) for c in self.components):
                raise ValueError(f"{spec.name}: no component labelled {label}...")
        for extra in spec.extras:
            if extra.side not in SIDES:
                raise ValueError(f"{spec.name}: extra {extra.name!r}: side {extra.side!r}, not top or bottom")

    def add(self, label: str, shape: Shape):
        """A part of ours that sits on the board (the FFC guide), already in the board frame."""
        self.components.append(StepItem((label,), shape))
        self._footprints = None

    def add_extra(self, extra: Extra):
        """A hand-drawn keepout found at run time (the FFC guide's room to snap on)."""
        self.extras.append(extra)
        self._footprints = None

    # --- Datums
    def _datums(self) -> dict[str, Location]:
        found = {}
        for name, (label, direction) in self.spec.datums.items():
            members = [c for c in self.components if _matches(c, label)]
            if not members:
                raise ValueError(f"{self.spec.name}: datum {name!r}: no item labelled {label}...")
            d = Vector(*DIRECTIONS[direction])
            if "{i}" in name:
                members.sort(key=lambda c: c.shape.bounding_box().center().X)
                for k, member in enumerate(members, 1):
                    found[name.format(i=k)] = self._datum([member], d)
            else:
                found[name] = self._datum(members, d)
        return found

    @staticmethod
    def _datum(members: list[StepItem], d: Vector) -> Location:
        """On the middle of the members' common box face that looks along d, Z along d."""
        boxes = [m.shape.bounding_box() for m in members]
        lo = Vector(*(min(tuple(b.min)[i] for b in boxes) for i in range(3)))
        hi = Vector(*(max(tuple(b.max)[i] for b in boxes) for i in range(3)))
        middle = (lo + hi) * 0.5
        half = (hi - lo) * 0.5
        point = middle + Vector(d.X * half.X, d.Y * half.Y, d.Z * half.Z)
        x_dir = (0, 1, 0) if abs(d.X) > 0.5 else (1, 0, 0)
        return Plane(point, x_dir=x_dir, z_dir=d).location

    # --- Keepout
    def footprints(self) -> list[Footprint]:
        """Every component's footprint on each side it sticks out of, and the spec's extras. Side "edge":
        a part beside the board's edge, between its faces (the FFC guide's lip): it widens the slab."""
        if self._footprints is None:
            self._footprints = self._find_footprints()
        return self._footprints

    def _find_footprints(self) -> list[Footprint]:
        """(A pocket's label may also name extras, by the start of their name: parts of ours added at run time,
        such as the FFC guide and its room, so the labels are checked here, not in __init__.)"""
        t = self.thickness
        for label in self.spec.pockets.values():  # a typo would quietly do nothing
            if not any(_matches(c, label) for c in self.components) and not any(e.name.startswith(label) for e in self.extras):
                raise ValueError(f"{self.spec.name}: no component or extra labelled {label}...")
        found = []
        for c in self.components:
            pocket = next((name for name, label in self.spec.pockets.items() if _matches(c, label)), None)
            own = any(_matches(c, label) for label in self.spec.own)  # a pocket's part is own on the bottom side only
            moves = [(0, 0, 0)] + [v for label, vs in self.spec.moves.items() if _matches(c, label) for v in vs]
            for side, b in self._boxes(c).items():
                x0 = min(b.min.X + v[0] for v in moves)
                x1 = max(b.max.X + v[0] for v in moves)
                y0 = min(b.min.Y + v[1] for v in moves)
                y1 = max(b.max.Y + v[1] for v in moves)
                if side == "top":
                    reach = max(b.max.Z + v[2] for v in moves)
                elif side == "bottom":
                    reach = max(-t - b.min.Z - v[2] for v in moves)
                else:  # "edge": the slab's height
                    reach = 0.0
                is_pocket = pocket if side == "bottom" else None
                found.append(Footprint(c.label, side, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), reach, own or is_pocket is not None, is_pocket))
        for e in self.extras:
            pocket = next((name for name, label in self.spec.pockets.items() if e.name.startswith(label)), None) if e.side == "bottom" else None
            found.append(Footprint(e.name, e.side, tuple(e.points), e.height, e.own or pocket is not None, pocket))
        return found

    def _boxes(self, c: StepItem) -> dict:
        """The component's bounding box on each side of the board it sticks out of, and on "edge" if it's
        beside the board's edge between the board's faces. A part in more than one of them (the FFC guide:
        on top, down the edge, hooked under) is cut at the board's faces: each gets its own box."""
        t, b = self.thickness, c.shape.bounding_box()
        beside = False
        if b.max.Z > -t + 1e-3 and b.min.Z < -1e-3 and b.size.X > EPS and b.size.Y > EPS:
            rest = _polygon([(b.min.X, b.min.Y), (b.max.X, b.min.Y), (b.max.X, b.max.Y), (b.min.X, b.max.Y)]) - self.outline
            beside = rest is not None and rest.area > EPS
        sides = [s for s, yes in (("top", b.max.Z > 1e-3), ("bottom", b.min.Z < -t - 1e-3), ("edge", beside)) if yes]
        if len(sides) < 2 or not c.shape.solids():
            return {side: b for side in sides}
        big = 2 * (b.diagonal + t)
        cutters = {
            "top": Pos(0, 0, big / 2) * Box(big, big, big),
            "bottom": Pos(0, 0, -t - big / 2) * Box(big, big, big),
            "edge": Pos(0, 0, -t / 2) * Box(big, big, t),
        }
        found = {}
        for side in sides:
            part = c.shape & cutters[side]
            # OCCT can't cut every model (Framework's USB-C gives nothing): then the whole box, on the safe side
            found[side] = part.bounding_box() if part is not None and part.volume > EPS else b
        return found

    def regions(self, board: Clearance = BOARD, parts: Clearance = PARTS, up=(0, 0, 1)) -> list[Region]:
        """The keepout's polygons on both sides (see the module docstring)."""
        return self._regions(parts.gaps(up), self._slab_face(board.gaps(up), parts.gaps(up)))

    def _regions(self, gaps: Gaps, slab: Shape) -> list[Region]:
        if self.spec.boxes:
            return self._box_regions(gaps, slab)
        found = []
        footprints = self.footprints()
        for side in SIDES:
            members = [f for f in footprints if f.side == side]
            shared = [f for f in members if not f.own]
            if shared:
                area = _polygon(_grown(shared, gaps)) & slab
                for f in shared:  # what sticks out past the board's edge stays whole
                    grown = _polygon(_grown([f], gaps))
                    rest = grown - slab
                    if rest is not None and rest.area > EPS:
                        area = area + grown
                height = max(f.reach for f in shared) + gaps.beyond(side)
                found.append(Region(side, area, height, sorted({f.label for f in shared})))
            for group in _own_groups(members):
                area, height = _polygon(_grown(group, gaps)), max(f.reach for f in group) + gaps.beyond(side)
                found.append(Region(side, area, height, sorted({f.label for f in group}), group[0].pocket))
        return found

    def _box_regions(self, gaps: Gaps, slab: Shape) -> list[Region]:
        """One box per side around every footprint on it (grown), as high as the tallest (BoardSpec.boxes);
        own blocks and pockets a box each. A lip of case over (or a ledge under) the board's edge narrower
        than MIN_LIP goes: the box reaches the slab's edge there."""
        sb = slab.bounding_box()

        def box(members: list[Footprint], side: str, pocket: str | None = None, extra: float = 0.0) -> Region:
            xs, ys = zip(*_grown(members, gaps))
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            x0 = sb.min.X if 0 < x0 - sb.min.X < MIN_LIP else x0
            x1 = sb.max.X if 0 < sb.max.X - x1 < MIN_LIP else x1
            y0 = sb.min.Y if 0 < y0 - sb.min.Y < MIN_LIP else y0
            y1 = sb.max.Y if 0 < sb.max.Y - y1 < MIN_LIP else y1
            height = max(f.reach for f in members) + gaps.beyond(side) + extra
            return Region(side, _rectangle(x0, y0, x1, y1), height, sorted({f.label for f in members}), pocket)

        found = []
        for side in SIDES:
            members = [f for f in self.footprints() if f.side == side]
            shared = [f for f in members if not f.own]
            if shared:
                room = box(shared, side, extra=self.spec.headroom.get(side, 0.0))
                # inside the slab's outline: past its round corners and behind its notches nothing is over or under the
                # board (user, Dec 21: a step 0.1 high there, and a ledge hanging 1.0 over the floor)
                inside = room.area & slab
                found.append(replace(room, area=inside.faces()[0]) if len(inside.faces()) == 1 else room)
            found += [box(group, side, group[0].pocket) for group in _own_groups(members)]
        return found

    def _slab_face(self, gaps: Gaps, parts: Gaps) -> Shape:
        """The board's outline grown by the side gaps (clearance.grow), and the "edge" footprints grown (each a
        box of its own). Boxes: the outline itself too (user, Dec 11: the case right behind the board's edge, not
        behind its box: the Control Board sticks out round its USB-C only), its notches filled where the parts'
        boxes are over and under them both (no thin layer of case left between them)."""
        face = grow(self.outline, gaps)
        for f in self.footprints():
            if f.side == "edge":
                face = face + _polygon(_grown([f], parts))
        if not self.spec.boxes:
            return face
        b = face.bounding_box()
        shared = {}  # side -> the box round its shared footprints, as in _box_regions
        for side in SIDES:
            members = [f for f in self.footprints() if f.side == side and not f.own]
            if members:
                xs, ys = zip(*_grown(members, parts))
                shared[side] = (min(xs), min(ys), max(xs), max(ys))
        if len(shared) == 2:
            (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = shared.values()
            x0, y0, x1, y1 = max(ax0, bx0, b.min.X), max(ay0, by0, b.min.Y), min(ax1, bx1, b.max.X), min(ay1, by1, b.max.Y)
            if x0 < x1 and y0 < y1:
                face = face + _rectangle(x0, y0, x1, y1)
        return face.clean()

    def keepout(self, board: Clearance = BOARD, parts: Clearance = PARTS, up=(0, 0, 1), pockets: bool = True) -> Part:
        """The room the board needs: the slab (board gaps) and the regions (parts gaps), for the printer's
        `up` (in the board frame; the default: the board lies flat in the printer). pockets=False: without
        the pockets' blocks (to find how low the rest goes)."""
        gaps, part_gaps = board.gaps(up), parts.gaps(up)
        slab_face = self._slab_face(gaps, part_gaps)
        t = self.thickness
        slab = Pos(0, 0, -t - gaps.z0) * extrude(slab_face, amount=t + gaps.z0 + gaps.z1, dir=(0, 0, 1))
        regions = self._regions(part_gaps, slab_face)
        blocks = [self._block(r) for r in regions if pockets or r.pocket is None]
        blocks += [self._block(r) for r in self._to_the_rear_edge(regions, gaps)]
        room = slab + blocks if blocks else slab
        lips = [Pos(0, 0, gaps.z1) * extrude(face, amount=max(r.height for r in regions) + 1.0) for face in self.rear_lip(gaps, part_gaps)]
        if lips:
            room = room - lips
        return Part(room.clean().wrapped)

    def rear_lip(self, gaps: Gaps, parts: Gaps) -> list[Face]:
        """BoardSpec.rear_lip seen from above (the board frame): the slab's outline behind every part on the top
        (each grown by `parts`, swept forward), at most rear_lip deep, a face per piece; with rear_lip_ends only that
        wide at the band's two ends; pieces narrower than MIN_LIP across go."""
        depth = self.spec.rear_lip
        top = [f for f in self.footprints() if f.side == "top"]
        if not depth or not top:
            return []
        outline = grow(self.outline, gaps)
        b = outline.bounding_box()
        boxes = [r.area.bounding_box() for r in self._regions(parts, self._slab_face(gaps, parts)) if r.side == "top"]
        xs = [x for b in boxes for x in (b.min.X, b.max.X)]  # as wide as the room over the board: to its end walls
        # one straight band: `depth` in front of the outline's rear edge (its longest edge along X: a notch or a tab
        # doesn't shape it), back past the outline (the room behind it is the case's anyway)
        along = [e for e in outline.edges() if e.geom_type == GeomType.LINE and abs(e.start_point().Y - e.end_point().Y) < EPS and e.start_point().Y > b.center().Y]
        edge = max(along, key=lambda e: e.length).start_point().Y
        lip = _rectangle(min(xs), edge - depth, max(xs), b.max.Y + 1.0)
        ends = self.spec.rear_lip_ends
        if ends:  # the corners only
            lip = lip & (_rectangle(min(xs), edge - depth, min(xs) + ends, b.max.Y + 1.0) + _rectangle(max(xs) - ends, edge - depth, max(xs), b.max.Y + 1.0))
        for f in top:  # it and everything in front of it: its way in, under the lip's place
            points = _grown([f], parts)
            lip = lip - _polygon(points + [(x, y - 1000.0) for x, y in points])
        return [face for face in lip.faces() if face.bounding_box().size.X >= MIN_LIP]

    def _to_the_rear_edge(self, regions: list[Region], gaps: Gaps) -> list[Region]:
        """BoardSpec.rear_wall: behind each box over the board, the board's outline (grown by the board's side
        gaps) up to its rear edge, as high as the box (see the module docstring)."""
        if not (self.spec.boxes and self.spec.rear_wall):
            return []
        outline = grow(self.outline, gaps)
        rear = outline.bounding_box().max.Y + 1.0
        found = []
        for r in regions:
            if r.side != "top" or r.pocket is not None:
                continue
            b = r.area.bounding_box()
            behind = _rectangle(b.min.X, b.max.Y - 0.1, b.max.X, rear) & outline  # 0.1 into the box: one room
            if behind is not None and behind.area > EPS:
                found.append(Region("top", behind, r.height, [f"{label} (to the rear edge)" for label in r.labels]))
        return found

    def pockets(self, board: Clearance = BOARD, parts: Clearance = PARTS, up=(0, 0, 1)) -> dict[str, Part]:
        """The pockets' blocks (BoardSpec.pockets), by name, as in keepout()."""
        part_gaps = parts.gaps(up)
        regions = self._regions(part_gaps, self._slab_face(board.gaps(up), part_gaps))
        return {r.pocket: self._block(r) for r in regions if r.pocket is not None}

    def _block(self, region: Region) -> Part:
        """A region's block: from the board's face out to its height."""
        if region.side == "top":
            return extrude(region.area, amount=region.height, dir=(0, 0, 1))
        return Pos(0, 0, -self.thickness) * extrude(region.area, amount=region.height, dir=(0, 0, -1))

    def shape(self) -> Compound:
        """The board with all its components, in the board frame: for the viewer and for checks."""
        return Compound([self.board, *(c.shape for c in self.components)])


def _own_groups(members: list[Footprint]) -> list[list[Footprint]]:
    """The own footprints, one group each, but the members of one pocket together (a part and its hand-drawn
    room: the FFC guide's hooks): a pocket is one block. Own footprints that overlap seen from above (their
    boxes: a connector and the room to plug it in) are one group too."""
    own = [f for f in members if f.own]
    pockets = list(dict.fromkeys(f.pocket for f in own if f.pocket is not None))
    groups: list[list[Footprint]] = []
    for f in (f for f in own if f.pocket is None):
        joined = [g for g in groups if any(_overlap(f, h) for h in g)]
        for g in joined:
            groups.remove(g)
        groups.append([h for g in joined for h in g] + [f])
    return groups + [[f for f in own if f.pocket == name] for name in pockets]


def _overlap(a: Footprint, b: Footprint, by: float = 0.01) -> bool:
    """Do the two footprints' boxes overlap seen from above, or come closer than `by` (they touch)?"""
    (ax, ay), (bx, by_) = zip(*a.points), zip(*b.points)
    return min(ax) < max(bx) + by and min(bx) < max(ax) + by and min(ay) < max(by_) + by and min(by_) < max(ay) + by


# --- Polygons
def _grown(footprints: list[Footprint], gaps: Gaps) -> list[tuple[float, float]]:
    """The footprints' points, each moved to every corner of the gap rectangle: their hull is the grown hull."""
    return [(x + dx, y + dy) for f in footprints for x, y in f.points for dx, dy in gaps.corners]


def _hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """The convex hull, counter-clockwise (Andrew's monotone chain)."""
    pts = sorted({(round(x, 6), round(y, 6)) for x, y in points})
    if len(pts) < 3:
        raise ValueError(f"a hull needs 3 points, got {pts}")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _rectangle(x0: float, y0: float, x1: float, y1: float) -> Face:
    return _polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _polygon(points: list[tuple[float, float]]) -> Face:
    """The convex hull of the points as a face at z = 0."""
    return Face(Wire.make_polygon([(x, y, 0) for x, y in _hull(points)], close=True))
