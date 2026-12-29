"""What the features share: where the parts sit, a bar's plate and hooks, finger cutouts, small shapes."""

import math

from build123d import Pos

from rethink_case.case import BAR_GAP
from rethink_case.clearance import KEYBOARD
from rethink_case.features.dims import Dims
from rethink_case.keyboard import Prism, filleted, rounded
from rethink_case.moves import Slide


def _placed(bay, shape):
    return (bay.at * shape).bounding_box()


def _block(kb, name: str):
    return next(b for b in kb.spec.blocks if b.name == name)


def _rear_strip(kb) -> tuple[float, float]:
    """What lies under the case's rear lip: (the z the case's top has under it, the y its room reaches back to). The
    "rear strip" block (the T420's), or, for a keyboard flat underneath (the E480's), the plate itself, pushed back on
    its way in."""
    strip = next((b for b in kb.spec.blocks if b.name == "rear strip"), None)
    back = 0.0 if strip else sum(m.vector[1] for m in kb.spec.removal if isinstance(m, Slide))
    block = strip or _block(kb, "plate")
    return block.z0 - KEYBOARD.floor, max(y for _, y in block.points) + KEYBOARD.side + back


def _with_hooks(dims: Dims, name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, hooks, edge: str,
                within: tuple[float, float] | None = None, corner_cut: tuple[float, float] | None = None) -> Prism:
    """A bar's plate seen from above: the rectangle x0..x1, y0..y1 with trapezoid hooks on its `edge` ("front":
    y0, reaching -Y; "rear": y1, reaching +Y), its corners rounded (dims.bar_round, the hooks' dims.hook_round). Each hook
    (a, b, tip): a..b at its tip, at y `tip`, its sides at 45° down to the edge (user, Dec 10). `within` (x0, x1):
    the room the hooks reach into (the board's): a hook's side, with the round at its root and its pocket's
    BAR_GAP, ends inside it, the hook that much narrower (user, Dec 18: the CB bar's right hook's root round, x
    134.95..135.31, cut a small round into the case's wall past the room's end, x 135.1). `corner_cut` (along X, along Y):
    with hooks in front, the plate's right rear corner cut away that much (Dims.battery_bar_corner)."""
    if within is not None:
        m = dims.hook_round + BAR_GAP  # the root's round reaches dims.hook_round tan 22.5° along the edge, its pocket BAR_GAP more
        hooks = tuple((max(a, within[0] + m + abs(tip - (y1 if edge == "rear" else y0))), min(b, within[1] - m - abs(tip - (y1 if edge == "rear" else y0))), tip) for a, b, tip in hooks)
    pts, radii = [], []
    if edge == "front":
        pts, radii = [(x0, y0)], [dims.bar_round]
        for a, b, tip in sorted(hooks):
            d = y0 - tip
            pts += [(a - d, y0), (a, tip), (b, tip), (b + d, y0)]
            radii += [dims.hook_round] * 4
        cx, cy = corner_cut or (0.0, 0.0)
        rear = [(x1, y1 - cy), (x1 - cx, y1 - cy), (x1 - cx, y1)] if corner_cut else [(x1, y1)]
        pts += [(x1, y0), *rear, (x0, y1)]
        radii += [dims.bar_round] * (2 + len(rear))
    else:
        pts, radii = [(x0, y0), (x1, y0), (x1, y1)], [dims.bar_round] * 3
        corner = True  # the plate's left rear corner: its own, or a hook's side starts there
        for a, b, tip in sorted(hooks, reverse=True):
            d = tip - y1
            if a - d < x0 + dims.bar_round:  # its side would start in the corner's round or past the plate's end (user,
                # Dec 18: a sliver face): it starts at the corner, the hook that much narrower
                pts += [(b + d, y1), (b, tip), (x0 + d, tip), (x0, y1)]
                radii += [dims.hook_round] * 4
                corner = False
                continue
            pts += [(b + d, y1), (b, tip), (a, tip), (a - d, y1)]
            radii += [dims.hook_round] * 4
        if corner:
            pts += [(x0, y1)]
            radii += [dims.bar_round]
    return filleted(name, pts, z0, z1, radii)


