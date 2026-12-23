"""The battery: its hole, its envelope (one per cell), its bar (see features/__init__.py)."""

import math

from build123d import Pos, Vector

from rethink_case.case import BAR_GAP, BarSpec
from rethink_case.clearance import KEYBOARD
from rethink_case.features.common import _block, _extruded, _finger, _lip_front, _open_over, _rear_strip
from rethink_case.features.dims import Dims
from rethink_case.keyboard import Prism, box, filleted, rounded
from rethink_case.parts.battery import Battery, framework_battery


def battery_home(dims: Dims, kb, battery) -> tuple[float, ...]:
    """x0, y0, x1, y1, z0, z1 of the battery's hole without its way out: the biggest cell's keepout with dims.envelope_wall of
    envelope round it and BAR_GAP round that, from the cell's right end and dims.cell_forward behind its rear; from the floor under the cell to
    0.1 into the keyboard's room (no faces on each other)."""
    k = (dims.battery_at * battery.keepout()).bounding_box()
    big = dims.biggest.keepout().bounding_box().size
    side = dims.envelope_wall + BAR_GAP
    x1, y1 = k.max.X + side, k.max.Y + dims.cell_forward + side  # Framework's cell dims.cell_forward in front of the rear
    return (x1 - big.X - 2 * side, y1 - big.Y - 2 * side, x1, y1, k.min.Z, _rear_strip(kb)[0] + 0.1)


def cell_at(dims: Dims, cell: Battery) -> Pos:
    """Where a cell sits in the battery's hole: as Framework's, its right end and rear against the same walls of
    the envelope; its top as high (a thinner cell on the envelope's floor). A cell whose cable leaves its rear
    side dims.cell_forward in front of the hole's rear (Framework's: dims.battery_at); any other dims.envelope_end_wall further left and in the
    middle across the hole (user, Dec 20; Dec 18: against the rear)."""
    fw = framework_battery()
    k, c = (dims.battery_at * fw.keepout()).bounding_box(), cell.keepout().bounding_box()
    z = dims.battery_at.position.Z + fw.thickness - cell.thickness
    if cell.cable_out == "rear":
        return Pos(k.max.X - c.max.X, k.max.Y - c.max.Y, z)
    rear = k.max.Y + dims.cell_forward  # the biggest cell's room's rear: its middle across
    middle = rear - dims.biggest.keepout().bounding_box().size.Y / 2
    return Pos(k.max.X - dims.envelope_end_wall - c.max.X, middle - c.center().Y, z)


def cable_exit_y(dims: Dims, cell: Battery) -> float:
    """y in K where the cell's cable leaves the envelope's right end (cable_out "end" or "rear"): for "rear" the
    middle of the room behind the cell (dims.cable_bend); for "end" where it leaves the cell."""
    at = cell_at(dims, cell)
    if cell.cable_out == "rear":
        return (at * cell.keepout()).bounding_box().max.Y + dims.cable_bend / 2
    return (at * cell.datums["cable"]).position.Y


