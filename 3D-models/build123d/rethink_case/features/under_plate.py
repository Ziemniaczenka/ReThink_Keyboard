"""Everything under a keyboard that is flat underneath (the E480's, Dec 22, 2026): no rear strip, no posts, the boards and
the battery under the plate itself. What differs from the T420's (bars.py, battery.py, channels.py):

    rear_bar()  one bar for the battery and the adapter board (AB): the AB's rear edge is just in front of the battery's
                way in, so the bar over that way hooks over the AB's rear edge too (the T420 has a bar for each)
    corner_lips()  the case's lips over the AB's front corners (the cables go in between them): the AB goes in
                straight down and slides AB_SLIDE forward under them; the bar then keeps it there. Their undersides at 45°
                (user, Dec 28, 2026: level, 0.1 over the board and up to 22 wide they sagged, the board didn't go in without
                sanding). ab_front()'s rooms round them plain boxes (user, Dec 23: they followed the parts' outline)
    lips()      the T420's: their undersides at 45° too, on into its front wall
    channels()  the CB's cables' run: under the bar (user, Dec 22: they climbed onto it, a sharp bend right behind the
                AB's sockets), from the AB's rear sockets to the right, one floor from the AB's room to the CB's, under
                the CB's bar into its sockets (their path: ffc.py); the flat bay and the battery cable's channel as the
                T420's
    cables_room()  the room in front of the AB where the keyboard's own cables fold into its sockets (user, Dec 22; Dec 25:
                deeper, CABLES_FLOOR of case under it, 5.1 till then, and on under the palm rest): laid straight they end 24 in
                front of the plate, so folded back into the sockets their crease is at about y -116, just past the plate's
                front edge. The plate's edge rests on a ledge (LEDGE); under it the ceiling goes down at 45°, no support
    board_cover()  a lid over the AB (user, Dec 25), level with the case, so that the plate rests on it: from behind the
                keyboard's cables to the FFC sockets, open over the board's gold logo, on feet where the board is bare, a pin
                at each end. A part of its own: the case works without it too
    cover_hook()  the hook for hole 10, held between the cover and the board
"""

from build123d import Box, Cylinder, Location, Plane, Polyline, Pos, extrude, make_face

from rethink_case.case import BAR_GAP, BarSpec
from rethink_case.clearance import BOARD
from rethink_case.features.battery import battery_envelope, cable_exit_y
from rethink_case.features.channels import picoblade_room
from rethink_case.features.common import _extruded, _ffc_way, _finger, _open_over, _pit, _placed, _rear_strip, _with_hooks
from rethink_case.features.dims import Dims
from rethink_case.features.hooks import BarHook
from rethink_case.keyboard import Prism, box, filleted, rounded
from rethink_case.moves import Slide

