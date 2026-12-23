"""The boards' bars (see features/__init__.py), the adapter board's place and way out."""

import math

from build123d import Axis, Pos

from rethink_case.case import BAR_GAP, BarSpec
from rethink_case.clearance import BOARD, KEYBOARD
from rethink_case.features.common import _block, _ffc_way, _finger, _open_over, _placed, _rear_strip, _with_hooks
from rethink_case.features.dims import Dims
from rethink_case.keyboard import Prism, box, filleted, rounded
from rethink_case.moves import Move, Slide, Turn


def adapter_board_at(kb, ab) -> Pos:
    """The adapter board's top face on the keyboard's mezzanine datum, its socket's middle under the connector
    (both frames' X along K's X: no turn)."""
    m, a = kb.datums["mezzanine"].position, ab.datums["mezzanine"].position
    return Pos(m.X - a.X, m.Y - a.Y, m.Z)


def adapter_board_way(dims: Dims, kb, ab, at) -> tuple[tuple[Move, ...], tuple[Prism, ...]]:
    """Its way out, and the rooms for it after the first move (Bay.rooms). Back until its rear edge is just in front of
    post 1's room (the case's boss under post 1 stays, as in the prototype); its rear edge up by dims.ab_tilt (user, Dec
    21; turned about its lowest front edge); on back in its own plane till its front is out from under the palm rest; up.
    The rooms: from there back one box as wide as the board, up to one ceiling (dims.ab_headroom over its parts), over
    the board's floor to the shelf round post 1 (straight on across the notch in the board's rear edge, user, Dec 21),
    then over the shelf. Nothing over its side edges: its front edge's lips hold it, at the very end of its slide
    (dims.ab_hold; user, Dec 23, 2026)."""
    rear = (at * ab.keepout()).bounding_box().max.Y
    post = next(p for p in kb.posts if p.name == "post 1")
    room = next(e for e in kb.spec.extras if e.name == "post 1: room")
    first = math.floor((post.y - room.d / 2 - KEYBOARD.side - rear - 0.2) * 10) / 10
    low = (at * ab.keepout(pockets=False)).bounding_box().min.Z  # under the board (its pocket stays in front)
    lift = math.ceil((post.z0 - KEYBOARD.floor - low + 0.1) * 10) / 10
    k, slab = (at * ab.keepout()).bounding_box(), (at * ab.keepout(pockets=False)).bounding_box()
    pivot = (at * Pos(0, 0, 0)).position
    axis = Axis((pivot.X, k.min.Y + first, k.min.Z), (1, 0, 0))
    rest = dims.ab_out_back - first
    moves = (Slide((0, first, 0)), Turn(axis, dims.ab_tilt), Slide((0, rest, rest * math.tan(math.radians(dims.ab_tilt)))), Slide((0, 0, dims.lift)))
    shelf, ceiling = k.max.Y + first, k.max.Z + dims.ab_headroom
    b = _bounds(ab, at)  # the slab's front (the board's), not the guide's in front of it
    x0, x1, end = slab.min.X, slab.max.X, k.max.Y + dims.ab_out_back  # its rear corners cut off, inside the bar's pocket's
    rooms = (
        box("behind its lips", slab.min.X, b + dims.ab_hold, slab.max.X, shelf, low, ceiling),
        Prism("over the shelf", ((x0, shelf - 0.1), (x1, shelf - 0.1), (x1, end - 1.0), (x1 - 1.0, end), (x0 + 1.0, end), (x0, end - 1.0)), low + lift, ceiling),
    )
    return moves, rooms


def _bounds(ab, at) -> float:
    """y of the front of the board's room (its edge and BOARD's gap)."""
    return (at * ab.board).bounding_box().min.Y - BOARD.side