def _open_over(dims: Dims, name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> Prism:
    """The room over a bar's plate x0..x1, y0..y1 (its hooks not: they stay under the board's room's ceiling), from
    its top z0 up into the keyboard's room (z1): it lifts out there once the keyboard is off (the case would be a
    thin layer over it anyway). As big as its pocket, its corners round as the plate's, from inside the pocket's
    top: it goes in BarSpec.over, fused with the pocket, so the pocket's walls go straight up (user, Dec 13: 0.05
    bigger and from the plate's top, it left ledges round the pocket)."""
    return rounded(name, x0 - BAR_GAP, y0 - BAR_GAP, x1 + BAR_GAP, y1 + BAR_GAP, z0 + BAR_GAP / 2, z1 + 0.1, dims.bar_round + BAR_GAP)


def _finger(dims: Dims, name: str, x: float, y: float, z0: float, z1: float) -> Prism:
    """A cutout to lift a bar by: dims.finger square round (x, y), its corners dims.finger_round, from under the bar's underside
    up into the keyboard's room."""
    return rounded(name, x - dims.finger / 2, y - dims.finger / 2, x + dims.finger / 2, y + dims.finger / 2, z0, z1 + 0.1, dims.finger_round)


def _pit(dims: Dims, name: str, x0: float, y0: float, x1: float, y1: float, base: float, z1: float) -> Prism:
    """A big pit to lift a bar by its pin's end (dims.big_pit): x0..x1, y0..y1, from under the bar's underside `base` up into the
    keyboard's room."""
    return rounded(name, x0, y0, x1, y1, base - dims.big_pit[1], z1 + 0.1, dims.finger_round)


def _ffc_way(bay, label: str) -> tuple[float, float]:
    """x0, x1 of the FFC cables at a board: its FFC sockets (the label's start), 0.35 more each side."""
    sockets = [_placed(bay, c.shape) for c in bay.part.components if c.label.startswith(label)]
    return min(s.min.X for s in sockets) - 0.35, max(s.max.X for s in sockets) + 0.35


def _turned_bounds(bounds: tuple[float, ...], pivot: tuple[float, float], angle: float) -> tuple[float, ...]:
    """A box (x0, y0, x1, y1, z0, z1) and every copy of it turned about the Y axis through pivot (x, z) from 0 to
    `angle` degrees, the +X end up: the box round them all (steps of 0.5°; its corners' paths are arcs)."""
    x0, y0, x1, y1, z0, z1 = bounds
    px, pz = pivot
    steps = max(2, math.ceil(angle / 0.5))
    xs, zs = [], []
    for i in range(steps + 1):
        a = math.radians(angle * i / steps)
        c, s = math.cos(a), math.sin(a)
        for x in (x0, x1):
            for z in (z0, z1):
                xs.append(px + (x - px) * c - (z - pz) * s)
                zs.append(pz + (x - px) * s + (z - pz) * c)
    return (min(xs), y0, max(xs), y1, min(zs), max(zs))


def _grown(block, by: float = BAR_GAP) -> tuple[float, ...]:
    """x0, y0, x1, y1, z0, z1 of a box-like Prism, `by` bigger round it and over it."""
    xs, ys = [x for x, _ in block.points], [y for _, y in block.points]
    return (min(xs) - by, min(ys) - by, max(xs) + by, max(ys) + by, block.z0, block.z1 + by)


def _along(p, q, width: float, z0: float, z1: float):
    """A bar from p to q (x, y), `width` wide, from z0 to z1: a solid."""
    from build123d import Box, Location

    (xa, ya), (xb, yb) = p, q
    turn = math.degrees(math.atan2(yb - ya, xb - xa))
    return Box(math.hypot(xb - xa, yb - ya), width, z1 - z0).moved(Location(((xa + xb) / 2, (ya + yb) / 2, (z0 + z1) / 2), (0, 0, turn)))


def _extruded(prism):
    """A Prism as a solid."""
    from build123d import extrude

    return Pos(0, 0, prism.z0) * extrude(prism.face(), amount=prism.z1 - prism.z0)


def _through_y(x: float, z: float, w: float, h: float, r: float, y0: float, y1: float, flare: float = 0.0, depth: float = 0.7):
    """A rounded opening along Y from y0 to y1 (w along X, h along Z), its last `depth` towards y1 flared by
    `flare` all round."""
    from build123d import Plane, RectangleRounded, extrude

    face = Plane((x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * RectangleRounded(w, h, min(r, h / 2 - 0.01, w / 2 - 0.01))
    cut = extrude(face, amount=y1 - y0)
    if flare:
        out = Plane((x, y1, z), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * RectangleRounded(w + 2 * flare, h + 2 * flare, min(r, h / 2 - 0.01) + flare)
        cut = cut + extrude(out, amount=depth, taper=math.degrees(math.atan(flare / depth)))
    return cut


def _knob(x: float, z: float, d: float, y0: float, y1: float, r: float):
    """A round handle along Y from y0 to y1 (its axis at x, z), its end at y1 rounded by r."""
    from build123d import Axis, Compound, Cylinder, GeomType, Location, Part

    solid = Cylinder(d / 2, y1 - y0).moved(Location((x, (y0 + y1) / 2, z), (90, 0, 0))).solids()[0]
    end = solid.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Y)[-1]
    try:
        solid = solid.fillet(r, [end])
    except ValueError:  # OCCT says no: a square end
        pass
    return Part(Compound([solid]).wrapped)


def _xz_plate(x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, r: float):
    """A plate in a rear or front face: a rectangle in XZ with its corners rounded by r, from y0 to y1."""
    from build123d import Plane, RectangleRounded, extrude

    plane = Plane(((x0 + x1) / 2, y0, (z0 + z1) / 2), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(plane * RectangleRounded(x1 - x0, z1 - z0, min(r, (x1 - x0) / 2 - 0.01, (z1 - z0) / 2 - 0.01)), amount=y1 - y0)


def _board_edge(bay, x0: float, x1: float) -> float:
    """The board's rear edge over x0..x1 in K: its outline's furthest back there (in a notch, the notch's edge)."""
    from build123d import Box, Location

    outline = bay.at * bay.part.outline
    b = outline.bounding_box()
    return (outline & Box(x1 - x0, b.size.Y + 2.0, 2.0).moved(Location(((x0 + x1) / 2, b.center().Y, b.center().Z)))).bounding_box().max.Y


def _lip_front(kb) -> float:
    """The front face of the case's rear lip (over the keyboard's rear strip): the keys' room, pushed back on the
    keyboard's way in."""
    keys = _block(kb, "keys")
    back = sum(m.vector[1] for m in kb.spec.removal if isinstance(m, Slide))
    return max(y for _, y in keys.points) + back + KEYBOARD.side