AB_SLIDE = 1.3  # the AB's last move in: forward, from behind its lips (LIP and 0.15)
LIP = 1.0  # the lips: this far over the board's front edge
LIP_WIDE = 7.0  # the corner lips: along the board's front edge, from its ends (the left one's room: up to the 40-pin socket's cable)
HOOK_CLEAR = 1.5  # the battery's bar's left hook this far from the mezzanine connector (user, Dec 28, 2026: it reached 2.7 over its end, 0.65 behind it)
AB_CORNER = 7.0  # its front corners' rooms: this far back from its front edge (its corners are round, about 4)
BAR_UNDER = 0.0  # the bar's top this far under the keyboard's plate's room: as high as the case round it, the plate rests on
# it too (user, Dec 23: only its edges were held, it could bend down in the middle; 0.3 till then): 3.4 thick
PICOBLADE_OVER = 0.5  # more over the CB's battery plug's room, and over the cable's channel to it: 0.75 over the connector, as the
# T420's 0.7 (user, Dec 23: it was 0.25)
TAB_LONGER = 3.0  # the bar's right pin's tab this much longer to the right than its socket needs: the pit under it (user, Dec 28, 2026)
SKIRT_SHORT = 10.0  # the skirt ends this far left of the hole's right end: the 503450's cable leaves its envelope's front there
CABLES_FLOOR = 2.0  # of case under the keyboard's cables' room (user, Dec 25: "2 instead of 5")
LEDGE = (2.0, 1.0)  # the ledge under the plate's front edge there: back from the plate's room's front (user), thick at its edge; from
# there its underside goes down at 45° under the palm rest
LIP_WALL = 3.0  # the case in front of the AB's left lip stays this long: the lip hangs on it. In front of that the room is as wide
# as the board's on the left (the 40-pin cable lies up to 19 left of its socket's middle there, by the photo)
COVER = (1.8, 1.2)  # the AB's cover: thick, and over the sockets at its left end (2.1 high)
COVER_FEET = 0.1  # its feet over the board
COVER_X = -83.75  # the board's middle in the E480's K (the feet's places are given there; on another keyboard they move with the board)
PIT_WALL = 1.6  # between the pits in front of the cover's tabs and the AB's room: four lines, and 0.6 of its end stays flat between its two rounds
COVER_PINS = (6.0, 6.8)  # its pins' axes beside the board's room, left and right
FFC_WIDTH = {"6": 3.5, "34": 17.5}  # the CB's cables (0.5 pitch, one more than the pins)
FFC_APART = 0.5  # between their runs, and from the AB's rear edge
FFC_OVER = 0.7  # the bar's cutout over the middle of the cables where they leave the AB's sockets


def battery_envelope_bar(dims: Dims, kb, bay, home) -> BarSpec:
    """The battery's envelope, as the T420's (battery.py: battery_parts)."""
    envelope = battery_envelope(dims, kb, bay.part, home)
    return BarSpec(bay.name, name="battery: envelope", blocks=(envelope,), pocket=(envelope,), lifts=False)


def ffc_bands(front: float) -> dict[str, float]:
    """y of each of the CB's cables' run's front edge behind `front` (the AB's rear edge's room): the 6-pin's in front of
    the 34-pin's, FFC_APART between them."""
    return {"6": front + FFC_APART, "34": front + FFC_WIDTH["6"] + 2 * FFC_APART}


