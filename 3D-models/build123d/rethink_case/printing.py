"""What the slicer needs besides the case (user, Dec 11): two helper bodies, exported with the case, in its place,
in the same file (user, Dec 14: files of their own were dropped onto the bed, each by itself).

    fuzzy_skin()  a modifier for the case's outside: a band round its outline, FUZZ into the case and 1 out of it,
                  from the bed to 1 over the top; less anything cut into the case within FUZZ of the outside (the
                  rear panel's recess, the slider's slot): fuzzy skin on its walls would spoil a fit. Its own shape
                  LINE bigger, not a box round it (user, Dec 13: fuzzy right up to it, round the rear panel's
                  corners too). With a profile, a skin FUZZ deep under its slopes too (the palm rest, the sides in
                  front of the keyboard; user, Dec 18): their layers' outer walls are the outside as well
    supports()    support enforcers under the parts of ceilings that can't bridge (ceilings()), nowhere else: the
                  slicer's own supports also go under ceilings that bridge, and into the snap fits' sockets. Of a
                  wide one only a BAND along its free edges (user, Dec 15: the bridges print well, the outer wall
                  of the overhang droops; fewer supports to pull out); a narrow one (a long ledge: all within two BANDs of a free edge) whole.
                  Split by level (user, Dec 21: supports over steps in the floor held on to them): each piece hangs
                  under one ceiling and stands over one floor, STEP_GAP or SIDE_GAP to the next, so each support is a block of its own
    printed_bar() a bar or panel as it prints, with its windows (the second filament) and its own support
                  enforcers (BarSpec.supports: under a panel's tongue), one Compound as printed()
    printed()     the case and both helpers as they print: one Compound, exported with parts=SLICER_PARTS

A ceiling is a face that looks down (within 10° of straight down) while the case prints, not on the bed. An edge of
it is held when the face on its other side goes down from it (a wall under it); where that face goes up, the room
beside is higher: nothing to start from at that height. A ceiling bridges when it's held all round (90% of its
edges) and narrow enough (4 x area / perimeter, its width for a rectangle, no more than BRIDGE: the letters of the
logo's groove), or held at two opposite ends (at least half of each) no more than BRIDGE apart. Else what is further
than LEDGE from every edge that holds it needs support (`loose`); nothing: a ledge (a counterbore's ring, a lip).
The snap fits' sockets and the pins on the case are left out (the slicer would block them).

Both stay on or over the bed: a part under it can make the slicer lift the whole object onto the bed.

For a crop (case.crop(), a test print of one place; user, Dec 13): crop=(x0, x1, y0, y1), the crop's box (or (x0, x1,
y0, y1, z0): a slice from z0 up, user Dec 15). The
fuzzy skin is the case's band within that box (the faces the crop cut get it only where the band meets them, at their
ends; None when the crop has none of the outside). The supports are the crop's own: a face the crop cut holds
nothing, so a ceiling it cuts across is held on one side less (a bridge in the case can need support in the crop).
Both stay on or over the crop's bed.

In the slicer (Bambu Studio, OrcaSlicer):
    1. open the 3MF: one object with the parts "case", "fuzzy skin" (a modifier, fuzzy skin on: the outer walls) and
       "supports" (support enforcers). Imported as geometry only, Bambu Studio resets the modifier's settings: turn
       its fuzzy skin on by hand. A STEP has no types: set them by hand
    2. supports on, a manual type (only on the enforcers), style "Snug" (the default, a grid, joins the blocks again)
    3. the preview: the supports stand on the floor under those ceilings; one in a snap fit's socket: paint a blocker
"""

import math
from dataclasses import dataclass, field

from build123d import Align, Axis, Box, Compound, Face, GeomType, Kind, Part, Plane, Pos, Rectangle, Rot, Shape, ShapeList, Side, SlotCenterToCenter, Vector, Wire, extrude, offset