def battery_envelope(dims: Dims, kb, cell: Battery, home: tuple[float, ...]):
    """The envelope for `cell` (user, Dec 10): a solid block that fills the battery's hole (BAR_GAP in from its
    sides), from the hole's floor as high as the biggest cell's room (user, Dec 18: 7.0, dims.headroom; till then up to
    BAR_GAP under the keyboard's rear strip, 7.75: it met the keyboard's bracket and cables). Its corners round,
    its outer top and bottom edges rounded (it slides in). A pocket for the cell (its keepout at cell_at): through
    for the thickest cells, a floor under thinner ones. A U slot for the cable (cable_slot), the wall joined under
    it. Its top flat (user, Dec 18: over the cell and its swell, it doesn't rattle; Dec 18 before: cut under the
    keyboard's cables' bracket and stairs, the Battery cell shows where they meet it). Solid: the slicer makes it
    hollow."""
    from build123d import Compound, Part

    x0, y0, x1, y1, z0, _ = home
    g, (corner, edge) = BAR_GAP, dims.envelope_rounds
    top = envelope_top(dims, home)  # the biggest cell's room: 7.0
    solid = _extruded(rounded("envelope", x0 + g, y0 + g, x1 - g, y1 - g, z0, top, corner)).solids()[0]
    try:
        solid = solid.fillet(edge, [e for e in solid.edges() if abs(e.tangent_at(0.5).Z) < 0.5])  # the top and bottom outlines
    except ValueError:  # OCCT says no: square edges
        pass
    at = cell_at(dims, cell)
    k = (at * cell.keepout()).bounding_box()
    low = z0 - 1.0 if cell.thickness >= dims.biggest.thickness - 1e-6 else k.min.Z  # through, or on a floor
    pocket = box("cell", k.min.X, k.min.Y, k.max.X, k.max.Y, low, top + 1.0)
    # the folded seal's spikes (Battery.ears; user, Dec 20: the 503450 didn't fit), as deep as the pocket
    corners = [_extruded(box("ear", e.min.X, e.min.Y, e.max.X, e.max.Y, low, top + 1.0)) for e in ((at * c).bounding_box() for c in cell.corners())]
    return Part(Compound([solid]).wrapped) - [_extruded(pocket), *corners, *cable_slot(dims, cell, x1 - g, y0 + g, top)]


def cable_slot(dims: Dims, cell: Battery, x1: float, y0: float, top: float):
    """The envelope's slot for the cell's cable (user, Dec 17, sketch "Battery"): a U open at the top, dims.cable_slot[0]
    wide, its round bottom dims.cable_slot[1] under the cable's exit, from the cell's pocket out through the envelope's
    wall: its right end (x1) for a cable that leaves the cell's end (Framework's: straight to the PicoBlade), its
    front (y0) for one that leaves the front side (the 503450's: into the store under the bar). A cable that
    leaves the rear side (Framework's, user Dec 18) first goes into a room behind the cell (dims.cable_bend deep, from the
    cable's exit to the cell's end, its floor as low as the U's bottom), then out through the right end in that
    room's middle (cable_exit_y). Under them the wall goes on: the envelope stays one ring. A slot through the
    front never past the pocket's right wall (user, Dec 20: the 503450's cable leaves the corner itself; a bit of
    wall beside it pinched it): flush with it. In K, at cell_at."""
    from build123d import Box, Cylinder

    at = cell_at(dims, cell)
    k, c = (at * cell.keepout()).bounding_box(), (at * cell.datums["cable"]).position
    (w, under), up = dims.cable_slot, top + 1.0
    zc = c.Z - under + w / 2  # the round bottom's axis
    if cell.cable_out in ("end", "rear"):
        a, b = k.max.X - 0.1, x1 + 1.0
        m = Vector((a + b) / 2, cable_exit_y(dims, cell), 0.0)
        u = Pos(m.X, m.Y, (zc + up) / 2) * Box(b - a, w, up - zc) + Pos(m.X, m.Y, zc) * Cylinder(w / 2, b - a, rotation=(0, 90, 0))
    else:
        a, b = y0 - 1.0, k.min.Y + 0.1
        m = Vector(min(c.X, k.max.X - w / 2), (a + b) / 2, 0.0)
        u = Pos(m.X, m.Y, (zc + up) / 2) * Box(w, b - a, up - zc) + Pos(m.X, m.Y, zc) * Cylinder(w / 2, b - a, rotation=(90, 0, 0))
    if cell.cable_out != "rear":
        return [u]
    z0, bx0 = zc - w / 2, c.X - w / 2  # the turn's room: as low as the U's bottom, from the cable's left side
    turn = box("the cable's turn", bx0, k.max.Y - 0.1, k.max.X + 0.1, k.max.Y + dims.cable_bend, z0, up)
    return [u, _extruded(turn)]


def envelope_top(dims: Dims, home: tuple[float, ...]) -> float:
    """z of the envelope's top: as high as the biggest cell's room over the hole's floor (7.0)."""
    return home[4] + dims.biggest.keepout().bounding_box().size.Z