def control_board_bar(dims: Dims, kb, bay, left: tuple[float, float], post_z: float, deep: tuple[float, float], tunnel: tuple[float, float],
                      level: float | None = None, forward: tuple[float, float, float, float] | None = None) -> BarSpec:
    """In front of the CB (user, Dec 10: a flat rectangle of dims.bar, printed on its top face, dims.cb_bar_depth deep): its
    underside BAR_GAP over the board's top, a rib along the board's front edge (dims.stop_rib wide, as deep as the board,
    deeper where the board's room is: it can't slide out), a keel under the plate in front of it (dims.keel: stiffer),
    trapezoid hooks over the board's front corners (the mounting holes: no parts there; 45° both sides).
    Its pins at its ends: the left one in the CB's way at `left` (x, y: behind the battery bar's; user, Dec 17), the
    right one past the board's room. Down to the floor under it (user, Dec 18: it floated 0.45 to 2.45 over it, and
    its left pin stood on a post): over the flat bay a block down to `post_z` (its floor), its left corners the
    plate's, to the FFC tunnel (`tunnel`, x: over the deeper floor's first 1.6, `deep`, 0.6 over it); right of the
    tunnel down to the deeper floor under the board's bottom box swept forward, then to the way's floor, short of
    the pit in front of its right end; over the tunnel the keel only; the sockets in the case. (Dec 17 till 18
    its front left corner was cut away round the battery bar's right end: user, Dec 18, not cut.) A cutout under its top skin for the FFC cables, through the rib: it
    bridges them. The case open over it up to the keyboard's rear strip; it lifts from the empty way in front of
    it (the finger room), and past the board's right end from a pit in front of it (user, Dec 11).
    level (z): its plate goes on up to there, as high as the case under a flat keyboard, which rests on it (user, Dec 23: the
    E480's); lower as before only under the keyboard's cables, supported there in its print. forward (x0, y, x1, xf):
    its right end from x0 to x1 reaches forward to y, all of it down to the way's floor, its right pin there too (for a
    hook held in it: features/hooks.py, bar_hook()); the pit in front of it starts at xf."""
    b, room = _placed(bay, bay.part.board), _placed(bay, bay.part.keepout(pockets=False))
    base = b.max.Z + BAR_GAP
    top = base + (dims.cb_bar or dims.bar)
    back = b.min.Y - BOARD.side  # the rib's back: the board's room's front
    front = back - dims.cb_bar_depth
    strip, _ = _rear_strip(kb)  # the case's top there
    (lx, left_y), rx = left, room.max.X + dims.socket_clear + dims.socket_half
    x0, x1 = lx - dims.pin_tab, forward[2] if forward else rx + dims.pin_tab
    tip = b.min.Y + dims.hook_lip
    # the left one to the small parts; the right one from 0.4 right of the last header column (x 125.0; user, Dec 11:
    # wider, R5 under the column is further in than dims.hook_lip), over the mounting hole's pad
    hooks = ((b.min.X + dims.hook_lip, b.min.X + 6.55, tip), (b.max.X - 8.0, b.max.X - dims.hook_lip, tip))
    # the board's room in front of it (its way in) goes down to the box under the board, swept forward: the rib that
    # deep over that box's length, BAR_GAP over its floor and in from its ends (user, Dec 15: down to z -3.05)
    under = next(r for r in bay.part.regions() if r.side == "bottom" and r.pocket is None)
    u, at = under.area.bounding_box(), bay.at.position
    floor = b.min.Z - under.height
    way = room.min.Y + sum(m.vector[1] for m in bay.removal if isinstance(m, Slide))  # the room's front
    inset = BAR_GAP + 0.05
    from build123d import Box

    ky0, ky1 = max(front, way + inset), back - dims.stop_rib + 0.01  # the keel's front and back

    def floor_at(x: float) -> float:  # the CB's way's floor in front of the board
        return (bay.room() & Pos(x, (ky0 + ky1) / 2, 0.0) * Box(0.1, 0.1, 50.0)).bounding_box().min.Z

    (t0, t1), (_, d1) = tunnel, deep
    rx1 = room.max.X - dims.finger_under - BAR_GAP  # short of the pit in front of its right end
    # each from its front back to the board's room (under the rib: one underside there), as the rib, deep, ends
    ux1 = u.max.X + at.X - inset  # the rib, deep's right end
    floors = (
        filleted("keel: over the flat bay", ((x0, front), (t0 - BAR_GAP, front), (t0 - BAR_GAP, back), (x0, back)), post_z, base + 0.01, (dims.bar_round, 0.0, 0.0, dims.hook_round)),
        box("keel: on the deeper floor", t1 + BAR_GAP, ky0, ux1, back, floor + BAR_GAP, base + 0.01),
        box("keel: on the way's floor", ux1 - 0.01, ky0, rx1, back, floor_at((d1 + rx1) / 2), base + 0.01),
    )
    plate_top, low, enforcers = top, (), ()
    if level is not None:
        plate_top = level
        under_cables = kb.keepout() & Pos((x0 + x1) / 2, (front + back) / 2, (top + level) / 2) * Box(x1 - x0, back - front, level - top - 0.02)
        if under_cables is not None and under_cables.volume > 1e-6:
            c = under_cables.bounding_box()
            ca, cb = c.min.X - KEYBOARD.side, c.max.X + KEYBOARD.side
            low = (box("under the keyboard's cables", ca, front - 1.0, cb, back + 1.0, top, level + 1.0),)
            enforcers = (box("under the keyboard's cables: support", ca, front, cb, back, top - 0.5, level),)
    right_z, right_end, right_over = base, (), ()
    pit = (room.max.X - dims.finger_under, front)
    if forward:
        fx, fy, _, xf = forward
        right_z, pit, r = floor_at((d1 + rx1) / 2), (xf, fy), dims.bar_round
        right_end = (filleted("keel: its right end", ((fx, fy), (x1, fy), (x1, back), (fx, back)), right_z, plate_top, (r, r, r, 0.0)),)
        right_over = (_open_over(dims, "over its right end", fx, fy, x1, back, plate_top, strip),)
    return BarSpec(
        bay.name,
        name="control board: bar",
        blocks=(
            _with_hooks(dims, "plate", x0, front, x1, back, base, plate_top, hooks, "rear", within=(room.min.X, room.max.X)),
            # as long as the board: its pocket (BAR_GAP bigger) inside the board's room (user, Dec 13: as long as the
            # room, it cut 0.1 into the room's end walls)
            # from the block over the flat bay on (user, Dec 18: their square ends stood out of the plate's round corners)
            # and all of them to the same right end (user, Dec 21: small faces where the rib and the keel went on past the
            # block under them, and where a deeper rib began 1.45 left of the tunnel)
            box("rib", t0 - BAR_GAP - 0.01, back - dims.stop_rib, rx1, back, b.min.Z, base),
            box("keel", t0 - BAR_GAP - 0.01, ky0, rx1, ky1, base - dims.keel, base + 0.01),
            *floors,
            *right_end,
        ),
        cuts=(
            # through the rib; as wide as the tunnel under it and BAR_GAP more, as the blocks beside it end (user, Dec 18:
            # it was the CB's sockets' way, x 48.6..75.2, the blocks' ends 48.4 and 75.3: slivers)
            box("FFC cables", t0 - BAR_GAP, front - 1.0, t1 + BAR_GAP, back + 1.0, floor - 1.0, top - dims.bar_skin),
            *low,
        ),
        supports=enforcers,
        snaps=((lx, left_y, post_z), (rx, (front + back) / 2, right_z)),  # the right one on the plate (the pit beside it)
        # past the CB's way in front of it, the case stood up to the keyboard in front of its right end (user,
        # Dec 11: no finger room there): a pit, from under its underside up into the keyboard's room. dims.finger_under under
        # the bar, its left end as far into the CB's way, its right end short of the bar's round corner: its walls
        # cross the bar's edge and the way's straight (user, Dec 11: no slivers from the corners' rounds)
        pry=(rounded("right finger", pit[0], pit[1] - 5.0, x1 - dims.bar_round - 0.5, pit[1] + dims.finger_under, right_z - 1.5, strip + 0.1, dims.finger_round),),
        over=(_open_over(dims, "over the bar", x0, front, x1, back, plate_top, strip), *right_over),
        snap=dims.bar_snap,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def adapter_board_bar(dims: Dims, kb, bay, tunnel: float, up) -> BarSpec:
    """Behind the AB (user, Dec 10: on the shelf round post 1, as the old model; flat, as the CB's): a plate
    from the board's rear edge back over the shelf (where the AB's way goes up over post 1's boss), its underside
    BAR_GAP over the board's top, a rib along the rear edge, two trapezoid hooks over it (the FFC sockets free: a
    long shallow one on the left, dims.ab_hook; dims.hook_lip on the right), a slot round post 1 (it moves through on the
    keyboard's way in): the case's hole there, the keyboard's room round the post (for the printer's `up`), BAR_GAP
    bigger (user, Dec 13: they didn't match). A cutout under its top skin for the FFC cables, through the rib. Its
    pins in the middle of the shelf (user, Dec 10), between finger cutouts at its sides and the FFC cables' tunnel
    (its right end at `tunnel`): the sockets in the case under it (the floor 2.15: 4.6 under its underside). The
    case open over it up to the plate."""
    from build123d import Box

    ab = bay.part
    b, keep = _placed(bay, ab.board), _placed(bay, ab.keepout())
    shelf, way = keep.max.Y + bay.removal[0].vector[1], keep.max.Y + dims.ab_out_back  # the shelf's front, the room's rear end
    base = b.max.Z + BAR_GAP
    top = base + dims.bar
    front, x0, x1 = keep.max.Y, keep.min.X, keep.max.X  # against the board's rear edge, as wide as its room
    inset = BAR_GAP + 0.05  # the keel in from the room's walls (its pocket inside the room)
    py = (shelf + way) / 2  # the pins and the fingers: the middle of the shelf
    c0, c1 = _ffc_way(bay, "FH34SRJ")
    post = next(p for p in kb.posts if p.name == "post 1")
    hole = (kb.room_of("post 1: room", up=up) & Pos(post.x, post.y, (base + top) / 2) * Box(30.0, 30.0, top - base)).bounding_box()
    # the post moves along Y only (back, then the turn about X): seen from above its room is round at both ends
    slot = (hole.min.X - BAR_GAP, hole.min.Y - BAR_GAP, hole.max.X + BAR_GAP, hole.max.Y + BAR_GAP)
    back = max(py + dims.pin_tab + 1.0, slot[3] + 2.0)  # 2 of bar behind post 1's slot
    plate = _block(kb, "plate").z0 - KEYBOARD.floor  # the case's top there: under the plate
    reach = dims.finger_under  # the finger cutouts under the bar's ends
    side = 7.0 / 2 + 0.65  # the socket's block (its short side along X) and room to the fingers and the tunnel
    lx, rx = x0 + reach + side, (tunnel + x1 - reach) / 2
    # the fingers by the pins, but along the bar's straight ends, 0.5 clear of its round corners (user, Dec 11: a
    # finger's edge through a corner's round left a sliver)
    fy = min(max(py, front + dims.bar_round + 0.5 + dims.finger / 2), back - dims.bar_round - 0.5 - dims.finger / 2)
    dl, dr = front - (b.max.Y - dims.ab_hook), front - (b.max.Y - dims.hook_lip)  # how far each hook reaches from the plate
    hooks = (  # their 45° sides clear of the plate's round corners and of the FFC cables' way
        (max(b.min.X + 1.0, x0 + dims.bar_round + dl + 0.3), (b.min.X + c0) / 2 + 7.0, b.max.Y - dims.ab_hook),  # the left two of
        # before as one, shallower (user, Dec 10)
        (c1 + dr + 0.1, x1 - dims.bar_round - dr - 0.3, b.max.Y - dims.hook_lip),
    )
    return BarSpec(
        bay.name,
        name="adapter board: bar",
        blocks=(
            _with_hooks(dims, "plate", x0, front, x1, back, base, top, hooks, "front"),
            # the rib down to the room's floor (the board's underside's level all along its way back: a rib as
            # deep as the board goes all the way down), the keel behind it back to the shelf (user, Dec 16: as the CB's)
            box("rib", x0 + dims.bar_round, front, x1 - dims.bar_round, front + dims.stop_rib, b.min.Z, base),
            box("keel", x0 + inset, front + dims.stop_rib - 0.01, x1 - inset, shelf - inset, base - dims.keel, base + 0.01),
        ),
        cuts=(
            rounded("post 1", *slot, base - 1.0, top + 1.0, (slot[2] - slot[0]) / 2),
            box("FFC cables", c0, front - 1.0, c1, back + 1.0, b.min.Z - 1.0, top - dims.bar_skin),
        ),
        snaps=((lx, py, base), (rx, py, base)),
        pry=(_finger(dims, "left finger", x0 + reach - dims.finger / 2, fy, base - 1.5, plate), _finger(dims, "right finger", x1 - reach + dims.finger / 2, fy, base - 1.5, plate)),
        over=(_open_over(dims, "over the bar", x0, front, x1, back, top, plate),),
        snap=dims.bar_snap,
        arms=(1.0, 0.0, 0.0),  # the socket's block's short side along X: between the fingers and the tunnel
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )
