"""Everything under a keyboard that is flat underneath (the E480's, Dec 22, 2026): no rear strip, no posts, the boards and
the battery under the plate itself. What differs from the T420's (bars.py, battery.py, channels.py):

    rear_bar()  one bar for the battery and the adapter board (AB): the AB's rear edge is just in front of the battery's
                way in, so the bar over that way hooks over the AB's rear edge too (the T420 has a bar for each)
    lips()      the case's lips over the AB's front edge, at its two ends (the cables go in between them): the AB goes in
                straight down and slides AB_SLIDE forward under them; the bar then keeps it there
    channels()  the FFC cables' turns: flat over the bar, under the plate, from the AB's rear sockets to the right, down
                into the CB's way and under its bar into its sockets; the flat bay and the battery cable's channel as
                the T420's; the room in front of the AB where the keyboard's own cables turn into its sockets
"""

from build123d import Box, Cylinder, Location, Pos

from rethink_case.case import BAR_GAP, BarSpec
from rethink_case.clearance import BOARD
from rethink_case.features.battery import battery_envelope, cable_exit_y
from rethink_case.features.common import _extruded, _ffc_way, _finger, _open_over, _placed, _rear_strip, _with_hooks
from rethink_case.features.dims import Dims
from rethink_case.keyboard import Prism, box, rounded
from rethink_case.moves import Slide

AB_SLIDE = 1.3  # the AB's last move in: forward, from behind its lips (LIP and 0.15)
LIP = (1.0, 1.5)  # the lips: over the board's front edge, thick
NOTCH = 5.0  # the bar's front edge this far back where the CB's cables come up out of the AB's sockets onto the bar
LOOP = 10.0  # in front of the AB's sockets: the keyboard's cables turn into them there


def battery_envelope_bar(dims: Dims, kb, bay, home) -> BarSpec:
    """The battery's envelope, as the T420's (battery.py: battery_parts)."""
    envelope = battery_envelope(dims, kb, bay.part, home)
    return BarSpec(bay.name, name="battery: envelope", blocks=(envelope,), pocket=(envelope,), lifts=False)


