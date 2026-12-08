"""A circuit board read from its STEP file: its own frame, a simple keepout, and datums.

The BOARD FRAME, set by the board's BoardSpec:
    origin  the middle of the board's bounding box, on its top face
    Z       up: the side that faces up in the case
    X, Y    in the board's plane. Each spec says which way they point (Y: towards the case's rear)
Everything below is in this frame. The variant places the frame in the case (keyboard frame K).

THE KEEPOUT (semi-automatic, the user's way): not the components themselves, but
    1. the board's outline, grown by `gap`, as thick as the board plus `gap` above and below
    2. on each side, the components' footprints (their bounding boxes seen from above, grown by
       `gap`), merged into a few simple polygons where they are closer than `merge`; each polygon
       is as high as its highest component, plus `gap`
Prisms only, every face flat and level or upright (the slab keeps the board's rounded corners):
simple for printing, fast and safe for solidsweep. Sweeping every component would give ugly
overhangs and too tight a fit.

DATUMS: a Location for each connector (and LED, button...), on the middle of the component's
face where the mating part comes from. Its Z points that way: out of the connector, towards the
cable or plug. Its X is the board's X, or the board's Y when Z points along X.
"""

from dataclasses import dataclass, field

from build123d import Axis, Compound, Face, Kind, Location, Part, Plane, Pos, Rectangle, Vector, extrude, offset

from rethink_case.sources import StepItem

DIRECTIONS = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}


@dataclass(frozen=True)
class BoardSpec:
    """How to read one board from its STEP file.

    board_label  the label of the bare board (the PCB solid)
    x_dir        the board frame's X, in the file's coordinates
    z_dir        the board frame's Z (the side that faces up in the case), in the file's coordinates
    datums       name -> (label, direction): every item whose label path has an entry starting with
                 `label` belongs to it; direction is one of +x, -x, +y, -y, +z, -z (board frame).
                 A name with "{i}" gives one datum per item, numbered 1, 2, ... from the lowest x.
    merge        footprints closer than this (mm) become one polygon
    """

    name: str
    board_label: str
    x_dir: tuple[float, float, float]
    z_dir: tuple[float, float, float]
    datums: dict[str, tuple[str, str]] = field(default_factory=dict)
    merge: float = 2.0


@dataclass
class Region:
    """One polygon of the keepout on one side of the board."""

    side: str  # "top" or "bottom"
    face: Face  # in the board's plane (z = 0), the footprint grown by gap
    height: float  # how far it reaches from the board's face, gap included
    labels: list[str]  # the components in it


def _matches(item: StepItem, label: str) -> bool:
    return any(part.startswith(label) for part in item.path)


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
        center = bb.center()
        half = abs(Vector(*bb.size).dot(z)) / 2  # half the thickness along z (the box is aligned with the file's axes)
        origin = center + z * half
        plane = Plane(origin, x_dir=spec.x_dir, z_dir=spec.z_dir)
        self.from_file = plane.location.inverse()  # file coordinates -> board frame

        self.board = self.from_file * raw
        self.components = [StepItem(i.path, self.from_file * i.shape) for i in items if i is not boards[0]]
        board_bb = self.board.bounding_box()
        self.thickness = board_bb.size.Z
        if abs(board_bb.max.Z) > 1e-3:
            raise ValueError(f"{spec.name}: the board's top face isn't at z = 0 (z_dir along a file axis?)")
        top = self.board.faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1]
        self.outline = Face(top.outer_wire())
        self.datums = self._datums()

    # %% Datums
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

    # %% Keepout
    def regions(self, gap: float = 0.3, merge: float | None = None) -> list[Region]:
        """The keepout's polygons on both sides (see the module docstring)."""
        merge = self.spec.merge if merge is None else merge
        found = []
        for side in ("top", "bottom"):
            # footprints that stick out of this side, grown by gap: (x0, y0, x1, y1, height, label)
            rects = []
            for c in self.components:
                b = c.shape.bounding_box()
                reach = b.max.Z if side == "top" else -self.thickness - b.min.Z  # beyond the board's face
                if reach > 1e-3:
                    rects.append((b.min.X - gap, b.min.Y - gap, b.max.X + gap, b.max.Y + gap, reach + gap, c.label))
            for cluster in _clusters(rects, merge):
                found.append(self._region(side, cluster, merge))
        return found

    @staticmethod
    def _region(side: str, cluster: list[tuple], merge: float) -> Region:
        """One polygon around the rectangles of a cluster: their union grown by merge/2, then shrunk back.
        With Kind.INTERSECTION the corners stay square: a few straight edges, no arcs."""
        r = merge / 2
        grown = None
        for x0, y0, x1, y1, *_ in cluster:
            rect = Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0 + 2 * r, y1 - y0 + 2 * r)
            grown = rect if grown is None else grown + rect
        faces = grown.faces()
        if len(faces) != 1:
            raise RuntimeError(f"a cluster gave {len(faces)} faces")  # the clustering makes them touch
        try:
            shrunk = offset(faces[0], -r, kind=Kind.INTERSECTION).faces()
            face = shrunk[0] if len(shrunk) == 1 else faces[0]
        except (ValueError, RuntimeError):  # OCCT can't always shrink: the grown face is bigger, still safe
            face = faces[0]
        height = max(c[4] for c in cluster)
        return Region(side, face, height, sorted({c[5] for c in cluster}))

    def keepout(self, gap: float = 0.3, merge: float | None = None) -> Part:
        """The room the board needs: its outline (grown by gap) and the component polygons."""
        t = self.thickness
        slab = Pos(0, 0, -t - gap) * extrude(offset(self.outline, gap, kind=Kind.INTERSECTION), amount=t + 2 * gap)
        blocks = []
        for region in self.regions(gap, merge):
            if region.side == "top":
                blocks.append(extrude(region.face, amount=region.height))
            else:
                blocks.append(Pos(0, 0, -t) * extrude(region.face, amount=region.height, dir=(0, 0, -1)))
        room = slab + blocks if blocks else slab
        return Part(room.clean().wrapped)

    def shape(self) -> Compound:
        """The board with all its components, in the board frame: for the viewer and for checks."""
        return Compound([self.board, *(c.shape for c in self.components)])


def _clusters(rects: list[tuple], merge: float) -> list[list[tuple]]:
    """Groups of rectangles that are closer than `merge` to each other (directly or through others)."""
    parent = list(range(len(rects)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(rects):
        for j in range(i + 1, len(rects)):
            b = rects[j]
            if a[0] - merge < b[2] and b[0] - merge < a[2] and a[1] - merge < b[3] and b[1] - merge < a[3]:
                parent[root(i)] = root(j)
    groups: dict[int, list[tuple]] = {}
    for i, rect in enumerate(rects):
        groups.setdefault(root(i), []).append(rect)
    return list(groups.values())