FUZZ = 1.5  # mm: the fuzzy skin's band into the case from its outline (an outer wall is 0.4-0.5; the underside's
# chamfer goes 1.0 in)
BRIDGE = 25.0  # mm: the longest bridge without support (PETG on a Bambu Lab printer manages 25-30)
LEDGE = 2.0  # mm: a flat ledge this wide or less prints without support (its first lines droop a little)
LIP, LIP_LEDGE = 4.0, 0.5  # mm: the case's rear lip over the keyboard (a ceiling over its room with no more than LIP of case
# over it) supported all along, but LIP_LEDGE at the wall behind it (user, Dec 22: beside the battery's hole and in its
# right corner nothing held it: 1.4 to 2.7 deep, but 150 long; in the corner its wall hangs over the hole too)
LINE = 0.5  # mm: the fuzzy skin this far from a cut's walls: their outer wall (a line 0.42-0.45 wide) plain, the rest
# of the outside fuzzy right up to it
BAND = 2.5  # mm: a wide ceiling's support only this far in from its free edges (user, Dec 15: the slicer's supports
# were many and hard to remove; its bridges print well, the overhang's outer wall droops). Narrower loose parts whole
STEP_GAP = 4.6  # mm: between two enforcers over different floors, under one ceiling: OrcaSlicer (support style "snug") joins
# what is closer than about 4 in a layer and grows each 0.3 a side (sliced Dec 21: 1.0, 1.6, 2.4 and 3.2 came out joined at
# the top); a short bridge between two supports. Style "default" (grid) joins these too
SIDE_GAP = 1.7  # mm: between two under ceilings of different heights (never in one layer's contact: about 1.0 as sliced; 1.6 till Dec 22)
SAME_LEVEL = 0.3  # mm: levels closer than this count as one (a layer or so: nothing for a support to hold on to)
SMALL = 3.5  # mm: a support narrower than this is made wider, as far as its ceiling and the other supports let it (user, Dec 23, 2026:
# columns 1.7 wide beside the CB's button were knocked over while printing)
THIN_FLOOR = 0.5  # mm: no support stands on a floor thinner than this (user, Dec 23, 2026: the one layer over the strip under the USB-C
# got no interface and came off with the support); the ceiling there bridges between its neighbours
CRUMB = 3.0  # mm²: what the split leaves smaller than this goes: it hangs from its neighbours
EDGE = 1.6  # mm: the ceiling round a hole of BarSpec.edges supported this far from it, over any floor (user, Dec 29, 2026: the 4.6 between
# two floors' enforcers fell on the hole of the button's plunger, three of its edges hung free)
INTO = 0.5  # mm: the enforcers this far into the case. A slicer cuts each layer at its middle and supports what hangs in
# a layer only where an enforcer is in that same cut: the first layer of a ceiling is cut up to a layer's height over
# it (user, Dec 14: 0.1 left out the level ceilings at 0.2 layers, not at 0.16). More than the thickest layer
SLICER_PARTS = {  # printed()'s and printed_bar()'s bodies -> (type, settings) in Bambu Studio and OrcaSlicer, for
    # cad_tools.export()
    "case": ("normal_part", {}),
    "fuzzy skin": ("modifier_part", {"fuzzy_skin": "external"}),  # the outer walls
    "supports": ("support_enforcer", {}),
    "logo bridges": ("modifier_part", {}),  # the layer over the logo's grooves: its bridge_angle from slicer_parts()
    "part": ("normal_part", {"extruder": "1"}),  # a bar or panel
    "windows": ("normal_part", {"extruder": "2"}),  # its translucent caps: the second filament
    "cap": ("normal_part", {"extruder": "2"}),  # a folding leg's cap printed in TPU: the second filament (legs.py)
}


@dataclass
class Ceiling:
    """A face that looks down while printing (see the module docstring)."""

    face: Face
    height: float  # along the print's up, in K
    size: tuple[float, float]  # its bounding box along X and Y (K)
    held: dict[str, float]  # side "-x", "+x", "-y", "+y" -> how much of it a wall holds (0 to 1)
    kind: str  # "bridge", "ledge" or "support"
    loose: list[Face]  # what needs support: further than LEDGE from every edge that holds it (none: not "support")
    free: list = field(default_factory=list)  # its edges no wall holds: the first layer's outer wall hangs there


def ceilings(case, crop: tuple[float, float, float, float] | None = None) -> list[Ceiling]:
    """The case body's ceilings while it prints (case.up), each with its kind: bridge, ledge or support. crop: the
    ceilings of the crop of this box (case.crop) instead, its own (see the module docstring)."""
    return _ceilings(case, *_body(case, crop))


def _body(case, crop: tuple[float, float, float, float] | None) -> tuple[Part, tuple]:
    """The body the helpers are for (in K): the case's, or the crop of this box; and the planes the crop cut it at,
    (axis, at) pairs (axis 0: x, 1: y)."""
    if not crop:
        return case.body, ()
    x0, x1, y0, y1, *_ = crop  # and z0 for a slice: its cut is the bed
    return case.crop(*crop, printed=False), ((0, x0), (0, x1), (1, y0), (1, y1))


def _cut(face: Face, cuts: tuple) -> bool:
    """Whether the crop made `face`: flat on one of the planes it cut at (_body)."""
    if not cuts:
        return False
    b = face.bounding_box()
    lo, hi = (b.min.X, b.min.Y), (b.max.X, b.max.Y)
    return any(abs(lo[k] - at) < 1e-4 and abs(hi[k] - at) < 1e-4 for k, at in cuts)


