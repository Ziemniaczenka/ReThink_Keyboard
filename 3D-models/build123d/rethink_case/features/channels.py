"""Room between the parts: the FFC cables' and the battery cable's channels, the flat bay, the ceilings over the
adapter board, the drain slots."""

from build123d import Pos

from rethink_case.case import BAR_GAP
from rethink_case.clearance import KEYBOARD
from rethink_case.features.battery import cable_exit_y
from rethink_case.features.common import _block, _extruded, _ffc_way, _lip_front, _placed
from rethink_case.features.dims import Dims
from rethink_case.keyboard import Prism, box, rounded
from rethink_case.moves import Slide


def drains(dims: Dims, kb, cutouts) -> tuple[tuple[str, Prism], ...]:
    """The drain slots (user, Dec 17): where the plate's rim is cut away at its front edge (`cutouts`: x0, x1, the edge's y, in K), the water runs
    forward over the edge, then down: a slot from dims.drain[1] under the plate to dims.drain[2] into the front wall, straight
    down through the case's floor, up to the plate's top. The lip over it stays: not seen from the top."""
    wider, under, into = dims.drain
    top = _block(kb, "plate").z1
    return tuple(
        (f"drain, {side}", rounded(f"drain, {side}", x0 - wider, edge - KEYBOARD.side - into, x1 + wider, edge + under, -30.0, top, 99.0))
        for side, (x0, x1, edge) in zip(("left", "right"), sorted(cutouts))
    )


