"""The palm rest's profile and the opening's rim, from the keyboard's outline."""

from rethink_case.case import Profile
from rethink_case.clearance import KEYBOARD
from rethink_case.features.common import _block
from rethink_case.moves import Slide


def front_profile(kb, corner: float, palm: float, front: float, steep: float, ease: float, chamfer: float, round: float, edge: float, steps: tuple = (), front_corner: float | None = None) -> Profile:
    """The palm rest from the keyboard opening's front edge (its room's: KEYBOARD.side out), stretch by stretch
    (the left keys, the pointing stick buttons, the right keys, the arrows); the sides and their chamfer from the
    stretches to halfway to the rear lip; from there the rim: the opening's outline at the case's top, where the
    keyboard's way out (back 1.5 first) leaves the case: the sides up to the rear lip (where the keys' room ends,
    their rear 1.5 back), the lip, the top bar's notch (its overhang's room, 1.5 back). Its corners round as the
    keyboard's (`corner`), but the notch's rear ones: the top bar's corners aren't known to be round. The notch's
    rear wall is only as tall as from the case's top to its tongue's (under the top bar's overhang): its chamfer
    no deeper. Without a top bar (the E480) the rim runs straight along the lip. `steps`: Profile.steps.
    `front_corner`: the front corners' radius when it isn't `corner` (Profile.corner)."""
    opening = next(r for r in kb.spec.room if r.name == "open over the keys")
    pts = list(opening.points)
    s = KEYBOARD.side
    edges = sorted((min(p[0], q[0]), max(p[0], q[0]), p[1]) for p, q in zip(pts, pts[1:] + pts[:1]) if p[1] == q[1] and p[1] < -100.0)
    starts = []
    for i, (x0, x1, y) in enumerate(edges):  # each stretch's ends: where it meets the next, the one in front is wider
        lo = x0 - s if i == 0 else (x0 + s if edges[i - 1][2] < y else x0 - s)
        hi = x1 + s if i == len(edges) - 1 else (x1 - s if edges[i + 1][2] < y else x1 + s)
        starts.append((lo, hi, y - s))
    sides = max(x for x, _ in pts) + s
    back = sum(m.vector[1] for m in kb.spec.removal if isinstance(m, Slide))  # the way out's slide back
    lip = max(y for _, y in _block(kb, "keys").points) + s + back
    rear = (max(starts[0][2], starts[-1][2]) + lip) / 2.0
    notched: tuple[tuple[float, ...], ...] = ()
    if any(b.name == "top bar: overhang" for b in kb.spec.blocks):
        bar = _block(kb, "top bar: overhang").points
        nx0, nx1, ny = min(x for x, _ in bar) - s, max(x for x, _ in bar) + s, max(y for _, y in bar) + s + back
        tongue = next(e for e in kb.spec.extras if e.name == "play over the tongue").z0 - KEYBOARD.floor  # its top
        notch = min(chamfer, kb.spec.lip_top - tongue)  # the notch's rear wall stands on the tongue: no deeper
        notched = ((nx0, lip, corner), (nx0, ny, 0.0, notch), (nx1, ny, 0.0), (nx1, lip, corner))
    rim = ((-sides, rear, 0.0), (-sides, lip, corner), *notched, (sides, lip, corner), (sides, rear, 0.0))
    plate = _block(kb, "plate")
    return Profile(tuple(starts), sides, rear, rim, palm=palm, front=front, steep=steep, ease=ease, chamfer=chamfer, corner=corner if front_corner is None else front_corner,
                   round=round, ledge=plate.z1, edge=edge, steps=steps)