def _ceilings(case, body: Part, cuts: tuple) -> list[Ceiling]:
    """ceilings() of `body`, the faces on `cuts` holding nothing."""
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as EdgeFaces

    up = Vector(*case.up).normalized()
    faces_of = EdgeFaces()
    TopExp.MapShapesAndAncestors_s(body.wrapped, TopAbs_EDGE, TopAbs_FACE, faces_of)
    lowest = _lowest(case, body)
    skip = _snap_boxes(case)
    level = -math.cos(math.radians(10.0))
    lip = case.rooms["keyboard"].bounding_box().max.Y + LINE  # the keyboard's room's rear
    found = []
    for f in body.faces():
        if f.geom_type != GeomType.PLANE:
            continue
        n = f.normal_at()
        c = f.center()
        if n.dot(up) > level or c.dot(up) <= lowest + 0.05:  # not looking down, or on the bed
            continue
        if any(all(lo - 0.5 <= v <= hi + 0.5 for v, lo, hi in zip(c, b.min, b.max)) for b in skip):
            continue
        sides = {s: [0.0, 0.0] for s in ("-x", "+x", "-y", "+y")}  # held length, length
        holding, free = [], []  # the edges a wall holds, the others
        for e in f.edges():  # its holes' too
            m, d = e.position_at(0.5), e.tangent_at(0.5).cross(n).normalized()  # across the edge, in the face
            if f.is_inside(m + d * 0.05, 1e-4):
                d = -d  # that was into the face: outwards is the other way
            side = ("+x" if d.X > 0 else "-x") if abs(d.X) >= abs(d.Y) else ("+y" if d.Y > 0 else "-y")
            others = [Face(TopoDS.Face(g)) for g in faces_of.FindFromKey(e.wrapped) if not g.IsSame(f.wrapped)]
            others = [g for g in others if not _cut(g, cuts)]  # the crop's cut: the case goes on there, up from the edge
            held = any(_goes_down(g, e, m, up) for g in others)  # a wall under the edge
            sides[side][1] += e.length
            sides[side][0] += e.length if held else 0.0
            holding += [e] if held else []
            free += [] if held else [e]
        held = {s: (a / t if t > 0 else 0.0) for s, (a, t) in sides.items()}
        b = f.bounding_box()
        sx, sy = b.size.X, b.size.Y
        around = sum(t for _, t in sides.values())
        loose = []
        if sum(e.length for e in holding) >= 0.9 * around and 4.0 * f.area / around <= BRIDGE:
            kind = "bridge"  # held all round, narrow
        elif (held["-x"] >= 0.5 and held["+x"] >= 0.5 and sx <= BRIDGE) or (held["-y"] >= 0.5 and held["+y"] >= 0.5 and sy <= BRIDGE):
            kind = "bridge"  # held at two opposite ends
        else:
            over_keyboard = b.max.Y <= lip and b.min.Y > -LIP and case.top - c.dot(up) <= LIP
            loose = _loose(f, holding, LIP_LEDGE if over_keyboard else LEDGE)
            kind = "support" if loose else "ledge"
        found.append(Ceiling(f, c.dot(up), (sx, sy), held, kind, loose, free))
    return sorted(found, key=lambda c: -c.face.area)


def _goes_down(g: Face, e, m: Vector, up: Vector) -> bool:
    """Whether face g goes down from edge e at its middle m: a point 0.02 into g, square to the edge, lower than m.
    Near the edge, not g's center (Dec 15: a recess's face from under a ceiling to over it, holes in it, has its
    center under the edge but goes up from it)."""
    t, n = e.tangent_at(0.5), g.normal_at(m)
    w = t.cross(n)
    if w.length > 1e-9:
        w = w.normalized()
        for q in (m + w * 0.02, m - w * 0.02):
            if g.distance_to(q) < 1e-3:  # on g (a round of r 0.25: 0.0008 off its tangent)
                return q.dot(up) < m.dot(up) - 1e-4
    return g.center().dot(up) < m.dot(up) - 1e-3  # neither side on g (a curved face): its center


def _strips(edges: list, width: float, plane: Plane) -> list[Face]:
    """Everything within `width` of each edge, in `plane`'s local coordinates: a face per edge."""
    bands = []
    for e in edges:
        e = plane.to_local_coords(e)
        try:
            if e.is_closed:  # a circle: the ring along it
                disc = Face(Wire([e]))
                inner = offset(disc, -width, kind=Kind.ARC) if disc.area > math.pi * width**2 + 1e-3 else None
                band = offset(disc, width, kind=Kind.ARC) - inner if inner is not None else offset(disc, width, kind=Kind.ARC)
            elif e.geom_type == GeomType.LINE:  # a slot round it (offset_2d picks a plane of its own for a line,
                a, b = e.position_at(0), e.position_at(1)  # some at right angles to the face: they took nothing away)
                turn = math.degrees(math.atan2(b.Y - a.Y, b.X - a.X))
                band = Pos((a.X + b.X) / 2, (a.Y + b.Y) / 2) * SlotCenterToCenter(e.length, 2 * width, rotation=turn)
            else:  # an arc: its plane is the face's
                band = Face(Wire([e]).offset_2d(width, kind=Kind.ARC, side=Side.BOTH))
        except Exception:  # an edge that won't offset: its bounding box, grown (more than less)
            bb = e.bounding_box()
            band = Pos(bb.center().X, bb.center().Y) * Rectangle(bb.size.X + 2 * width, bb.size.Y + 2 * width)
        bands.append(band)
    return bands