def rear_bar(dims: Dims, kb, battery, home: tuple[float, ...], ab) -> BarSpec:
    """The battery's and the AB's bar (see the module docstring): a plate BAR_GAP over the AB's top, from its rear edge
    back to the battery's envelope, from 14 right of the AB's left end to past the hole's right end; hooks over the AB's
    rear edge on both sides of its FFC sockets, a rib behind that edge (it can't slide back); a notch in between where
    the cables come up onto the bar; a skirt down to the hole's floor (the envelope can't slide out); the right rear
    corner cut away for the battery's cable. An M pin at each end, a finger cutout at each."""
    x0, y0, x1, _, z0, _ = home
    b = _placed(ab, ab.part.board)
    c0, c1 = _ffc_way(ab, "FH34SRJ")
    base = b.max.Z + BAR_GAP
    top = base + dims.bar
    front, back = b.max.Y + BOARD.side, y0
    left, reach = b.min.X + 14.0, dims.finger_under
    lx, mid = left + reach + 7.0 / 2 + 0.65, (front + back) / 2
    end = x1 - BAR_GAP
    cx, cy = end - dims.battery_bar_corner[0], back - dims.battery_bar_corner[1]
    rx, ry = x1 + dims.battery_right_pin + 3.5, (front + cy) / 2
    right = rx + dims.pin_tab
    tip = b.max.Y - dims.hook_lip
    d = front - tip
    hooks = ((left + dims.bar_round + d + 0.3, c0 - d - 1.5, tip), (c1 + d + 1.5, b.max.X - d - 1.5, tip))
    plate, _ = _rear_strip(kb)  # the case's top there: under the plate
    skirt = front + NOTCH + 0.5
    fr = right - dims.bar_round - 0.5 - dims.finger / 2
    return BarSpec(
        battery.name,
        name="battery: bar",
        blocks=(
            _with_hooks(dims, "plate", left, front, right, back, base, top, hooks, "front"),
            box("rib: left of the cables", left + dims.bar_round, front, c0 - 1.0, front + dims.stop_rib, b.min.Z, base + 0.01),
            box("rib: right of the cables", c1 + 1.0, front, b.max.X, front + dims.stop_rib, b.min.Z, base + 0.01),
            box("skirt", x0 + BAR_GAP, skirt, x1 - BAR_GAP, skirt + dims.skirt, z0, base + 0.01),
        ),
        cuts=(
            rounded("the cables come up", c0 - 0.5, front - 1.0, c1 + 0.5, front + NOTCH, base - 1.0, top + 1.0, dims.finger_round),
            box("corner", cx, cy, right + 1.0, back + 1.0, base - 1.0, top + 1.0),
        ),
        snaps=((lx, mid, base), (rx, ry, base)),
        over=(
            _open_over(dims, "over the bar", left, front, end, back, top, plate),
            _open_over(dims, "over its right end", cx, front, right, cy, top, plate),
        ),
        pry=(
            _finger(dims, "left finger", left + reach - dims.finger / 2, mid, base - 1.5, plate),
            _finger(dims, "right finger", fr, front + reach - dims.finger / 2, base - 1.5, plate),
        ),
        snap=dims.bar_snap,
        arms=(1.0, 0.0, 0.0),
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def lips(ab) -> tuple[Prism, ...]:
    """The lips over the AB's front edge, in K: at its left end (up to 0.6 before the 40-pin socket), at its right end
    (right of the FFC guide). BOARD's gap over the board, into the front wall by 0.5."""
    b = _placed(ab, ab.part.board)
    socket = min(_placed(ab, c.shape).min.X for c in ab.part.components if c.label.startswith("FH52-40S"))
    guide = max(_placed(ab, c.shape).max.X for c in ab.part.components if c.label.startswith("FfcGuide"))
    over, thick = LIP
    y0, y1, z0 = b.min.Y - BOARD.side - 0.5, b.min.Y + over, b.max.Z + BOARD.ceiling
    return tuple(box(f"lip over the adapter board, {side}", xa, y0, xb, y1, z0, z0 + thick)
                 for side, xa, xb in (("left", b.min.X - BOARD.side - 0.5, socket - 1.5), ("right", guide + 1.0, b.max.X + BOARD.side + 0.5)))  # fmt: skip


def channels(dims: Dims, kb, cb, ab, battery, bar: BarSpec, up, turns: float) -> tuple[tuple[str, Prism], ...]:
    """The cuts (see the module docstring), in K. turns: y of the FFC cables' turns' rear end."""
    plate, _ = _rear_strip(kb)
    into = plate + 0.1  # 0.1 into the keyboard's room: no faces on each other
    (a0, _), (_, c1) = _ffc_way(ab, "FH34SRJ"), _ffc_way(cb, "FP243A")
    board, a = _placed(cb, cb.part.board), _placed(ab, ab.part.board)
    room = cb.keepout(up, pockets=False)
    c = room.bounding_box()
    way = c.min.Y + sum(m.vector[1] for m in cb.removal if isinstance(m, Slide))  # the CB's way's front
    floor, bar_top = bar.snaps[0][2], bar.snaps[0][2] + dims.bar
    hx1 = max(x for x, _ in battery.hole.points)
    slab = room & Box(400.0, 400.0, 0.1).moved(Location((0.0, 0.0, floor - 0.2)))
    deep = slab.bounding_box().min.X  # the deeper floor under the board's bottom box
    flat = box("flat bay", hx1 - 0.2, way, deep + 0.1, c.min.Y + BAR_GAP, floor, into)
    out = min((ab.at * ab.part.datums[k]).position.Y for k in ("cb_34", "cb_6")) - 0.5  # from the AB's sockets' faces
    ffc = box("FFC cables' turns", a0 - 1.0, out, c1 + 1.0, turns, bar_top, into)
    # over the AB's rear edge, straight across the notch in it (a crumb of case was left in it): down to its room's floor
    s = _placed(ab, ab.part.keepout(pockets=False))
    behind = box("the adapter board's rear edge", s.min.X, a.max.Y - 4.0, s.max.X, a.max.Y + AB_SLIDE + BOARD.side, s.min.Z, into)
    plug = next(r for r in cb.part.regions(up=cb.up(up)) if "battery plug" in r.labels)
    p, at = plug.area.bounding_box(), cb.at.position
    rear, low, high = p.max.Y + at.Y, board.max.Z + BAR_GAP + 0.2, board.max.Z + plug.height
    if battery.part.cable_out in ("end", "rear"):
        rear = max(rear, cable_exit_y(dims, battery.part) + dims.cable_slot[0] / 2 + 0.5)
    cable = box("battery cable", hx1 - 0.3, c.min.Y, c.min.X + 1.5, rear, low, high)
    r = dims.cable_edge
    edge = _extruded(box("edge", hx1 - 0.1, c.min.Y, hx1 + r, rear, low - r, low)) - Pos(hx1 + r, (c.min.Y + rear) / 2, low - r) * Cylinder(r, rear - c.min.Y + 2.0, rotation=(90, 0, 0))
    sockets = [_placed(ab, s.shape) for s in ab.part.components if s.label.startswith(("FH52-40S", "XF3M_1__1415"))]
    loop = box("the keyboard's cables' turns", min(s.min.X for s in sockets) - 1.0, a.min.Y - LOOP, max(s.max.X for s in sockets) + 1.0, a.min.Y + 1.0, a.max.Z, into)
    return (("flat bay", flat), ("FFC cables' turns", ffc), ("battery cable", cable), ("battery cable: its floor's edge", edge), ("the keyboard's cables' turns", loop), ("the adapter board's rear edge", behind))
