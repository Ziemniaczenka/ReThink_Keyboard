"""Rounds for the case's convex vertical corners inside, only where one comes out clean (user, Dec 23, 2026, for the E480;
the rounds before, Case.rounded's walls.round and walls.rim, made odd shapes where they met and small faces: off since).

A corner between two flat walls gets the first of `radii` for which all of this holds, else it stays sharp:
    behind it   solid case where the round takes away, over the corner's whole height
    beside it   both walls go on, free, MARGIN past where the round ends: it meets no other corner or step; where a wall's other
                end is a convex corner too, each round at most half of it: two never meet
    its ends    each in the open, or on a floor (a ceiling) the corner stands on: no lone ledge, nothing under THIN left
So a round is one face from one end to the other. The level edges (a floor that drops down a wall) stay sharp: in 0.2 layers
they'd print as stairs, and they are where OCCT and the rounds before failed (case_design.md, "Rounds")."""

import math

from build123d import Box, Cylinder, Face, GeomType, Part, Pos, Shape, Vector, Wire, extrude

LOWEST = 1.0  # mm: a corner lower than this stays sharp (5 layers)
MARGIN = 0.3  # each wall at least this much longer than its round
THIN = 0.4  # case thinner than this over or under a round's end: the corner stays sharp
EPS = 0.005


def _flat(v: Vector) -> Vector:
    return Vector(v.X, v.Y, 0)


def _prism(points, z0: float, z1: float) -> Part:
    face = Face(Wire.make_polygon([(p.X, p.Y, 0) for p in points], close=True))
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0, dir=(0, 0, 1))


def _share(shape: Shape, probe: Part) -> float:
    """How much of `probe` lies in `shape`: 0 to 1."""
    common = shape & probe
    return common.volume / probe.volume if common else 0.0


def convex_corners(shape: Shape) -> list[tuple]:
    """The convex vertical corners between two flat walls: (corner, z0, z1, along, out), seen from above: the way each wall
    goes from the corner, its outward normal. Edges right above each other between the same walls: one corner."""
    from OCP.BRepOffset import BRepOffset_Analyse
    from OCP.ChFiDS import ChFiDS_TypeOfConcavity
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as EdgeFaces

    faces_of = EdgeFaces()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, faces_of)
    convexity = BRepOffset_Analyse(shape.wrapped, 0.01)
    stacks: dict[tuple, list] = {}
    for e in shape.edges():
        if e.geom_type != GeomType.LINE or abs(e.tangent_at(0.5).Z) < 0.999:
            continue
        kinds = convexity.Type(e.wrapped)
        if kinds.Size() == 0 or kinds.First().Type() != ChFiDS_TypeOfConcavity.ChFiDS_Convex:
            continue
        walls = [Face(TopoDS.Face(f)) for f in faces_of.FindFromKey(e.wrapped)]
        if len(walls) != 2 or any(w.geom_type != GeomType.PLANE for w in walls):
            continue
        low, high = sorted((e.position_at(0), e.position_at(1)), key=lambda p: p.Z)
        out = sorted((_flat(w.normal_at()).normalized() for w in walls), key=lambda n: (round(n.X, 3), round(n.Y, 3)))
        sides = [Vector(-n.Y, n.X, 0) for n in out]
        along = [t if t.dot(out[1 - k]) < 0 else -t for k, t in enumerate(sides)]  # behind the other wall
        key = (round(low.X, 3), round(low.Y, 3), *((round(n.X, 3), round(n.Y, 3)) for n in out))
        stacks.setdefault(key, []).append((low.Z, high.Z, _flat(low), along, out))
    found = []
    for pieces in stacks.values():
        pieces.sort(key=lambda piece: piece[0])
        z0, z1, p, along, out = pieces[0]
        for a, b, *_ in pieces[1:]:
            if abs(a - z1) > 1e-6:
                found.append((p, z0, z1, along, out))
                z0 = a
            z1 = b
        found.append((p, z0, z1, along, out))
    return sorted(found, key=lambda c: (c[0].X, c[0].Y, c[1]))