def _loose(face: Face, holding: list, ledge: float) -> list[Face]:
    """What of the face is further than `ledge` from every edge in `holding`, without slivers (narrower than 0.5)
    and crumbs (less than 5 mm2: a little droop there is better than a support to pull out)."""
    plane = Plane(face)
    flat = plane.to_local_coords(face)
    bands = _strips(holding, ledge, plane)
    rest = flat - bands if bands else flat
    pieces = [p for p in (rest.faces() if rest is not None else []) if p.area >= 5.0 and 2.0 * p.area / sum(e.length for e in p.edges()) >= 0.5]
    return [plane.from_local_coords(p) for p in pieces]


def _within(piece: Face, strips: list, plane: Plane) -> list[Face] | None:
    """What of `piece` (in K) lies in the strips (in `plane`'s local frame), in K; None if nothing."""
    if not strips:
        return None
    inside = plane.to_local_coords(piece) & (strips[0] + strips[1:] if len(strips) > 1 else strips[0])
    faces = [f for f in (inside.faces() if inside is not None else []) if f.area >= 1e-3]
    return [plane.from_local_coords(f) for f in faces] or None


def _wide(piece: Face, c: "Ceiling") -> bool:
    """More of it than 1 mm2 further than two BANDs from the ceiling's free edges (Dec 15: by where the free edges
    are, not by the piece's shape: a crop cuts a long narrow ledge short, it stays narrow)."""
    plane = Plane(c.face)
    near = _within(piece, _strips(c.free, 2.0 * BAND, plane), plane) if c.free else None
    return piece.area - sum(f.area for f in near or []) > 1.0


def _banded(c: Ceiling) -> list[Face]:
    """What of a ceiling to support (user, Dec 15): of a wide loose piece only a BAND along the ceiling's free edges
    (the first layer's outer wall hangs in the air there and droops; the slicer bridges the rest); a narrow one (a
    long ledge, the keyboard's edge: all of it within two BANDs of a free edge) whole, as one with no free edge."""
    found = []
    plane = Plane(c.face)
    strips = _strips(c.free, BAND, plane) if c.free else []
    for piece in c.loose:
        if not strips or not _wide(piece, c):
            found.append(piece)
            continue
        found += [f for f in _within(piece, strips, plane) or [] if f.area >= 1.0]
    return found


def _by_level(pieces: list[Face], body: Part, up: Vector, whole: list[Face] | None = None) -> list[Face]:
    """The pieces to support split by level (user, Dec 21): where the floor under one changes by more than SAME_LEVEL, or
    a piece at another height is beside it, half of STEP_GAP (SIDE_GAP) off each side. Only when the case prints lying
    flat (its floors level) and for level pieces, or nearly (the rear lip's, 5° over 5 mm: made level at its middle
    height, INTO takes up the rest; user, Dec 22: its support went over every step in one block); the others stay.
    whole: the ceiling each piece is part of. What comes out narrower than SMALL grows over its ceiling (_widened); what
    stands on a floor thinner than THIN_FLOOR goes."""
    ceiling = {}
    if up.Z > 1 - 1e-6:
        leveled = [_leveled(p) for p in pieces]
        ceiling = {id(p): c for p, c in zip(leveled, whole or ())}
        pieces = leveled
    level = [p for p in pieces if up.Z > 1 - 1e-6 and p.normal_at().Z < -1 + 1e-6]
    if not level:
        return pieces
    bed = body.bounding_box().min.Z
    parts: list[tuple[float, float, Shape]] = []  # (the piece's height, the floor's, a slab z 0..1 of what is over that floor)
    under = []  # for each: its ceiling, None: unknown
    for piece in level:
        z = piece.center().Z
        slab = extrude(Pos(0, 0, -z) * piece, amount=1.0, dir=(0, 0, 1))
        for floor, area in _floors(piece, z, body, bed):
            over = (slab & area).solids() if area is not None else [slab]
            over = [s for s in over if s.volume > 1e-3 and not _thin(s, floor, body, bed)]
            parts += [(z, floor, s) for s in over]
            under += [ceiling.get(id(piece))] * len(over)
    cut = []  # [index in parts, slab]
    boxes, grown = [part.bounding_box() for _, _, part in parts], {}
    for k, (z, floor, part) in enumerate(parts):
        a, off = boxes[k], []
        for n, (z2, floor2, other) in enumerate(parts):
            gap = SIDE_GAP if abs(z - z2) > SAME_LEVEL else STEP_GAP if abs(floor - floor2) > SAME_LEVEL else 0.0
            if n == k or not gap or not _meet(a, boxes[n], gap / 2):
                continue
            if (n, gap) not in grown:
                grown[n, gap] = [(tool, tool.bounding_box()) for tool in _fattened(other, gap / 2)]
            off += [(tool, b) for tool, b in grown[n, gap] if _meet(a, b)]
        left = [part]  # one tool after the other: all at once (20 to 30 that overlap) took OCCT 10 times as long
        for tool, b in off:
            left = [s for part in left for s in ((part - tool).solids() if _meet(part.bounding_box(), b) else [part])]
        cut += [[k, s] for s in left]
    found = []
    for one in cut:  # one after the other: each keeps away from those widened before it
        z, floor, _ = parts[one[0]]
        others = []
        for n, s in cut:
            z2, floor2, _ = parts[n]
            gap = SIDE_GAP if abs(z - z2) > SAME_LEVEL else STEP_GAP if abs(floor - floor2) > SAME_LEVEL else 0.0
            if gap and s is not one[1]:
                others.append((s, gap))
        one[1] = _widened(one[1], z, floor, under[one[0]], others, body, bed)
    for k, s in cut:
        found += [Pos(0, 0, parts[k][0]) * f for f in s.faces() if f.normal_at().Z < -0.99 and f.area >= CRUMB]
    return found + [p for p in pieces if not any(p is q for q in level)]