def envelope_hold(dims: Dims, kb, home: tuple[float, ...], up) -> tuple[tuple[str, Prism], ...]:
    """What holds the envelope down (user, Dec 18: as the adapter board): where the case is over the battery's hole
    (behind the keyboard's room), its ceiling dims.hold[2] over the envelope (room for the overhang's sag: supports or
    waves), ledges dims.hold[0] wide along the hole's left and rear walls dims.hold[1] over it; the envelope slides back under
    them (its way out: forward, then up where the keyboard's room is over it). Under the keyboard the hole open up
    into the keyboard's room, as before. Cuts in K (the hole itself goes up to the ledges)."""
    from build123d import Box, Location

    x0, y0, x1, y1, _, z1 = home
    ahead = battery_ahead(kb, home)
    ledge, ceiling = envelope_top(dims, home) + dims.hold[1], envelope_top(dims, home) + dims.hold[2]
    if z1 <= ledge:  # all of the envelope under a flat plate (the E480's): the hole itself opens into the keyboard's room
        return (("battery: over the envelope", box("battery: over the envelope", x0 + dims.hold[0], _rear_strip(kb)[1] - 0.1, x1, y1 - dims.hold[0], ledge - 0.01, ceiling)),)
    over = kb.keepout(up=up) & Box(x1 - x0, 60.0, z1 - ledge).moved(Location(((x0 + x1) / 2, (y0 + y1) / 2, (ledge + z1) / 2)))
    open_y = over.bounding_box().max.Y  # the keyboard's room over the hole: its rear
    return (
        ("battery: under the keyboard", box("battery: under the keyboard", x0, y0 - ahead, x1, open_y, ledge - 0.01, z1)),
        ("battery: over the envelope", box("battery: over the envelope", x0 + dims.hold[0], open_y - 0.1, x1, y1 - dims.hold[0], ledge - 0.01, ceiling)),
    )


def battery_bar_top(kb, x0: float, x1: float, front: float, back: float) -> float:
    """z of the battery bar's top: 0.15 under the keyboard's rooms over it, x0..x1, front..back (the room of the
    cables' bracket; the cables' up the step, measured, user Dec 17: they slope up over its front, the stairs of their
    room; under the plate, user Dec 18: the bar covers the hole's way). Flat: it prints on its top face (a notch in it
    would be a long bridge)."""
    from build123d import Box

    over = kb.keepout() & Pos((x0 + x1) / 2, (front + back) / 2, -10.0) * Box(x1 - x0, back - front, 30.0)
    return over.bounding_box().min.Z + KEYBOARD.floor - 0.15  # the rooms' floors, without the keyboard's gap


def _pads(dims: Dims, kb, left: float, front: float, right: float, back: float, top: float, plate: float, corner: float) -> tuple[tuple[Prism, ...], tuple[Prism, ...]]:
    """Pads on the battery bar's top (`top`) up to the case's level under the keyboard's plate (`plate`), left and right of the
    keyboard's cables (user, Dec 23: the plate was held at its edges only and could bend down over the battery). The right one
    only as far back as the corner cut away (`corner`). And the support enforcers for the bar's print between them: it prints
    on its top face, now on the pads."""
    from build123d import Box

    low = kb.keepout() & Pos((left + right) / 2, (front + back) / 2, (top + plate) / 2) * Box(right - left, back - front, plate - top - 0.02)
    if low is None or low.volume < 1e-6:
        return (box("pad", left, front, right, back, top - 0.01, plate),), ()
    b, r = low.bounding_box(), dims.bar_round
    xa, xb = b.min.X - KEYBOARD.side, b.max.X + KEYBOARD.side
    pads = []
    if xa - left > dims.min_block:
        pads.append(filleted("pad, left", ((left, front), (xa, front), (xa, back), (left, back)), top - 0.01, plate, (r, 0.0, 0.0, r)))
    if right - xb > dims.min_block:
        pads.append(filleted("pad, right", ((xb, front), (right, front), (right, corner), (xb, corner)), top - 0.01, plate, (0.0, r, r, 0.0)))
    return tuple(pads), (box("between the pads", max(xa, left), front, min(xb, right), back, top - 0.5, plate),) if pads else ()


def battery_ahead(kb, home: tuple[float, ...]) -> float:
    """How far the battery's way goes forward: the envelope's rear out from under the rear lip."""
    return math.ceil(home[3] - BAR_GAP - _lip_front(kb))