def channels(dims: Dims, kb, cb, ab, battery, base: float, bottom: float, up, floor: float, way: float, deep: float) -> tuple[tuple[str, Prism], ...]:
    """The FFC cables from the AB's rear edge to the CB's front: under the AB bar's cutout, then a tunnel under
    the plate and the CB bar down to dims.ffc_floor over the underside (user, Dec 10: room for them under the bars;
    Dec 11: under the CB bar too). The flat bay
    between the battery's hole and the CB's room (user, Dec 10): its floor at `base` (the CB bar's underside),
    the CB's room's wall as high as the board (it holds it), open up into the keyboard's room. The battery
    cable's channel from the flat bay (the envelope's notch opens into it) back to the CB's battery connector,
    over the wall beside the board. The AB's ceiling one level (user, Dec 10: no 2 steps to support; Dec 13: over
    its front edge too, dims.ab_lip): as high as its way out's room (Bay.rooms), as wide as the room
    over the board; where the keyboard's plate is over its front edge, open up into the keyboard's room (user, Dec
    11: one rectangle, no jog). The battery cable's channel as high as the CB's battery plug's box (one ceiling). The rooms with the
    gaps for the printer's `up` (in K). User, Dec 17: the battery cable's channel back as far as the slot in the
    envelope's right end (a cell whose cable leaves its end: Framework's). User, Dec 18: the cable's channel back only
    as far as the PicoBlade's room (the slot in line with the plug). The flat bay (user, Dec 18: it was a mess of
    floors and walls) one floor at `floor` (the battery bar's underside: its right end lies on it, the CB bar
    stands on it) between the hole and the CB: from `way` (the CB's way's front) back to the board's room's front,
    as far right as the deeper floor under the board's bottom box (`deep`, x); no wall in front of the board. Beside
    the board the battery cable's channel's floor (user, Dec 18: from the board's front, it was from y -0.5): the
    CB's room's wall as high, beside all of the board."""
    from build123d import Box, Cylinder, Location, extrude

    (c0, c1), (d0, d1) = _ffc_way(ab, "FH34SRJ"), _ffc_way(cb, "FP243A")
    a, c = _placed(ab, ab.part.board), cb.keepout(up, pockets=False).bounding_box()
    # all the way to the CB's room (user, Dec 11: under the CB bar too), just short of the ledge under its front edge
    ffc = box("FFC cables", min(c0, d0), a.max.Y + 1.0, max(c1, d1), c.min.Y - 0.05, bottom + dims.ffc_floor, 0.1)
    hx1 = max(x for x, _ in battery.hole.points)
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor
    # in front of the board (into the hole: no faces on each other), into the CB's way, to where the floor under the
    # board's bottom box goes deeper, or on to the FFC tunnel if less than dims.min_block of case would stand between them
    # (user, Dec 18: a block 1.6 x 2.0 at x 46.9..48.5, y -30.65..-28.65). Back to the CB bar's pocket's rear
    # (BAR_GAP behind the board's room's front; user, Dec 18: the channel's step 0.1 in front of the pocket's wall)
    t0 = min(c0, d0)
    right = t0 + 0.1 if 0 < t0 - deep < dims.min_block else deep + 0.1
    flat = box("flat bay", hx1 - 0.2, way, right, c.min.Y + BAR_GAP, floor, strip + 0.1)
    plug = next(r for r in cb.part.regions(up=cb.up(up)) if "battery plug" in r.labels)  # with the connector
    p, at = plug.area.bounding_box(), cb.at.position
    board_top = _placed(cb, cb.part.board).max.Z
    # the lip over the keyboard's rear strip: its underside is the strip's room swept along the keyboard's way out
    # (the 5° turn), sloped. Level at its highest from the battery cable's channel to the strip room's right end, the
    # PicoBlade's room and the cable's channel up to it: one ceiling, one bridge (user, Dec 15: the slope and the
    # PicoBlade's ceiling 0.45 under it drooped on the printed crop)
    lip = _lip_front(kb)
    z0, z1 = strip + 1.0, kb.spec.lip_top - 0.5  # under the lip's top (the keyboard's way out is over it)
    # to the strip room's right end (Dec 15: a step at the CB room's end showed a round's end)
    lx0, lx1 = hx1 - 0.3, (kb.keepout(up=up) & Box(600.0, 0.1, z1 - z0).moved(Location((0.0, lip + 0.1, (z0 + z1) / 2)))).bounding_box().max.X
    swept = kb.keepout(up=up) & Box(lx1 - lx0, 0.1, z1 - z0).moved(Location(((lx0 + lx1) / 2, lip + 0.1, (z0 + z1) / 2)))
    level = swept.bounding_box().max.Z  # the slope's highest: at the lip's front
    slope = kb.keepout(up=up) & Box(lx1 - lx0, 10.0, 0.6).moved(Location(((lx0 + lx1) / 2, lip + 5.0, level - 0.35)))
    back = max(y for _, y in _block(kb, "rear strip").points) + KEYBOARD.side  # the strip's room's rear: the slope's end
    lip_back = min(slope.bounding_box().max.Y, back)
    lip_flat = box("under the lip, level", lx0, lip - 0.1, lx1, lip_back, z0, level)
    px0, px1 = p.min.X + at.X, p.max.X + at.X
    # with the room behind it to the board's rear edge (as high as the plug's box: BoardSpec.rear_wall)
    tall = cb.keepout(up, pockets=False) & Box(px1 - px0 - 0.2, 40.0, 0.2).moved(Location(((px0 + px1) / 2, p.max.Y + at.Y + 20.0, board_top + plug.height - 0.2)))
    py1 = tall.bounding_box().max.Y if tall is not None and tall.volume > 1e-6 else p.max.Y + at.Y
    py0 = p.min.Y + at.Y
    py0 = lip_back if 0 < py0 - lip_back < 0.5 else py0  # from the level cut's end (user, Dec 18: a 0.1 ledge, y 1.65..1.75)
    picoblade = box("PicoBlade, as high as the lip", px0, py0, px1, p.max.Y + at.Y + 0.05, board_top, level)
    if tall is not None and tall.volume > 1e-6:  # behind the plug: the board's room's own outline there, so the CB's
        # rear lip stays where it is (user, Dec 20: lips at the corners only; the room went back to the board's edge
        # beside the lip and took it)
        full = cb.keepout(up, pockets=False) & Box(px1 - px0, 40.0, 0.2).moved(Location(((px0 + px1) / 2, p.max.Y + at.Y + 20.0, board_top + plug.height - 0.2)))
        foot = [f for f in full.faces() if f.normal_at().Z < -0.9]  # all its width (tall is 0.1 in from each side)
        picoblade = _extruded(picoblade) + [Pos(0, 0, board_top - f.center().Z) * extrude(f, amount=level - board_top, dir=(0, 0, 1)) for f in foot]
    # as high as the plug's box: one ceiling over both (user, Dec 11: two levels 0.3 apart printed as two bridges)
    # as far back as the PicoBlade's room beside it (user, Dec 18: one wall): where the channel overlaps the board's
    # room (x up to c.min.X + 1.5), to the CB's rear lip (user, Dec 20: at the corners only, the left one here)
    beside = cb.keepout(up, pockets=False) & Box(1.4, 40.0, 0.2).moved(Location((c.min.X + 0.75, p.max.Y + at.Y + 20.0, board_top + plug.height - 0.2)))
    rear = beside.bounding_box().max.Y if beside is not None and beside.volume > 1e-6 else py1
    if battery.part.cable_out in ("end", "rear"):  # out of the envelope's right end: as far back as its slot, and 0.5
        rear = max(rear, cable_exit_y(dims, battery.part) + dims.cable_slot[0] / 2 + 0.5)
    cable = box("battery cable", hx1 - 0.3, c.min.Y, c.min.X + 1.5, rear, base + 0.2, level)  # beside all of the board
    k = ab.keepout(up).bounding_box()
    # clear of the AB room's faces (OCCT got faces lying on each other wrong: a self-intersection): 0.5 in from its
    # sides (a ledge over the board's side edges), 1.0 in from its rear, one layer over its top when lifted. Its
    # corners square: a ceiling (user, Dec 11: it bridges better). From the board's top + 0.05 and over its front
    # edge, as the two cuts there (user, Dec 19: it started at the top itself and dims.ab_lip back: 0.05 steps and slivers
    # at y -141.045, x 2.7..3.15 and 83.55..84)
    x0, x1, ceiling = k.min.X + 0.5, k.max.X - 0.5, ab.rooms[0].z1  # one ceiling with its way out's (user, Dec 21)
    # from 0.1 under the board's top (outside its room only the case in front of it and at its front corners feels it; user,
    # Dec 21: 0.05 over it, the FFC guide's room left ledges 0.2 wide, 0.05 deep)
    over = box("over the adapter board", x0, k.min.Y - 0.05, x1, k.max.Y - 1.0, a.max.Z - 0.1, ceiling)
    top = next(r for r in ab.part.regions(up=ab.up(up)) if r.side == "top" and r.pocket is None).area.bounding_box()
    t0 = top.min.X + ab.at.position.X - 0.05  # just past its parts' room
    # over its front edge one rectangle as wide as the room over it (user, Dec 11: the slicer's bridge had a jog):
    # where the keyboard's plate is over the edge, open up into the keyboard's room (the case there was a thin flap
    # under the plate, thinned away along the AB parts' slanted outline)
    plate = _block(kb, "plate")
    lip_y = k.min.Y + dims.ab_lip / 2
    kx = (plate.face() & Box(400.0, 0.2, 2.0).moved(Location((0.0, lip_y, 0.0)))).bounding_box().max.X + KEYBOARD.side
    under = box("under the keyboard over the adapter board's front", t0, k.min.Y - 0.05, kx, k.min.Y + dims.ab_lip + 0.5, a.max.Z - 0.1, plate.z0 - KEYBOARD.floor + 0.1)
    front = box("over the adapter board's front", kx - 0.1, k.min.Y - 0.05, x1, k.min.Y + dims.ab_lip + 0.5, a.max.Z - 0.1, ceiling)
    # the edge where the cable's channel's floor drops into the battery's hole rounded (user, Dec 21: it pinched the cable)
    r, xh, zf = dims.cable_edge, hx1, base + 0.2
    edge = _extruded(box("edge", xh - 0.1, c.min.Y, xh + r, rear, zf - r, zf)) - Pos(xh + r, (c.min.Y + rear) / 2, zf - r) * Cylinder(r, rear - c.min.Y + 2.0, rotation=(90, 0, 0))
    found = [("FFC cables", ffc), ("flat bay", flat), ("battery cable", cable), ("under the lip, level", lip_flat), ("PicoBlade", picoblade), ("over the adapter board", over),
             ("battery cable: its floor's edge", edge), ("over the adapter board's front", front), ("under the keyboard over the adapter board's front", under)]
    # beside the AB's room (and its way back to the bar's pocket): where one of the keyboard's blocks goes down beside
    # it (under the board's top) with less than dims.min_block of case between their rooms, that case goes, down to the
    # block's room's floor (user, Dec 19: a wall 1.1 thick at x 1.0..2.1, y -109.45..-81.05, between the TrackPoint
    # shield's legs' room and the AB's). Only the nearest block where several are (the TrackPoint inside its shield's
    # legs' room: two cuts on each other made the case take 10 minutes)
    rear = k.max.Y + dims.ab_out_back  # its room's rear: its way's end
    near = {-1: [], 1: []}  # side -> (gap, x from, x to, y0, y1, floor, name)
    for b in (b for b in (*kb.spec.blocks, *kb.spec.extras) if isinstance(b, Prism)):  # posts are round: not beside it
        xs, ys = [x for x, _ in b.points], [y for _, y in b.points]
        bx0, by0, bx1, by1 = min(xs) - KEYBOARD.side, min(ys) - KEYBOARD.side, max(xs) + KEYBOARD.side, max(ys) + KEYBOARD.side
        floor = b.z0 - KEYBOARD.floor
        ya, yb = max(by0, k.min.Y), min(by1, rear)
        if floor >= a.max.Z or yb <= ya:  # not down beside the board, or not beside its room
            continue
        for side, xa, xb in ((-1, bx1, k.min.X), (1, k.max.X, bx0)):  # the block left of the room, right of it
            if 0 < xb - xa < dims.min_block:
                near[side].append((xb - xa, xa, xb, ya, yb, floor, b.name))
    for side, blocks in near.items():
        kept = []
        for gap, xa, xb, ya, yb, floor, bname in sorted(blocks):  # the nearest first; one further away only where
            if any(y0 <= ya and yb <= y1 for *_, y0, y1, _, _ in kept):  # none nearer is
                continue
            kept.append((gap, xa, xb, ya, yb, floor, bname))
            name = f"between the adapter board and {bname}"
            found.append((name, box(name, xa - 0.1, ya, xb + 0.1, yb, floor, plate.z0 - KEYBOARD.floor)))
    return tuple(found)


def strip_open(strip, places, cb, bottom: float, up) -> tuple[tuple[str, Prism], ...]:
    """Where a strip's slot (legs.Strip, along X with its middle at each of `places`) lies under one of the board's
    pockets (the CB's USB-C) with less case between them than the strip's ceiling: open (user, Dec 21: no floor needed
    there; it would be one layer)."""
    found = []
    top = bottom + strip.room_top
    for k, (x, y) in enumerate(places, 1):
        half, w = strip.length / 2 + strip.tab + strip.end_gap, strip.width / 2 + strip.side_gap
        for name, pocket in cb.pockets(up).items():
            b = pocket.bounding_box()
            front = b.min.Y + sum(m.vector[1] for m in cb.removal if isinstance(m, Slide))  # its way out
            x0, x1, y0, y1 = max(b.min.X, x - half), min(b.max.X, x + half), max(front, y - w), min(b.max.Y, y + w)
            if x0 < x1 and y0 < y1 and top - 0.05 < b.min.Z < top + strip.ceiling:
                label = f"{name} over the rear strip {k}"
                found.append((label, box(label, x0, y0, x1, y1, top - 0.1, b.min.Z + 0.1)))
    return tuple(found)
