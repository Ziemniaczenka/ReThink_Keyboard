"""What the slicer needs besides the case (user, Dec 11): two helper bodies, exported with the case, in its place.

    fuzzy_skin()  a modifier for the case's outside: a band round its outline, FUZZ into the case and 1 out of it,
                  from the bed to 1 over the top; less round anything cut into the case within FUZZ of the outside
                  (the rear panel's recess, the slider's slot): fuzzy skin there would spoil a fit
    supports()    support enforcers under the parts of ceilings that can't bridge (ceilings()), nowhere else: the
                  slicer's own supports also go under ceilings that bridge, and into the snap fits' sockets

A ceiling is a face that looks down (within 10° of straight down) while the case prints, not on the bed. An edge of
it is held when the face on its other side goes down from it (a wall under it); where that face goes up, the room
beside is higher: nothing to start from at that height. A ceiling bridges when it's held all round (90% of its
edges) and narrow enough (4 x area / perimeter, its width for a rectangle, no more than BRIDGE: the letters of the
logo's groove), or held at two opposite ends (at least half of each) no more than BRIDGE apart. Else what is further
than LEDGE from every edge that holds it needs support (`loose`); nothing: a ledge (a counterbore's ring, a lip).
The snap fits' sockets and the pins on the case are left out (the slicer would block them).

Both stay on or over the bed: a part under it can make the slicer lift the whole object onto the bed.

For a crop (case.crop(), a test print of one place; user, Dec 13): crop=(x0, x1, y0, y1), the crop's box. The
fuzzy skin is the case's band within that box (the faces the crop cut get it only where the band meets them, at their
ends; None when the crop has none of the outside). The supports are the crop's own: a face the crop cut holds
nothing, so a ceiling it cuts across is held on one side less (a bridge in the case can need support in the crop).
Both stay on or over the crop's bed.

In the slicer (Bambu Studio, OrcaSlicer):
    1. import the case and both files at once, as one object with several parts (they're placed with the case)
    2. the fuzzy skin part: its type a modifier, fuzzy skin on in its settings (the outer walls)
    3. the supports part: its type a support enforcer; supports on, a manual type (only on the enforcers)
    4. the preview: the supports stand on the floor under those ceilings; one in a snap fit's socket: paint a blocker
"""

import math
from dataclasses import dataclass

from build123d import Align, Box, Face, GeomType, Kind, Part, Plane, Pos, Rectangle, Side, SlotCenterToCenter, Vector, Wire, extrude, offset

FUZZ = 1.5  # mm: the fuzzy skin's band into the case from its outline (an outer wall is 0.4-0.5; the underside's
# chamfer goes 1.0 in)
BRIDGE = 25.0  # mm: the longest bridge without support (PETG on a Bambu Lab printer manages 25-30)
LEDGE = 2.0  # mm: a flat ledge this wide or less prints without support (its first lines droop a little)


@dataclass
class Ceiling:
    """A face that looks down while printing (see the module docstring)."""

    face: Face
    height: float  # along the print's up, in K
    size: tuple[float, float]  # its bounding box along X and Y (K)
    held: dict[str, float]  # side "-x", "+x", "-y", "+y" -> how much of it a wall holds (0 to 1)
    kind: str  # "bridge", "ledge" or "support"
    loose: list[Face]  # what needs support: further than LEDGE from every edge that holds it (none: not "support")


def ceilings(case, crop: tuple[float, float, float, float] | None = None) -> list[Ceiling]:
    """The case body's ceilings while it prints (case.up), each with its kind: bridge, ledge or support. crop: the
    ceilings of the crop of this box (case.crop) instead, its own (see the module docstring)."""
    return _ceilings(case, *_body(case, crop))


def _body(case, crop: tuple[float, float, float, float] | None) -> tuple[Part, tuple]:
    """The body the helpers are for (in K): the case's, or the crop of this box; and the planes the crop cut it at,
    (axis, at) pairs (axis 0: x, 1: y)."""
    if not crop:
        return case.body, ()
    x0, x1, y0, y1 = crop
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
        holding = []  # the edges a wall holds
        for e in f.edges():  # its holes' too
            m, d = e.position_at(0.5), e.tangent_at(0.5).cross(n).normalized()  # across the edge, in the face
            if f.is_inside(m + d * 0.05, 1e-4):
                d = -d  # that was into the face: outwards is the other way
            side = ("+x" if d.X > 0 else "-x") if abs(d.X) >= abs(d.Y) else ("+y" if d.Y > 0 else "-y")
            others = [Face(TopoDS.Face(g)) for g in faces_of.FindFromKey(e.wrapped) if not g.IsSame(f.wrapped)]
            others = [g for g in others if not _cut(g, cuts)]  # the crop's cut: the case goes on there, up from the edge
            held = any(g.center().dot(up) < m.dot(up) - 1e-3 for g in others)  # it goes down: a wall under the edge
            sides[side][1] += e.length
            sides[side][0] += e.length if held else 0.0
            holding += [e] if held else []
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
            loose = _loose(f, holding, LEDGE)
            kind = "support" if loose else "ledge"
        found.append(Ceiling(f, c.dot(up), (sx, sy), held, kind, loose))
    return sorted(found, key=lambda c: -c.face.area)