def battery_bar_front(kb, home: tuple[float, ...]) -> float:
    """y of the battery bar's front: the hole's way's front, BAR_GAP in (user, Dec 18: it covers all of the way in
    front of the envelope; till then 7.2 deep or less, behind the plate's rear edge on the keyboard's way in)."""
    return home[1] - battery_ahead(kb, home) + BAR_GAP


def battery_parts(dims: Dims, kb, bay, home: tuple[float, ...]) -> tuple[BarSpec, BarSpec]:
    """The battery's envelope (battery_envelope, for its cell) and its bar (user, Dec 10): a plain flat bar in
    front of the envelope from past the hole's left end to past its right end, over all of the hole's way (user, Dec
    18), a pin at each end, both past the hole: the left one in the middle of the bar's depth, the right one in the
    middle of its right end, which is as deep as the left one but for the +X+Y corner, cut away (dims.battery_bar_corner; user, Dec 18:
    the cable comes up out of the store there into the flat bay; the bar's underside lay on the flat bay's floor),
    its socket dims.battery_right_pin from the hole's way (the CB bar not cut). It stops the envelope sliding out. Under the
    keyboard's rooms (battery_bar_top). A skirt along its front down to the hole's floor (user, Dec 17): under the
    bar, in front of the envelope, a store for a long cable's slack. Finger cutouts in front of its ends (user, Dec
    18), under the keyboard's plate: a pit dims.finger_under under the bar's front edge, by each pin, clear of its round corners."""
    x0, y0, x1, _, z0, _ = home
    envelope = battery_envelope(dims, kb, bay.part, home)
    env = BarSpec(
        bay.name,
        name="battery: envelope",
        blocks=(envelope,),
        pocket=(envelope,),  # the hole is its room: nothing more
        lifts=False,  # it comes out with the cell: forward, then up
    )
    back = y0  # against the envelope (BAR_GAP)
    front = battery_bar_front(kb, home)
    lx, mid = x0 - dims.socket_clear - dims.socket_half, (front + back) / 2
    end = x1 - BAR_GAP  # the hole's right end
    cx, cy = end - dims.battery_bar_corner[0], back - dims.battery_bar_corner[1]  # the corner cut away
    rx, ry = x1 + dims.battery_right_pin + 3.5, (front + cy) / 2  # the right pin: its socket 7.0 x 8.5
    left, right = lx - dims.pin_tab, rx + dims.pin_tab
    top = battery_bar_top(kb, left, right, front, back)
    base = top - dims.bar
    strip, _ = _rear_strip(kb)
    plate = _block(kb, "plate").z0 - KEYBOARD.floor  # the case's top in front of the bar: under the keyboard's plate
    outline = ((left, front), (right, front), (right, cy), (cx, cy), (cx, back), (left, back))
    fy = front + dims.finger_under - dims.finger / 2  # the fingers: dims.finger_under under its front edge
    fl, fr = max(lx, left + dims.bar_round + 0.5 + dims.finger / 2), min(rx, right - dims.bar_round - 0.5 - dims.finger / 2)  # clear of its corners
    pads, enforcers = _pads(dims, kb, left, front, right, back, top, plate, cy)
    bar = BarSpec(
        bay.name,
        name="battery: bar",
        blocks=(
            filleted("plate", outline, base, top, dims.bar_round),
            # in the hole's way only (its pocket is the way): it stands on the hole's floor
            box("rib: the store's front", x0 + BAR_GAP, front, x1 - BAR_GAP, front + dims.skirt, z0, base + 0.01),
            *pads,
        ),
        supports=enforcers,
        snaps=((lx, mid, base), (rx, ry, base)),
        over=(
            _open_over(dims, "over the bar", left, front, end, back, top, strip),
            _open_over(dims, "over its right end", cx, front, right, cy, top, strip),
        ),
        pry=(_finger(dims, "left finger", fl, fy, base - 1.5, plate), _finger(dims, "right finger", fr, fy, base - 1.5, plate)),
        snap=dims.bar_snap,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )
    return env, bar
