"""Checks for every exported body, and for how the parts fit together.

    problems(shape)                         what's wrong with it: BRepCheck, BRepAlgoAPI_Check (faces that cross)
    overlaps(parts, others)                 which pairs share volume, and how much
    differences(ours, theirs)               what only one of two shapes has: to compare with a reference
    gap(a, b)                               the smallest distance between two shapes, 0 if they touch
    overhangs(shape, up, limit)             faces that print steeper than `limit` from vertical
    fits(shape, model_to_print, printer)    does it fit on the printer, turned for printing
"""

from dataclasses import dataclass
from itertools import combinations, product

import numpy as np
from build123d import Face, Location, Shape, Vector
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check
from OCP.BRepCheck import BRepCheck_Analyzer

from rethink_case.frames import on_bed


# %% Valid
def problems(shape: Shape) -> list[str]:
    """Empty if the shape is valid. Both checks, as in solidsweep: BRepCheck misses faces that
    cross or lie on each other, BRepAlgoAPI_Check finds them (and edges that are too small)."""
    found = []
    if not BRepCheck_Analyzer(shape.wrapped).IsValid():
        found.append("BRepCheck: not valid")
    check = BRepAlgoAPI_Check(shape.wrapped, True, True)  # self-intersections, small edges
    if not check.IsValid():
        kinds = [str(r.GetCheckStatus()).rsplit(".", 1)[-1].replace("BOPAlgo_", "") for r in check.Result()]
        found.append("BRepAlgoAPI_Check: " + (", ".join(f"{kinds.count(k)} x {k}" for k in dict.fromkeys(kinds)) or "unknown"))
    return found



def faults(shape: Shape) -> list:
    """Where `shape` isn't right: the bounding boxes of what BRepAlgoAPI_Check finds (faces that cross, edges too
    small), the solids but the biggest, the whole shape if BRepCheck finds it invalid. Empty: valid, one solid."""
    if not BRepCheck_Analyzer(shape.wrapped).IsValid():
        return [shape.bounding_box()]
    solids = sorted(shape.solids(), key=lambda s: s.volume)
    found = [s.bounding_box() for s in solids[:-1]]
    check = BRepAlgoAPI_Check(shape.wrapped, True, True)
    if not check.IsValid():
        for r in check.Result():
            for faulty in (*r.GetFaultyShapes1(), *r.GetFaultyShapes2()):
                found.append(Shape.cast(faulty).bounding_box())
        found = found or [shape.bounding_box()]
    return found

# %% Collisions and gaps
def overlaps(parts: dict[str, Shape], others: dict[str, Shape] | None = None, min_volume: float = 1e-4) -> dict[tuple[str, str], float]:
    """The pairs that share more than `min_volume` mm³, with that volume.

    others=None: every pair within `parts`. Else every part against every one of `others`.
    Shapes without solids (some vendor models are only faces) share no volume: check their keepouts.
    """
    pairs = combinations(parts.items(), 2) if others is None else product(parts.items(), others.items())
    found = {}
    for (name_a, a), (name_b, b) in pairs:
        # intersects(), not overlaps(): overlaps() is False when one box lies completely inside the other
        if not a.bounding_box().intersects(b.bounding_box()):
            continue
        common = a & b
        volume = common.volume if common else 0.0
        if volume > min_volume:
            found[(name_a, name_b)] = volume
    return found


def differences(ours: Shape, theirs: Shape, min_volume: float = 0.5) -> tuple[list[Shape], list[Shape]]:
    """The pieces only `ours` has and the pieces only `theirs` has, each bigger than `min_volume` mm³,
    biggest first: to compare a model with a reference (the Fusion prototype)."""

    def pieces(shape):
        return sorted((s for s in (shape.solids() if shape else []) if s.volume > min_volume), key=lambda s: -s.volume)

    return pieces(ours - theirs), pieces(theirs - ours)


def same(a: Shape, b: Shape, tolerance: float = 1e-3) -> bool:
    """Whether a and b are the same shape where they are, to `tolerance` (mm, mm³): the same volume and bounding
    box, and nothing of either outside the other. To export a part once when it doesn't change (user, Dec 11)."""
    if abs(a.volume - b.volume) > tolerance:
        return False
    ba, bb = a.bounding_box(), b.bounding_box()
    if any(abs(u - v) > tolerance for u, v in zip((*ba.min, *ba.max), (*bb.min, *bb.max))):
        return False
    for rest in (a - b, b - a):
        if rest is not None and rest.volume > tolerance:
            return False
    return True