def _thin(slab: Shape, floor: float, body: Part, bed: float) -> bool:
    """Whether more than a fifth of the floor under `slab` (z 0..1; the floor at `floor`) is thinner than THIN_FLOOR."""
    if floor <= bed + THIN_FLOOR:
        return False
    under = Pos(0, 0, floor - THIN_FLOOR) * slab & Pos(0, 0, floor - THIN_FLOOR / 2) * Box(2000.0, 2000.0, THIN_FLOOR)
    solid = under & body
    return under.volume - (solid.volume if solid is not None else 0.0) > 0.2 * under.volume


def _widened(slab: Shape, z: float, floor: float, ceiling: Face | None, others: list, body: Part, bed: float) -> Shape:
    """A support narrower than SMALL (seen from above, a slab z 0..1) grown to it: over its own ceiling and floor only (not
    into a wall), at least their gap away from the `others` (slab, gap). As it was where that gives nothing more."""
    b = slab.bounding_box()
    if ceiling is None or min(b.size.X, b.size.Y) > SMALL - 0.05:
        return slab
    gx, gy = max(SMALL - b.size.X, 0.0), max(SMALL - b.size.Y, 0.0)
    want = Pos(b.center().X, b.center().Y, 0.5) * Box(b.size.X + 2 * gx, b.size.Y + 2 * gy, 1.0)
    flat = _leveled(ceiling)
    grown = want & extrude(Pos(0, 0, -flat.center().Z) * flat, amount=1.0, dir=(0, 0, 1))
    if grown is None or not grown.solids():
        return slab
    faces = [f for f in grown.faces() if f.normal_at().Z < -0.99]
    kept = []
    for face in faces:
        for level, area in _floors(Pos(0, 0, z) * face, z, body, bed):
            if abs(level - floor) <= SAME_LEVEL:
                one = extrude(face, amount=1.0, dir=(0, 0, 1))
                kept.append(one & area if area is not None else one)
    pieces = [s for k in kept if k is not None for s in k.solids()]
    for other, gap in others:  # they don't give way
        if _meet(want.bounding_box(), other.bounding_box(), gap):
            for tool in _fattened(other, gap):
                pieces = [s for p in pieces for s in (p - tool).solids()]
    pieces = [p for p in pieces if (c := p & slab) is not None and c.volume > 0.5 * slab.volume and not _thin(p, floor, body, bed)]
    best = max(pieces, key=lambda p: p.volume, default=None)
    return best if best is not None and best.volume > slab.volume else slab