def rear_bar(dims: Dims, kb, battery, home: tuple[float, ...], ab) -> BarSpec:
    """The battery's and the AB's bar (see the module docstring): a plate from BAR_GAP over the AB's top up to BAR_UNDER
    under the keyboard's (stiffer: the cables don't lie on it any more), from the AB's rear edge back to the battery's
    envelope, from 14 right of the AB's left end to the hole's right end; hooks over the AB's rear edge on both sides of
    its FFC sockets, a rib behind that edge on the left (it can't slide back). The CB's cables go under it: straight out
    of the AB's sockets into a cutout in its underside (FFC_OVER over them), where they fold to the right; the rest of
    the way they run under its underside. A skirt along the envelope down to the hole's floor (the envelope can't slide
    out), short of the hole's right end (the 503450's cable). Its +X+Y corner cut away as the T420's (dims.battery_bar_corner;
    user, Dec 23): a cable that leaves its envelope's front comes up there into the flat bay. An M pin at each end: the left one beside the hole, the
    right one on a tab in front of the cables; a finger cutout beside the left one, a big pit under the tab's right end (user, Dec 28, 2026:
    it was under the bar's front edge, 6 left of the pin)."""
    x0, y0, x1, _, z0, _ = home
    b = _placed(ab, ab.part.board)
    c0, c1 = _ffc_way(ab, "FH34SRJ")
    plate, _ = _rear_strip(kb)  # the case's top there: under the plate
    base, top = b.max.Z + BAR_GAP, plate - BAR_UNDER
    front, back = b.max.Y + BOARD.side, y0
    left, right, reach = b.min.X + 14.0, x1 - BAR_GAP, dims.finger_under
    lx, mid = left + reach + 7.0 / 2 + 0.65, (front + back) / 2
    side = dims.pin_tab + 0.75
    rx, ry = right - side, front - BAR_GAP - dims.socket_clear - dims.socket_half  # its socket in front of the cables' run
    tab, tab_right, (under_bar, _, free) = (rx - side, ry - side), right + TAB_LONGER, dims.big_pit
    tip = b.max.Y - dims.hook_lip
    d = front - tip
    mezzanine = _placed(ab, next(p.shape for p in ab.part.components if p.label == "SOLID")).max.X  # the only one named so
    hooks = ((max(left + dims.bar_round + d + 0.3, mezzanine + HOOK_CLEAR + d), c0 - d - 1.5, tip), (c1 + d + 1.5, b.max.X - d - 1.5, tip))
    cable = (ab.at * ab.part.datums["cb_34"]).position.Z
    return BarSpec(
        battery.name,
        name="battery: bar",
        blocks=(
            _with_hooks(dims, "plate", left, front, right, back, base, top, hooks, "front", corner_cut=dims.battery_bar_corner),
            rounded("tab", *tab, tab_right, front + 3.0, base, top, dims.bar_round),
            box("rib: left of the cables", left + dims.bar_round, front, c0 - 1.0, front + dims.stop_rib, b.min.Z, base + 0.01),
            box("skirt", x0 + BAR_GAP, back - dims.skirt, x1 - SKIRT_SHORT, back, z0, base + 0.01),
        ),
        cuts=(box("the cables fold", c0 - 0.5, front - 1.0, c1 + 0.5, back - dims.skirt, base - 1.0, cable + FFC_OVER),),
        snaps=((lx, mid, base), (rx, ry, base)),
        over=(
            _open_over(dims, "over the bar", left, front, right, back, top, plate),
            _open_over(dims, "over its tab", *tab, tab_right, front + 3.0, top, plate),
        ),
        pry=(
            _finger(dims, "left finger", left + reach - dims.finger / 2, mid, base - 1.5, plate),
            # past the tab's front corner, 1 into the cables' run behind it: no thin wall between the two
            _pit(dims, "right finger", tab_right - under_bar, tab[1] - 1.5, tab_right + free, front + reach, base, plate),
        ),
        snap=dims.bar_snap,
        arms=(1.0, 0.0, 0.0),
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def ab_opening(ab) -> tuple[float, float]:
    """x0, x1 of the opening between the lips in K: from 1.5 left of the 40-pin socket to 1.0 right of the FFC guide."""
    socket = min(_placed(ab, c.shape).min.X for c in ab.part.components if c.label.startswith("FH52-40S"))
    guide = max(_placed(ab, c.shape).max.X for c in ab.part.components if c.label.startswith("FfcGuide"))
    return socket - 1.5, guide + 1.0


def lip_spans(ab) -> tuple[tuple[float, float], tuple[float, float]]:
    """x0, x1 of each corner lip's part over the board's room, in K: LIP_WIDE, but not into ab_opening()."""
    b, (x0, x1) = _placed(ab, ab.part.board), ab_opening(ab)
    left, right = b.min.X - BOARD.side, b.max.X + BOARD.side
    return (left, min(left + LIP_WIDE, x0)), (max(right - LIP_WIDE, x1), right)


def _under_lip(ab, x0: float, x1: float):
    """The room under a corner lip from x0 to x1: from the front wall, BOARD's gap over the board, up at 45° to the lip's edge (0.05 into the room below it)."""
    b = _placed(ab, ab.part.board)
    wall, edge, z = b.min.Y - BOARD.side, b.min.Y + LIP, b.max.Z + BOARD.ceiling
    line = Polyline((wall, z - 0.05), (edge + 0.1, z - 0.05), (edge + 0.1, z + edge + 0.1 - wall), (wall, z), close=True)
    return extrude(Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * make_face(line), amount=x1 - x0)


def corner_lips(kb, ab) -> tuple:
    """The lips over the AB's front corners (see the module docstring), in K: from the 45° room under them up to the keyboard's room,
    into the front wall by 0.5 and the side walls by 0.1."""
    b, room, found = _placed(ab, ab.part.board), kb.keepout(), []
    for (x0, x1), (o0, o1) in zip(lip_spans(ab), ((0.1, 0.0), (0.0, 0.1))):
        block = _extruded(box("lip over the adapter board", x0 - o0, b.min.Y - BOARD.side - 0.5, x1 + o1, b.min.Y + LIP, b.max.Z + BOARD.ceiling, 1.0))
        found.append(block - room - _under_lip(ab, x0 - 1.0, x1 + 1.0))
    return tuple(found)


def lips(kb, ab, right: float, up, front: float) -> tuple:
    """The T420's lips over the AB's front edge, in K: two plain blocks (solids), left and right of ab_opening(), from the board's room up
    to the keyboard's, into the front wall by 0.5 and the side walls by 0.1. right: the right one starts that much further right.
    front: y of the front wall over the board's level (1.15 in front of the board's own room: the FFC guide's room): each lip goes on into it, down to the case under it (user, Dec 23, 2026: 0.65 of gap between them, no floor).
    up: how the case prints: where the board's room is bigger for it (printed on its rear), they end at it.
    Their undersides at 45° as the corner lips' (user, Dec 28, 2026)."""
    b, (x0, x1) = _placed(ab, ab.part.board), ab_opening(ab)
    x1 += right
    out, room, own = BOARD.side + 0.1, kb.keepout(), ab.keepout(up)  # all but the board's room: at its front corners the case goes straight up to the lip
    return tuple(_extruded(box("lip and front wall", xa, front - 0.5, xb, b.min.Y + LIP, b.max.Z - 0.6, 1.0)) - room - own - _under_lip(ab, xa - 1.0, xb + 1.0)
                 for xa, xb in ((b.min.X - out, x0), (x1, b.max.X + out)))  # fmt: skip


def under_lips(ab, right: float) -> tuple:
    """The cuts under the T420's lips(), from side wall to side wall: the cut over the board stops 0.5 short of them."""
    b, (x0, x1) = _placed(ab, ab.part.board), ab_opening(ab)
    return (("under the left lip", _under_lip(ab, b.min.X - BOARD.side, x0)), ("under the right lip", _under_lip(ab, x1 + right, b.max.X + BOARD.side)))


def ab_front(kb, ab, front: float) -> tuple[tuple[str, Prism], ...]:
    """The rooms round the AB's front edge, in K: plain boxes instead of what its parts' outline leaves there (user, Dec 23).
    The board's front corners square; over them, behind the lips, one straight edge from side wall to side wall; under the lips
    45° (corner_lips()); between the left one and the FFC guide the keyboard's cables' room, to `front` (y); right of the guide open
    up to the right lip; under the cables the FFC guide's room: its right wall and the cables' room's in one plane."""
    (x0, x1), (plate, _), into = ab_opening(ab), _rear_strip(kb), 0.1
    b, s = _placed(ab, ab.part.board), _placed(ab, ab.part.keepout(pockets=False))
    g = (ab.at * ab.part.pockets()["FFC guide"]).bounding_box()
    lip, back, over = b.min.Y + LIP, b.min.Y + AB_CORNER, b.max.Z + BOARD.ceiling
    edge = front + LEDGE[0]
    (l0, l1), (r0, r1) = lip_spans(ab)
    return (
        ("under the left lip", _under_lip(ab, l0, l1)),
        ("under the right lip", _under_lip(ab, r0, r1)),
        ("right of the FFC guide", box("right of the FFC guide", x1 - 0.1, b.min.Y - BOARD.side, r0, lip + 0.1, b.max.Z, plate + into)),
        ("the adapter board's front corners", box("the adapter board's front corners", s.min.X, b.min.Y - BOARD.side, s.max.X, back, s.min.Z, over)),
        ("behind the lips", box("behind the lips", s.min.X, lip, s.max.X, back, over - 0.1, plate + into)),
        ("the keyboard's cables' turns", box("the keyboard's cables' turns", x0, edge, x1, lip + 0.1, b.max.Z, plate + into)),
        ("the FFC guide", box("the FFC guide", g.min.X, g.min.Y, x1, g.max.Y + AB_SLIDE, g.min.Z, b.max.Z + 0.1)),
    )


def cables_room(kb, ab, front: float, bottom: float) -> tuple[tuple[str, object], ...]:
    """The keyboard's cables' room's deep part (see the module docstring), in K. front: y of the plate's room's front; bottom: z of
    the case's underside."""
    (_, x1), (plate, _) = ab_opening(ab), _rear_strip(kb)
    b, s = _placed(ab, ab.part.board), _placed(ab, ab.part.keepout(pockets=False))
    x0, _ = ab_opening(ab)
    floor, edge, under = bottom + CABLES_FLOOR, front + LEDGE[0], plate - LEDGE[1]
    board, wall = b.min.Y - BOARD.side, b.min.Y - BOARD.side - 0.5 - LIP_WALL
    line = Polyline((edge + 0.1, floor), (edge + 0.1, under), (edge, under), (edge - (under - floor), floor), close=True)
    slope = extrude(Plane((s.min.X, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * make_face(line), amount=x1 - s.min.X)
    return (
        ("the keyboard's cables", box("the keyboard's cables", s.min.X, edge, x1, wall, floor, plate + 0.1)),
        ("the keyboard's cables: to the sockets", box("the keyboard's cables: to the sockets", x0, wall - 0.1, x1, board, floor, plate + 0.1)),
        ("the keyboard's cables: under the palm rest", slope),
    )


def board_cover(dims: Dims, kb, ab, logo: tuple[float, float, float, float], hook: BarSpec | None = None) -> BarSpec:
    """The AB's cover (see the module docstring). logo: x0, y0, x1, y1 of the board's gold logo in the board's own frame (its
    middle 0): the cover is open round it, to the front. hook: hole 10's (cover_hook()): its pocket in the cover's underside.
    Prints on its top, no supports."""
    b, s = _placed(ab, ab.part.board), _placed(ab, ab.part.keepout(pockets=False))
    plate, _ = _rear_strip(kb)
    cables = next(e for e in kb.spec.extras if e.name.endswith("to the left edge"))  # over the keyboard's cables' room, on its whole way in
    front = max(y for _, y in cables.points) + sum(m.vector[1] for m in kb.spec.removal if isinstance(m, Slide)) + 0.25
    rear = min(_placed(ab, c.shape).min.Y for c in ab.part.components if c.label.startswith("FH34SRJ-34S")) - 1.2  # the FFC sockets stay free
    c = b.center()
    lx0, ly1 = c.X + logo[0] - 1.0, c.Y + logo[3] + 1.2
    dx = c.X - COVER_X  # the feet's places are the E480's
    left, right, base = s.min.X + 0.3, s.max.X - 0.3, plate - COVER[0]
    pl, pr, half = s.min.X - COVER_PINS[0], s.max.X + COVER_PINS[1], dims.pin_tab
    ty0, ty1 = -67.0, -53.0  # the left tab: between the sockets beside it
    ry0, ry1 = ly1, ly1 + 13.6
    r = dims.bar_round
    outline = (((left, front), r), ((lx0, front), r), ((lx0, ly1), r), ((pr + half, ry0), r), ((pr + half, ry1), r), ((right, ry1), 0.0), ((right, rear), r),
               ((left, rear), r), ((left, ty1), 0.0), ((pl - half, ty1), r), ((pl - half, ty0), r), ((left, ty0), 0.0))  # fmt: skip
    foot = b.max.Z + COVER_FEET
    under_bar, _, free = dims.big_pit  # a pit in front of each tab (user, Dec 28, 2026), PIT_WALL of case to the board's room
    pry = (_pit(dims, "left finger", pl - half - 2.4, ty0 - free, s.min.X - PIT_WALL, ty0 + under_bar, base, plate),
           _pit(dims, "right finger", s.max.X + PIT_WALL, ry0 - free, pr + half + 3.3, ry0 + under_bar, base, plate))  # its right end in the TrackPoint's room
    feet = tuple(box(f"foot {k}", x0, y0, x1, y1, foot, base + 0.1) for k, (x0, y0, x1, y1) in enumerate(  # where the board is bare
        ((dx - 116.0, front + 0.5, dx - 107.0, -69.0), (dx - 96.0, front + 0.5, dx - 86.0, -68.0), (dx - 70.0, front + 0.5, lx0 - 0.6, -62.0),
         (dx - 100.0, -58.0, dx - 97.0, rear - 0.5), (dx - 73.0, -57.0, dx - 60.0, -52.0), (dx - 49.0, -64.5, dx - 44.0, -58.0)), 1))  # fmt: skip
    cuts = [box("over the sockets at the left", s.min.X, front - 1.0, dx - 116.7, rear + 1.0, base - 5.0, plate - COVER[1])]
    m = _placed(ab, next(p.shape for p in ab.part.components if p.label == "SOLID"))  # the mezzanine connector: the only one named so
    cuts.append(box("over the mezzanine connector", m.min.X - 1.2, m.min.Y - 1.2, m.max.X + 1.2, rear + 1.0, base - 5.0, plate - COVER[1] - 0.2))
    if hook is not None:
        f, neck = hook.blocks[0], hook.blocks[1]
        (fx0, fy0), (fx1, fy1) = (min(f.points), max(f.points))
        nx0, nx1 = min(x for x, _ in neck.points), max(x for x, _ in neck.points)
        feet += (box("round the hook's foot", fx0 - 2.0, front + 0.5, fx1 + 2.0, fy1 + 2.0, foot, base + 0.1),)
        cuts += [box("the hook's foot", fx0 - BAR_GAP, fy0 - BAR_GAP, fx1 + 0.15, fy1 + BAR_GAP, base - 5.0, f.z1 + 0.05),
                 box("the hook's neck", nx0 - 0.15, front - 1.0, nx1 + 0.15, fy0 + 0.1, base - 5.0, f.z1 + 0.05)]  # fmt: skip
    return BarSpec(
        ab.name,
        name="adapter board: cover",
        blocks=(filleted("plate", [p for p, _ in outline], base, plate, [q for _, q in outline]), *feet),
        cuts=tuple(cuts),
        snaps=((pl, (ty0 + ty1) / 2, base), (pr, (ry0 + ry1) / 2, base)),
        over=(_open_over(dims, "over its left tab", pl - half, ty0, left, ty1, plate, plate), _open_over(dims, "over its right tab", right, ry0, pr + half, ry1, plate, plate)),
        pry=pry,
        snap=dims.bar_snap,
        arms=(0.0, 1.0, 0.0),
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def cover_hook(n: int, ab, kb, place: tuple[float, float], opening: float, foot_y: tuple[float, float], hook: BarHook = BarHook()) -> BarSpec:
    """The hook for hole n in front of the cover (hole 10 is under the keyboard's cables' film, no room for the cover): a foot in the
    cover's underside, on the board (foot_y: from, to), a neck forward from it under the film, then stem and arm as the others'. The neck is
    half as wide as the foot: the foot can't slide out to the front."""
    right, rear, top = place[0] + hook.thick / 2, place[1] + opening - hook.clear, _rear_strip(kb)[0] - hook.lip - hook.play
    board, z, front = _placed(ab, ab.part.board).max.Z, hook.floor + hook.arm, rear - hook.stem
    foot = box("foot", right - hook.bar_foot[0], foot_y[0], right, foot_y[1], board + 0.15, top)
    return BarSpec(
        ab.name,
        name=f"keyboard: cover hook {n}",
        blocks=(foot, box("neck", right - 2.0, front, right, foot_y[0] + 0.1, board + 0.6, top), box("stem", right - hook.thick, front, right, rear, top - 0.1, z),
                box("arm", right - hook.thick, rear - 0.1, right, rear + hook.reach, hook.floor, z)),
        pocket=(foot,),  # inside the board's room: nothing more
        print_up=(-1.0, 0.0, 0.0),
    )  # fmt: skip


def channels(dims: Dims, kb, cb, ab, battery, bar: BarSpec, up, front: float, bottom: float) -> tuple[tuple[str, Prism], ...]:
    """The cuts (see the module docstring), in K. front: y of the keyboard's plate's room's front: the keyboard's cables'
    room goes that far (and on under the palm rest). bottom: z of the case's underside."""
    plate, _ = _rear_strip(kb)
    into = plate + 0.1  # 0.1 into the keyboard's room: no faces on each other
    c1 = _ffc_way(cb, "FP243A")[1]
    board, a = _placed(cb, cb.part.board), _placed(ab, ab.part.board)
    room = cb.keepout(up, pockets=False)
    c = room.bounding_box()
    way = c.min.Y + sum(m.vector[1] for m in cb.removal if isinstance(m, Slide))  # the CB's way's front
    floor = bar.snaps[0][2]
    hx0, hx1 = (f(x for x, _ in battery.hole.points) for f in (min, max))
    slab = room & Box(400.0, 400.0, 0.1).moved(Location((0.0, 0.0, floor - 0.2)))
    deep = slab.bounding_box().min.X  # the deeper floor under the board's bottom box
    flat = box("flat bay", hx1 - 0.2, way, deep + 0.1, c.min.Y + BAR_GAP, floor, into)
    # over the AB's rear edge, straight across the notch in it (a crumb of case was left in it): down to its room's floor
    s = _placed(ab, ab.part.keepout(pockets=False))
    # the CB's cables' run: under the bar, on to the right, up to the CB's bar; its floor the AB's room's
    ffc = box("FFC cables' run", hx0, a.max.Y + BOARD.side - BAR_GAP, c1 + 1.0, c.min.Y - dims.cb_bar_depth - BAR_GAP, s.min.Z, into)
    behind = box("the adapter board's rear edge", s.min.X, a.max.Y - 4.0, s.max.X, a.max.Y + AB_SLIDE + BOARD.side, s.min.Z, into)
    plug = next(r for r in cb.part.regions(up=cb.up(up)) if "battery plug" in r.labels)
    p, at = plug.area.bounding_box(), cb.at.position
    rear, low, high = p.max.Y + at.Y, board.max.Z + BAR_GAP + 0.2, board.max.Z + plug.height + PICOBLADE_OVER
    if battery.part.cable_out in ("end", "rear"):
        rear = max(rear, cable_exit_y(dims, battery.part) + dims.cable_slot[0] / 2 + 0.5)
    cable = box("battery cable", hx1 - 0.3, c.min.Y, c.min.X + 1.5, rear, low, high)
    r = dims.cable_edge
    edge = _extruded(box("edge", hx1 - 0.1, c.min.Y, hx1 + r, rear, low - r, low)) - Pos(hx1 + r, (c.min.Y + rear) / 2, low - r) * Cylinder(r, rear - c.min.Y + 2.0, rotation=(90, 0, 0))
    picoblade = picoblade_room(cb, up, p.min.Y + at.Y, high)
    return (("flat bay", flat), ("FFC cables' run", ffc), ("battery cable", cable), ("PicoBlade", picoblade), ("battery cable: its floor's edge", edge), ("the adapter board's rear edge", behind), *ab_front(kb, ab, front),
            *cables_room(kb, ab, front, bottom))