def small_faces(shape: Shape, area: float = 1.0, width: float = 0.3) -> list[tuple[Face, float, float]]:
    """The faces smaller than `area` (mm²) or narrower than `width` (mm), each with its area and width (2 area /
    perimeter: a strip's width), smallest first. They are where two features nearly meet: a jog of 0.1 between two
    walls, a sliver between a cut and a block, a round's end (user, Dec 18: find them on every keyboard)."""
    found = []
    for face in shape.faces():
        a = face.area
        perimeter = sum(e.length for e in face.edges())
        w = 2 * a / perimeter if perimeter > 0 else 0.0
        if a < area or w < width:
            found.append((face, a, w))
    return sorted(found, key=lambda t: t[1])


def gap(a: Shape, b: Shape) -> float:
    """The smallest distance between the two shapes (mm). 0 if they touch or overlap."""
    return a.distance_to(b)


# %% Printing
@dataclass
class Overhang:
    """The part of one face that prints steeper than the limit."""

    area: float  # mm²
    worst: float  # degrees from vertical: 90 = a ceiling
    center: Vector  # the middle of that area, in the shape's coordinates
    face: Face


def overhangs(shape: Shape, up, limit: float = 45.0, tolerance: float = 0.05, bed: float = 0.01) -> list[Overhang]:
    """Faces that look down steeper than `limit` while printing, the largest area first.

    up         up from the bed, in the shape's coordinates (for the case body: Frames.print_up)
    limit      degrees from vertical: 0 = a wall, 90 = a ceiling. PETG manages about 45-50 without support
    tolerance  of the mesh the faces are measured on (mm)
    bed        what lies within this of the lowest point stands on the bed

    Measured on a mesh, so any kind of face works; the areas are a little off on curved faces.
    Ceilings (worst near 90) between two walls may print as bridges: the list can't tell which.
    It's for comparing print angles and finding the places that need a look.
    """
    u = np.array(tuple(Vector(up).normalized()))
    meshes = []
    for face in shape.faces():
        vertices, triangles = face.tessellate(tolerance)  # triangles turn with the face's outward normal
        if triangles:
            meshes.append((face, np.array([tuple(v) for v in vertices]), np.array(triangles)))
    if not meshes:
        return []
    lowest = min(float((points @ u).min()) for _, points, _ in meshes)

    found = []
    for face, points, triangles in meshes:
        a, b, c = (points[triangles[:, i]] for i in range(3))
        normals = np.cross(b - a, c - a)
        twice_area = np.linalg.norm(normals, axis=1)
        keep = twice_area > 1e-12
        a, b, c, normals, twice_area = a[keep], b[keep], c[keep], normals[keep], twice_area[keep]
        down = -(normals @ u) / twice_area  # sin of how far the face leans past vertical (> 0: it looks down)
        lean = np.degrees(np.arcsin(np.clip(down, -1.0, 1.0)))
        on_bed = np.maximum.reduce([a @ u, b @ u, c @ u]) <= lowest + bed
        steep = (lean > limit) & ~on_bed
        if not steep.any():
            continue
        areas = twice_area[steep] / 2
        centers = (a[steep] + b[steep] + c[steep]) / 3
        center = (centers * areas[:, None]).sum(axis=0) / areas.sum()
        found.append(Overhang(float(areas.sum()), float(lean[steep].max()), Vector(*center), face))
    return sorted(found, key=lambda o: -o.area)


@dataclass(frozen=True)
class Printer:
    name: str
    volume: tuple[float, float, float]  # x, y, z in mm, one material
    volume_two: tuple[float, float, float]  # both nozzles: two materials (light windows in the panels)


H2D = Printer("Bambu Lab H2D", (325, 320, 325), (300, 320, 325))  # Bambu's spec sheet


def fits(shape: Shape, model_to_print: Location, printer: Printer = H2D, two_materials: bool = False) -> tuple[bool, Vector]:
    """Whether `shape`, turned by `model_to_print`, fits on the printer, and its size there.

    It may lie straight or turned a quarter about Z: both are tried. Diagonally isn't.
    """
    size = on_bed(shape, model_to_print).bounding_box().size
    x, y, z = printer.volume_two if two_materials else printer.volume
    ok = size.Z <= z and ((size.X <= x and size.Y <= y) or (size.X <= y and size.Y <= x))
    return ok, size