def _leveled(piece: Face) -> Face:
    """A plane piece that isn't quite level (no more than INTO from its middle height up or down), as seen from above, at
    its middle height; any other as it is."""
    b = piece.bounding_box()
    if piece.normal_at().Z > -0.98 or not 1e-4 < b.size.Z < INTO + 0.3:
        return piece
    column = extrude(piece, amount=4.0, dir=(0, 0, -1)) + extrude(piece, amount=4.0, dir=(0, 0, 1))
    cut = column & (Pos(0, 0, b.center().Z) * Box(1000.0, 1000.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return max((f for f in cut.faces() if f.normal_at().Z < -1 + 1e-9), key=lambda f: f.area)


def _meet(a, b, by: float = 0.0) -> bool:
    """Two bounding boxes overlap seen from above, or are closer than `by`."""
    return b.min.X < a.max.X + by and b.max.X > a.min.X - by and b.min.Y < a.max.Y + by and b.max.Y > a.min.Y - by


def _fattened(slab: Shape, by: float) -> list[Shape]:
    """A slab (z 0..1) and all within `by` of it seen from above, a bit higher and lower: its underside and a strip
    along each of its edges (a line's a box: square ends)."""
    found = []
    for bottom in (f for f in slab.faces() if f.normal_at().Z < -0.99):
        flat = [bottom]
        for e in bottom.edges():
            if e.geom_type == GeomType.LINE:
                a, m = e.position_at(0), e.position_at(0.5)
                found.append(Pos(m.X, m.Y, 0.5) * Rot(0, 0, math.degrees(math.atan2(m.Y - a.Y, m.X - a.X))) * Box(e.length + 2 * by, 2 * by, 2.0))
            else:
                flat += _strips([e], by, Plane.XY)
        found += [extrude(Pos(0, 0, -0.5 - f.center().Z) * f, amount=2.0, dir=(0, 0, 1)) for f in flat]
    return found


def _floors(piece: Face, z: float, body: Part, bed: float) -> list[tuple[float, Part | None]]:
    """What a support under the piece (level, at z) stands on: (height, that floor's area as a slab z -1..2), the level
    floors that differ by no more than SAME_LEVEL as one. [(height, None)]: one floor under all of it. Where the floor
    slopes (a chamfer) or is round it belongs to the lowest."""
    column = extrude(piece, amount=z - bed + 1.0, dir=(0, 0, -1)) - body
    column = next((s for s in ShapeList(column.solids()).sort_by(Axis.Z, reverse=True) if s.bounding_box().max.Z > z - 1e-3), None)
    if column is None:
        return [(bed, None)]
    floors = sorted(((f.center().Z, f) for f in column.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -1 + 1e-6 and f.area > 0.05), key=lambda p: -p[0])
    groups: list[list[tuple[float, Face]]] = []  # from the highest down
    for height, f in floors:
        if groups and groups[-1][-1][0] - height <= SAME_LEVEL:
            groups[-1].append((height, f))
        else:
            groups.append([(height, f)])
    if len(groups) < 2:
        return [(max(floors[0][0], bed) if floors else bed, None)]
    found, higher = [], None
    for k, group in enumerate(groups):
        area = [extrude(Pos(0, 0, -1.0 - h) * f, amount=3.0, dir=(0, 0, 1)) for h, f in group]
        area = area[0] + area[1:] if len(area) > 1 else area[0]
        if k == len(groups) - 1:  # the lowest: all the rest
            b = piece.bounding_box()
            area = Pos(b.center().X, b.center().Y, 0.5) * Box(b.size.X + 1, b.size.Y + 1, 3.0)
        seen = area - higher if higher else area  # not what lies under a higher floor
        if seen.solids():
            found.append((group[0][0], seen))
        higher = area if higher is None else higher + area
    return found


def supports(case, crop: tuple[float, float, float, float] | None = None, band: bool = True) -> Part | None:
    """Support enforcers (in K): under what needs support of each ceiling (its `loose` part; band: only a BAND of it
    along the ceiling's free edges where it's wide, _banded), a slab from 1 under it to INTO the case. None: nothing
    needs support. crop: for the crop of this box (case.crop), its own ceilings (see the module docstring)."""
    body, cuts = _body(case, crop)
    up = Vector(*case.up).normalized()
    found = _ceilings(case, body, cuts)
    owned = [(p, c.face) for c in found for p in (_banded(c) if band else c.loose)]
    pieces = _by_level([p for p, _ in owned], body, up, [c for _, c in owned])
    slabs = [Pos(*(up * INTO)) * extrude(p, amount=1.0 + INTO, dir=tuple(-up)) for p in pieces]
    slabs += _round_holes(case, found, up)
    if not slabs:
        return None
    joined = slabs[0] + slabs[1:] if len(slabs) > 1 else slabs[0]
    return Part((joined & _over_bed(case, body)).clean().wrapped)


def _round_holes(case, found: list[Ceiling], up: Vector) -> list[Part]:
    """The enforcers round the holes whose edges have to print clean (BarSpec.edges): each hole's ceiling, EDGE round it."""
    from rethink_case.case import _solid

    slabs = []
    for hole in (_solid(h) for bar in case.spec.bars for h in bar.edges):
        b = hole.bounding_box()
        near = Pos(b.center().X, b.center().Y, 0) * Box(b.size.X + 2 * EDGE, b.size.Y + 2 * EDGE, 200.0)
        for c in found:
            if _meet(c.face.bounding_box(), near.bounding_box()) and b.min.Z - INTO < c.face.center().Z < b.max.Z:
                around = Pos(*(up * INTO)) * extrude(c.face, amount=1.0 + INTO, dir=tuple(-up)) & near
                slabs += [s for s in around.solids() if s.volume > 0.1] if around is not None else []
    return slabs


def fuzzy_skin(case, depth: float = FUZZ, crop: tuple[float, float, float, float] | None = None) -> Part | None:
    """A modifier for fuzzy skin on the case's outside (in K): see the module docstring. crop: for the crop of this
    box (case.crop), what's in the box (None: the crop has none of the outside)."""
    from rethink_case.case import _solid

    o = case.outline
    ring = offset(o, 1.0, kind=Kind.ARC) - offset(o, -depth, kind=Kind.ARC)
    x0, x1, y0, y1 = case.extent
    low = min(case.bottom_z(x, y) for x in (x0, x1) for y in (y0, y1)) - 1.0
    band = Pos(0, 0, low) * extrude(ring, amount=case.top + 1.0 - low, dir=(0, 0, 1))
    skin = _skin(case, depth)
    band = Part((band + skin).clean().wrapped) if skin is not None else band
    whole = band  # what comes near the outside is found on the whole band: a room just outside the crop's box keeps
    # its LINE clear in it too (Dec 16: the rear tongue's slot just under the CB ceiling crop's bottom)
    # and `behind` it, LINE deeper: a room that stops short of the band still has its own wall's line in it (user,
    # Dec 22: the battery's hole, 1.65 from the rear face, came out fuzzy inside). Apart from `whole`: where _grown
    # falls back to a box there, it doesn't reach the outside
    behind = offset(o, -depth, kind=Kind.ARC) - offset(o, -depth - LINE, kind=Kind.ARC)
    behind = Pos(0, 0, low) * extrude(behind, amount=case.top + 1.0 - low, dir=(0, 0, 1))
    if crop:
        band = band & case.crop_box(*crop)
        if band is None or band.volume < 1e-3:
            return None
        band = band & _over_bed(case, _body(case, crop)[0])
    else:
        band = band & _over_bed(case)
    cuts = [*case.rooms.values(), *case.bar_pockets.values(), *case.screw_holes]
    cuts += [_solid(p) for bar in case.spec.bars for p in (*bar.pry, *bar.room)]
    cuts += [_solid(c) for _, c in case.spec.cuts]
    cuts += list(case.legs_negatives.values()) if case.spec.legs else []
    near = []
    for cut in cuts:  # whatever comes within `depth` of the outside: what of it does, LINE bigger
        hit = cut & whole
        if hit is not None and hit.volume > 1e-3:
            near.append(_grown(hit, LINE))
        hit = cut & behind
        if hit is not None and hit.volume > 1e-3:
            near += [_grown(Part(s.wrapped), LINE) for s in hit.solids()]  # each on its own: _grown's box stays small
    return Part((band - near).clean().wrapped) if near else Part(band.wrapped)


def _skin(case, depth: float) -> Part | None:
    """The fuzzy skin under the profile's slopes (the palm rest, the sides in front of the keyboard; user, Dec 18): the
    case `depth` under them, straight down, in front of the opening's front edge (LINE short of it and of the steps
    between its stretches), less the rooms (the tabs' under the palm rest's edge). Their layers' outer walls are the
    outside too, as far back as the slopes start (30 at the keys): the band round the outline holds only its first
    1.5. None without a profile."""
    from rethink_case.case import _union

    p = case.spec.profile
    if p is None:
        return None
    x0, x1, y0, _ = case.extent
    out = max(-x0, x1) + 3.0
    cuts = p.negatives(case.top, y0, out)
    lowered = _union([Pos(0, 0, -depth) * c for c in cuts])
    fronts, n = [], len(p.starts)
    for i, (a, b, y) in enumerate(p.starts):  # in front of each stretch; LINE from a step's wall on its side
        if i > 0:
            a = a - LINE if p.starts[i - 1][2] > y else a + LINE
        if i < n - 1:
            b = b - LINE if p.starts[i + 1][2] < y else b + LINE
        a, b = (-out if i == 0 else a), (out if i == n - 1 else b)
        fronts.append(Pos((a + b) / 2, (y0 - 5.0 + y - LINE) / 2, 0) * Box(b - a, y - LINE - y0 + 5.0, 200.0))
    skin = (lowered - cuts - list(case.rooms.values())) & _union(fronts)
    return Part(skin.clean().wrapped) if skin is not None and skin.volume > 1e-3 else None


def logo_bridges(case, crop: tuple[float, float, float, float] | None = None) -> Part | None:
    """A modifier over the logo's grooves (in K), just the layers they are bridged in: the slicer bridges them at
    Logo.bridge_angle() instead of an angle of its own (user, Dec 23, 2026: some came out very long). None: no logo, or not
    on the bed, or a crop's (its own angle does there)."""
    cut = case.logo_cut
    if cut is None or crop or Vector(*case.up).normalized().Z < 1 - 1e-6 or case.bottom.z_dir.Z < 1 - 1e-6:
        return None
    b, depth = cut.bounding_box(), case.spec.logo.depth
    z = case.bottom_z(case.spec.logo.x, case.spec.logo.y) + depth
    # from just under the grooves' ceiling: over the bed at any depth
    return Pos(b.center().X, b.center().Y, z - 0.05) * Box(b.size.X + 2.0, b.size.Y + 2.0, 0.35, align=(Align.CENTER, Align.CENTER, Align.MIN))


def slicer_parts(case) -> dict:
    """SLICER_PARTS for this case: with its logo's bridge angle."""
    if case.spec.logo is None:
        return SLICER_PARTS
    angle = case.spec.logo.bridge_angle(tuple(-case.bottom.z_dir))
    return SLICER_PARTS | {"logo bridges": ("modifier_part", {"bridge_angle": f"{angle:.0f}"})}


def printed(case, label: str = "case", crop: tuple[float, float, float, float] | None = None) -> Compound:
    """The case (or the crop of this box) as it prints, turned and on the bed, with its helpers in their places. Its
    children: "case", "fuzzy skin" and "supports" (the helpers it has). `label`: the object's name in the slicer."""
    from rethink_case.frames import bed_location

    body, _ = _body(case, crop)
    place = bed_location(body, case.frames.kb_to_print)  # the helpers go with the body: the same move
    bodies = []
    for name, shape in {"case": body, "fuzzy skin": fuzzy_skin(case, crop=crop), "supports": supports(case, crop=crop), "logo bridges": logo_bridges(case, crop=crop)}.items():
        if shape is not None:
            shape = place * shape  # a copy: the label isn't the case's
            shape.label = name
            bodies.append(shape)
    return Compound(label=label, children=bodies)


def printed_bar(case, key: str, label: str) -> Compound:
    """A bar or panel as it prints (case.bar_place), with its windows (a second filament) and its support enforcers
    (BarSpec.supports) in their places: one Compound, its children "part", "windows", "supports" (those it has),
    exported with parts=SLICER_PARTS as one object (user, Dec 15: the windows placed by hand before)."""
    bar = next(b for b in case.spec.bars if b.key == key)
    place = case.bar_place(key)
    from rethink_case.case import _solid, _union

    enforcers = _union([_solid(s) for s in bar.supports]) if bar.supports else None
    bodies = []
    for name, shape in {"part": case.bars[key], "windows": case.windows.get(key), "supports": enforcers}.items():
        if shape is not None:
            shape = place * shape
            shape.label = name
            bodies.append(shape)
    return Compound(label=label, children=bodies)


def _grown(shape: Part, by: float) -> Part:
    """`shape` `by` bigger all round, its edges sharp (OCCT's offset); where that fails, its bounding box `by` bigger
    (more of the outside plain, never less)."""
    from OCP.BRepCheck import BRepCheck_Analyzer

    try:
        grown = offset(shape, by, kind=Kind.INTERSECTION)
        if BRepCheck_Analyzer(grown.wrapped).IsValid() and grown.volume > shape.volume:
            return Part(grown.wrapped)
    except Exception:  # noqa: BLE001 (OCCT's offset raises several kinds)
        pass
    b = shape.bounding_box()
    return Part((Pos(b.center()) * Box(b.size.X + 2 * by, b.size.Y + 2 * by, b.size.Z + 2 * by)).wrapped)


def _lowest(case, body: Part | None = None) -> float:
    """The bed's height along case.up (in K): the case's lowest vertex (or body's: a crop's)."""
    up = Vector(*case.up).normalized()
    return min(Vector(v.X, v.Y, v.Z).dot(up) for v in (case.body if body is None else body).vertices())


def _over_bed(case, body: Part | None = None) -> Part:
    """A big box standing on the bed (in K): whatever is in it is on or over the bed (body's: a crop's)."""
    up = Vector(*case.up).normalized()
    bed = Plane(origin=tuple(up * _lowest(case, body)), z_dir=tuple(up))
    return bed.location * Box(2000.0, 2000.0, 1000.0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _snap_boxes(case) -> list:
    """The bounding boxes of the snap fits' sockets in the case and of the pins on it (in K)."""
    from snapshroom import SnapSocket

    from rethink_case.case import socket_params

    specs = {bar.key: bar for bar in case.spec.bars}
    boxes = []
    for key, snaps in case.snaps.items():
        if specs[key].socket == "case":
            boxes += [(place * SnapSocket(socket_params(size, beta), beta).block()).bounding_box() for (place, beta), size in zip(snaps, case.snap_sizes[key])]
        else:
            boxes += [pin.bounding_box() for pin in case.snap_pins[key]]
    return boxes