def _loose(face: Face, holding: list, ledge: float) -> list[Face]:
    """What of the face is further than `ledge` from every edge in `holding`, without slivers (narrower than 0.5)
    and crumbs (less than 5 mm2: a little droop there is better than a support to pull out)."""
    plane = Plane(face)
    flat = plane.to_local_coords(face)
    bands = []
    for e in holding:
        e = plane.to_local_coords(e)
        try:
            if e.is_closed:  # a circle: the ring along it
                disc = Face(Wire([e]))
                inner = offset(disc, -ledge, kind=Kind.ARC) if disc.area > math.pi * ledge**2 + 1e-3 else None
                band = offset(disc, ledge, kind=Kind.ARC) - inner if inner is not None else offset(disc, ledge, kind=Kind.ARC)
            elif e.geom_type == GeomType.LINE:  # a slot round it (offset_2d picks a plane of its own for a line,
                a, b = e.position_at(0), e.position_at(1)  # some at right angles to the face: they took nothing away)
                turn = math.degrees(math.atan2(b.Y - a.Y, b.X - a.X))
                band = Pos((a.X + b.X) / 2, (a.Y + b.Y) / 2) * SlotCenterToCenter(e.length, 2 * ledge, rotation=turn)
            else:  # an arc: its plane is the face's
                band = Face(Wire([e]).offset_2d(ledge, kind=Kind.ARC, side=Side.BOTH))
        except Exception:  # an edge that won't offset: its bounding box, grown (more held than less)
            bb = e.bounding_box()
            band = Pos(bb.center().X, bb.center().Y) * Rectangle(bb.size.X + 2 * ledge, bb.size.Y + 2 * ledge)
        bands.append(band)
    rest = flat - bands if bands else flat
    pieces = [p for p in (rest.faces() if rest is not None else []) if p.area >= 5.0 and 2.0 * p.area / sum(e.length for e in p.edges()) >= 0.5]
    return [plane.from_local_coords(p) for p in pieces]


def supports(case, crop: tuple[float, float, float, float] | None = None) -> Part | None:
    """Support enforcers (in K): under what needs support of each ceiling (its `loose` part), a slab from 1 under
    it to 0.1 into the case (the slicer supports the ceiling inside it). None: nothing needs support. crop: for the
    crop of this box (case.crop), its own ceilings (see the module docstring)."""
    body, cuts = _body(case, crop)
    up = Vector(*case.up).normalized()
    slabs = [Pos(*(up * 0.1)) * extrude(p, amount=1.1, dir=tuple(-up)) for c in _ceilings(case, body, cuts) for p in c.loose]
    if not slabs:
        return None
    joined = slabs[0] + slabs[1:] if len(slabs) > 1 else slabs[0]
    return Part((joined & _over_bed(case, body)).clean().wrapped)


def fuzzy_skin(case, depth: float = FUZZ, crop: tuple[float, float, float, float] | None = None) -> Part | None:
    """A modifier for fuzzy skin on the case's outside (in K): see the module docstring. crop: for the crop of this
    box (case.crop), what's in the box (None: the crop has none of the outside)."""
    from rethink_case.case import _solid

    o = case.outline
    ring = offset(o, 1.0, kind=Kind.ARC) - offset(o, -depth, kind=Kind.ARC)
    x0, x1, y0, y1 = case.extent
    low = min(case.bottom_z(x, y) for x in (x0, x1) for y in (y0, y1)) - 1.0
    band = Pos(0, 0, low) * extrude(ring, amount=case.top + 1.0 - low, dir=(0, 0, 1))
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
    cuts += list(case.feet_negatives) if case.spec.feet else []
    near = []
    for cut in cuts:  # whatever comes within `depth` of the outside: a box round where it does, 0.5 bigger
        hit = cut & band
        if hit is not None and hit.volume > 1e-3:
            b = hit.bounding_box()
            near.append(Pos(b.center()) * Box(b.size.X + 1.0, b.size.Y + 1.0, b.size.Z + 1.0))
    return Part((band - near).clean().wrapped) if near else Part(band.wrapped)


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
    from snapfit import SnapSocket

    specs = {bar.key: bar for bar in case.spec.bars}
    boxes = []
    for key, snaps in case.snaps.items():
        if specs[key].socket == "case":
            boxes += [(place * SnapSocket(size, beta).block()).bounding_box() for (place, beta), size in zip(snaps, case.snap_sizes[key])]
        else:
            boxes += [pin.bounding_box() for pin in case.snap_pins[key]]
    return boxes