def _to_the_next(corner: tuple, corners: list[tuple]) -> list[float]:
    """How far along each of the corner's walls the next convex corner is, their heights overlapping (inf: none)."""
    p, z0, z1, along, _ = corner
    gaps = [math.inf, math.inf]
    for q, a, b, *_ in corners:
        if b < z0 + 1e-6 or a > z1 - 1e-6 or (q - p).length < 1e-6:
            continue
        for k, way in enumerate(along):
            t = (q - p).dot(way)
            if t > 0 and (q - p - way * t).length < 1e-3:
                gaps[k] = min(gaps[k], t)
    return gaps


def _round(near: Shape, p: Vector, z0: float, z1: float, along, out, r: float) -> Part | None:
    """What a round of r takes away at the corner, or None where it wouldn't come out clean. near: the case round it."""
    half = math.radians(along[0].get_angle(along[1]) / 2)
    reach = r / math.tan(half)
    middle = p + (along[0] + along[1]).normalized() * (r / math.sin(half))
    ends = [p + a * reach for a in along]
    kite = (p, ends[0], middle, ends[1])
    if _share(near, _prism(kite, z0, z1)) < 1 - 1e-6:
        return None
    far = [p + a * (reach + MARGIN) for a in along]
    for q, a, n in zip(far, along, out):
        if _share(near, _prism((p + n * EPS, q + n * EPS, q + n * 0.05, p + n * 0.05), z0, z1)) > 1e-5:
            return None  # another wall stands on this one
        a0 = p + a * 0.1
        if _share(near, _prism((a0 - n * EPS, q - n * EPS, q - n * 0.05, a0 - n * 0.05), z0, z1)) < 1 - 1e-5:
            return None  # it ends, or steps back
    for z, way in ((z0, -1.0), (z1, 1.0)):
        beyond = _share(near, _prism(kite, *sorted((z + way * EPS, z + way * THIN))))
        if beyond < 1e-5:
            continue  # in the open
        if beyond < 1 - 1e-5:
            return None
        skin = sorted((z + way * EPS, z + way * 0.05))
        if not any(_share(near, _prism((p, q, q + n * MARGIN, p + n * MARGIN), *skin)) > 1 - 1e-4 for q, n in zip(far, out)):
            return None  # no floor beside it: its end would be a ledge of its own
    m = 0.05  # out of the walls: no faces on each other
    outline = (p + (out[0] + out[1]) * m, ends[0] + out[0] * m, ends[0], middle, ends[1], ends[1] + out[1] * m)
    return Part((_prism(outline, z0, z1) - Pos(middle.X, middle.Y, (z0 + z1) / 2) * Cylinder(r, z1 - z0 + 1.0)).wrapped)


def corner_rounds(shape: Shape, radii: tuple[float, ...], skip=lambda p, z0, z1: False) -> list[tuple[Vector, float, float, float, Part]]:
    """The clean rounds (see the module docstring): (corner, z0, z1, radius, what it takes away) each. skip(corner, z0, z1):
    this one stays sharp."""
    found = []
    size = 6.0 * max(radii) + 4.0
    corners = convex_corners(shape)
    for corner in corners:
        p, z0, z1, along, out = corner
        if z1 - z0 < LOWEST - 1e-6 or not 30.0 < along[0].get_angle(along[1]) < 150.0 or skip(p, z0, z1):
            continue
        gap, half = min(_to_the_next(corner, corners)), math.radians(along[0].get_angle(along[1]) / 2)
        near = shape & Pos(p.X, p.Y, (z0 + z1) / 2) * Box(size, size, z1 - z0 + 2.0)
        for r in sorted(radii, reverse=True):
            if 2.0 * r / math.tan(half) > gap - 0.1:
                continue
            piece = _round(near, p, z0, z1, along, out, r)
            if piece is not None:
                found.append((p, z0, z1, r, piece))
                break
    return found
