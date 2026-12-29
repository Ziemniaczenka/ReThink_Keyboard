"""The control board's panels and the switch slider (see features/__init__.py)."""

import math

from build123d import Pos

from rethink_case.case import BAR_GAP, BarSpec
from rethink_case.clearance import BOARD
from rethink_case.features.common import _along, _board_edge, _extruded, _grown, _knob, _placed, _rear_strip, _through_y, _turned_bounds, _xz_plate
from rethink_case.features.dims import Dims
from rethink_case.keyboard import Prism, box, rounded
from rethink_case.logo import Logo, logo_faces
from rethink_case.printing import INTO


def control_board_top_panel(dims: Dims, kb, bay, rear: float, x0: float, x1: float) -> BarSpec:
    """A rounded island in the case's top behind the keyboard, over the CB's right end, x0..x1 (user, Dec 10: as
    long as the rear panel). The status LEDs' windows: one block under the panel, a tunnel in it down to each
    LED (walls between them: no light from one to the next), through a big hole in the case; each tunnel's top a
    translucent cap (a second material). The button over the tact switch: a square with round corners (user,
    Dec 11: bigger, fillets) in a slot, hung on 4 bridges from its corners, dims.button_spread from X (user, Dec 10: about 1 wide;
    Dec 28: a wider X), at the panel's underside in pockets under its top skin: not on the bed (it prints on its top
    face) and they don't show. Its
    plunger goes down through a small hole to the switch; the button and its bridges start dims.button_stop over the panel's
    underside (a recess in it), so the case's flat top under the panel stops it before it presses the switch too
    hard (user, Dec 15: the case's lower level moved into the panel). One M snap at its right end, about the middle
    of its depth (user, Dec 10), level with the button; a tongue at its left end goes under the case's top. It goes on after the CB and
    the rear panel: tilted dims.top_tilt_in, the tongue first, then the right end pressed down: the holes for the tunnels
    and the plunger take the turn, dims.tunnel_hole and dims.plunger_hole round them. The logo (dims.logo_panel) grooved into its top, left of the windows.
    Its pocket dims.top_land behind the rear strip's room (user, Dec 13: the lip between the keyboard's opening and the
    pocket stood on 0.1 of case)."""
    from build123d import Kind, RectangleRounded, extrude, offset

    top, part = kb.spec.lip_top, bay.part
    z0 = top - dims.top_panel
    # dims.top_land behind the rear strip's room (user, Dec 13: the lip in front of the panel stood on 0.1 of case), its pocket
    y0 = _rear_strip(kb)[1] + dims.top_land + BAR_GAP  # its pocket BAR_GAP bigger
    y1 = rear - dims.panel_edge - dims.panel_inset - dims.top_wall
    yc = (y0 + y1) / 2
    leds = [(bay.at * part.datums[f"led_{i}"]).position for i in range(1, 5)]
    switch = (bay.at * part.datums["button"]).position  # the tact switch's top
    small = next(e for e in part.extras if e.name == "small parts (top)")
    bottom = _placed(bay, part.board).max.Z + small.height + BOARD.side  # the tunnels end over the small parts
    w, cap, wall = dims.led_window
    tunnels = rounded("tunnels", leds[0].X - w / 2 - wall, leds[0].Y - w / 2 - wall, leds[-1].X + w / 2 + wall, leds[-1].Y + w / 2 + wall, bottom, z0 + 0.1, wall)
    zb = z0 + dims.button_stop  # the button's underside and the bridges'
    plunger = box("plunger", switch.X - dims.plunger[0] / 2, switch.Y - dims.plunger[0] / 2, switch.X + dims.plunger[0] / 2, switch.Y + dims.plunger[0] / 2, switch.Z + dims.plunger[1], zb + 0.1)
    side, slot, fr = dims.button
    width, thick, length = dims.button_bridge
    bx, by = switch.X, yc  # the button in the middle of the panel's depth (user, Dec 21; the plunger 0.5 in front of its middle)
    h = side / 2
    button = (Pos(bx, by, 0) * RectangleRounded(side, side, fr)).faces()[0]
    around = offset(button, slot, kind=Kind.ARC).faces()[0]  # the slot's outline: its arcs round the button's
    mid = h - fr + fr / math.sqrt(2)  # the middle of a corner's arc, from the button's middle along X and Y

    def prism(face, za, zb):
        return Pos(0, 0, za) * extrude(face, amount=zb - za)

    ring = prism(around, z0 - 1.0, top + 1.0) - prism(button, z0 - 2.0, top + 2.0)
    pockets, bridges, legs = [], [], []
    a = math.radians(dims.button_spread)

    def inside(edge: float, wide: float, least: float) -> float:
        """How far in from a corner's arc's middle a bar `wide` starts: its corner 0.05 inside a square's side `edge` from the
        middle (user, Dec 29, 2026: 0.04 past it, the pockets and the bridges left faces 0.04 wide there)."""
        return max(least, (mid + wide / 2 * math.cos(a) - edge + 0.05) / math.sin(a))

    into_slot, into_button = inside(h + slot, width + 2 * slot, slot), inside(h, width, 0.5)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # from the middle of each corner's arc, out at dims.button_spread from X
        mx, my, d = bx + sx * mid, by + sy * mid, (sx * math.cos(a), sy * math.sin(a))
        end = (mx + d[0] * (slot + length), my + d[1] * (slot + length))
        start = (mx - d[0] * into_slot, my - d[1] * into_slot)  # inside the slot's outline: no thin wall between the two
        legs.append((start, end))
        pockets.append(_along(start, end, width + 2 * slot, z0 - 1.0, top - dims.button_skin) - prism(button, z0 - 2.0, top + 2.0))  # the button whole
        bridges.append(_along((mx - d[0] * into_button, my - d[1] * into_button), (end[0] + d[0] * 0.3, end[1] + d[1] * 0.3), width, zb, zb + thick))
    # the button's travel: a recess in the panel's underside under it and its bridges, dims.button_stop deep (user, Dec 15: was a
    # lower level in the case; the case's flat top under the panel stops it)
    under = prism(around, z0 - 1.0, zb)
    travel = under + [_along(start, end, width + 2 * slot, z0 - 1.0, zb) for start, end in legs]
    # the pin: its socket beside the CB's room, in front of the rear panel's, about level with the button (Dec 13:
    # the panel's middle, 0.7 further back, clipped the button's lower level then; Dec 15: 0.5 forward, clear of the
    # rear panel's socket, its face 0.7 nearer now)
    px, py = x1 - dims.pin_tab - 0.75, by - 0.5
    tl, tt = dims.top_tongue
    # the holes: dims.tunnel_hole round the tunnels' block and the plunger, turned about the tongue up to dims.top_tilt_in, the right end
    # up. The tunnels': a box round every angle (user, Dec 19: 5 turned copies left steps under 0.1 at the pocket's
    # floor, x 122.4..124, y 6.5..12.7; a hull of every angle slivered on the CB room's ceiling); square seen from
    # above, over the pocket's floor in the pocket. The plunger's: a plain box, dims.plunger_hole round it (user, Dec 29, 2026; copies
    # turned by 1.5 to 6 left faces 0.05 wide): it is out of the hole at 2 degrees, its foot 0.07 to the right by then
    plunger_hole = box("plunger's hole", *_grown(plunger, dims.plunger_hole))
    holes = [_extruded(box("tunnels' hole", *_turned_bounds(_grown(tunnels, dims.tunnel_hole), (x0, z0 + tt), dims.top_tilt_in))),
             _extruded(plunger_hole)]
    # the peg (dims.peg; user, Dec 20): down from the underside near the tongue; its hole round every angle it tilts in
    ps, pg, pa = dims.peg
    pl, under = dims.top_peg
    peg = box("peg", x0 + pa - ps / 2, yc - ps / 2, x0 + pa + ps / 2, yc + ps / 2, z0 - pl, z0 + 0.1)
    # by while it is in it, down to `under` over the CB's room (user, Dec 21: a floor again)
    low = _cb_ceiling(bay) + under
    into = math.degrees(math.asin((z0 - low) / (pa - ps / 2)))  # its left edge out of the hole
    px0, py0, px1, py1, _, _ = _turned_bounds((*_grown(peg, pg)[:4], low, z0), (x0, z0 + tt), into)
    peg_hole = box("peg's hole", px0, py0, px1, py1, low, z0 + 0.01)
    free = (x0 + dims.panel_round, leds[0].X - w / 2 - wall - dims.tunnel_hole - dims.panel_round)  # the logo: between the panel's rounded left
    tall = logo_faces(1.0).bounding_box().size.Y  # end and the windows' hole in the case; its height per mm of width
    width = min(dims.logo_panel, free[1] - free[0], (y1 - y0 - 2 * dims.logo_edge) / tall)
    logo = (Logo(sum(free) / 2, yc, width).cut(top),) if dims.logo_panel > 0 and width > 5.0 else ()
    return BarSpec(
        bay.name,
        name="control board: top panel",
        blocks=(
            rounded("plate", x0, y0, x1, y1, z0, top, dims.panel_round),
            box("tongue", x0 - tl, yc - 2.5, x0 + 0.5, yc + 2.5, z0, z0 + tt),  # under the case's top (its pocket dims.tongue_slot
            # bigger: BAR_GAP)
            tunnels,
            plunger,
            peg,
        ),
        cuts=(
            *(rounded(f"tunnel {i}", p.X - w / 2, p.Y - w / 2, p.X + w / 2, p.Y + w / 2, bottom - 1.0, top + 1.0, 0.8) for i, p in enumerate(leds, 1)),
            (ring + pockets + travel) - bridges - _extruded(plunger),  # the slot round the button, the bridges'
            # pockets, the button's travel under it: the bridges and the plunger left
            *logo,  # grooved into its top (dims.logo_panel)
        ),
        windows=tuple(rounded(f"cap {i}", p.X - w / 2, p.Y - w / 2, p.X + w / 2, p.Y + w / 2, top - cap, top, 0.8) for i, p in enumerate(leds, 1)),
        room=(
            holes[0] + holes[1],
            peg_hole,
            # dims.tongue_sag more over the tongue (its pocket's ceiling is an overhang: user, Dec 16)
            box("over the tongue", x0 - tl - BAR_GAP, yc - 2.5 - BAR_GAP, x0, yc + 2.5 + BAR_GAP, z0 + tt + BAR_GAP - 0.01, z0 + tt + BAR_GAP + dims.tongue_sag),
        ),
        # it prints on its top face: the tongue, past the plate's end, hangs over the bed (user, Dec 15: enforcers)
        supports=(box("under the tongue", x0 - tl, yc - 2.5, x0, yc + 2.5, z0 + tt - INTO, top),),
        edges=(plunger_hole,),  # sagging, they held the button down (user, Dec 29, 2026)
        # the notch to lift it by: beside its right end (the snap's), in the middle of its depth (user, Dec 16; was in
        # front of the socket), below its underside
        pry=(box("notch", x1 - 0.05, yc - dims.pry[0] / 2, x1 + dims.pry[1], yc + dims.pry[0] / 2, z0 - dims.pry[2], top + 0.1),),
        snaps=((px, py, z0),),
        snap=dims.panel_snap,
        arms=(1.0, 0.0, 0.0),  # the socket's block's short side along X: close to the CB's room
        socket="case",
        print_up=(0.0, 0.0, -1.0),
        lifts=False,  # the tongue: it tilts out
    )


def _switch(bay):
    """The slide switch's knob (the datum: the middle of its end) and the rear of the switch's body (y), in K."""
    knob = (bay.at * bay.part.datums["slide_switch"]).position
    body = max(_placed(bay, c.shape).max.Y for c in bay.part.components if c.label.startswith("MSBR-1"))
    return knob, body


def _rear_row(bay) -> float:
    """The z of the USB-C opening and the RGB window: the middle of the USB-C receptacle's mouth."""
    usb = next(c for c in bay.part.components if c.label.startswith("UB227"))
    return _mouth_z(bay, usb)


def _slider_reach(dims: Dims) -> float:
    """From the handle's middle to its slot's edge."""
    return dims.handle[0] / 2 + 0.25


def _slider_x(dims: Dims, bay) -> tuple[float, float]:
    """The slider's body at rest, along X (user, Dec 10: it covers the slot, dims.slider_cover past both its ends, at both ends
    of its travel)."""
    knob, _ = _switch(bay)
    half = dims.switch_travel + _slider_reach(dims) + dims.slider_cover
    return knob.X - half, knob.X + half


def control_board_rear_panel(dims: Dims, kb, bay, rear: float, z0: float, z1: float, x0: float, x1: float) -> BarSpec:
    """A rounded island in the case's rear face behind the CB (user, Dec 10: the sketch; as long as the top panel),
    dims.rear_panel thick in a recess; the case's wall in front of it has the openings. The USB-C opening (the
    prototype's: the plug's shell goes in, the overmold stays outside; flared outside, a recess round it for the
    overmold) and the RGB LED's window (a rounded square, its outer dims.rgb_cap a translucent cap: a second material; a
    tunnel as big in the case brings the light from the LED) in a row at the USB-C's mouth; the slot for the
    slider's round handle in the middle of the panel's height (a frame all round it), chamfered outside. Its
    right end: an M snap, the pin on it pointing forward into a socket beside the CB's room. Its left end: a
    tongue on its inner face under the recess's end (over the CB's room there's no room for a socket any more: the
    board higher, the top panel's pocket over it). It goes on after the slider (moved to its USB-C end): turned
    dims.rear_turn_in (the right end out), the left end in, slid left (the tongue under the case), the right end pressed
    in. Printed on its rear face (the pin and the tongue stand).

    Dec 15 (user: 2.0 thick, no case wall in front of it): the plate dims.rear_panel thick, its inner face just behind the
    USB-C's room; under the CB's ceiling a filler on it goes on in to the board's room (the wall behind the board,
    BOARD.side from its edge) but where the slider's channel is and under BAR_GAP over the USB-C's room (the recess
    inside). Dec 16 (user): the filler over the USB-C too; the tongue the filler going on left, flat with the CB
    room's rear wall, in the middle of the panel's height, dims.tongue_slot round it; the notch to lift it by (dims.pry) at its right
    end."""
    from build123d import Box, Location

    part = bay.part
    b = _placed(bay, part.board)
    room = bay.at * part.keepout(pockets=False)
    wall = b.max.Y + BOARD.side  # the board's room's rear: the filler's face
    face = rear - dims.rear_panel  # the plate's inner face: the recess's floor, where the pin starts
    knob, _ = _switch(bay)
    u, rgb = (bay.at * part.datums["usb_c"]).position, (bay.at * part.datums["rgb_led"]).position
    hz, hs = _rear_row(bay), (z0 + z1) / 2  # the row; the handle's middle
    xr = x1 - 3.5  # the M pin: its socket beside the CB's room
    plate = _xz_plate(x0, x1, z0, z1, face, rear, dims.panel_round)
    # the filler: from the plate in to the board's room, as high as the plate, over the room's length; not where
    # the room goes on behind the board (the USB-C) nor the slider's channel
    r = room.bounding_box()
    whole = bay.at * part.keepout()  # with the USB-C's pocket under the board; behind the wall: the USB-C's piece only
    pieces = (whole & Box(r.size.X + 2.0, 10.0, 20.0).moved(Location((r.center().X, wall + 5.05, 0.0)))).solids()
    behind = next(p.bounding_box() for p in pieces if p.bounding_box().min.X <= u.X <= p.bounding_box().max.X)
    xa, xb = _slider_x(dims, bay)
    # the gaps: the slider's channel, the USB-C's room; a filler BAR_GAP short of each (its pocket up to the gap: not
    # over the channel's ceiling, no case between it and the room behind the USB-C)
    gaps = sorted([(xa - 0.25, xb + dims.switch_travel + 0.25), (behind.min.X, behind.max.X)])
    end, spans, at = min(x1, r.max.X - 0.05), [], x0
    for g0, g1 in gaps:
        spans.append((at, g0 - BAR_GAP))
        at = g1 + BAR_GAP
    spans.append((at, end))
    # one piece as high as the plate (user, Dec 20: one ceiling over the recess), its outer corners round as the
    # plate's (it prints on the plate: nothing past the plate's round corner); the slider's gap up to dims.slider_guide over its
    # body (user, Dec 20: its top guide), the USB-C's up to BAR_GAP over its room (user, Dec 16)
    filler = _xz_plate(x0, end, z0, z1, wall, face + 0.05, dims.panel_round)
    usb = behind.max.Z + BAR_GAP
    reach = _slider_reach(dims)
    guide = (z0 + z1) / 2 + reach + dims.slider_cover + dims.slider_guide  # the slider's body's top (switch_slider: high) and dims.slider_guide
    sa, sb = xa - 0.25 - BAR_GAP, xb + dims.switch_travel + 0.25 + BAR_GAP  # the slider's gap
    filler -= _extruded(box("slider's gap", sa, wall - 1.0, sb, face + 1.0, z0 - 1.0, guide))
    filler -= _extruded(box("USB-C's gap", behind.min.X - BAR_GAP, wall - 1.0, behind.max.X + BAR_GAP, face + 1.0, z0 - 1.0, usb if z1 - usb > 0.4 else z1 + 1.0))
    # the peg (dims.peg, dims.rear_peg; user, Dec 20, 21): forward from the filler near the tongue, in the middle of the
    # panel's height, a wedge seen from above
    ps, pg, pa = dims.peg
    short, long, leans = dims.rear_peg
    pa0, pa1 = x0 + pa - ps / 2, x0 + pa + ps / 2
    peg = Prism("peg", ((pa0, wall + 0.1), (pa0, wall - short), (pa1 - leans, wall - long), (pa1, wall + 0.1)), hs - ps / 2, hs + ps / 2)
    mouth = wall - BAR_GAP  # the pocket's wall; the hole the peg's outline, pg round it
    peg_hole = Prism("peg's hole", ((pa0 - pg, mouth + 0.05), (pa0 - pg, wall - short - pg), (pa1 - leans + pg, wall - long - pg), (pa1 + pg, mouth + 0.05)),
                     hs - ps / 2 - pg, hs + ps / 2 + pg)
    outline = _xz_plate(x0 - BAR_GAP, x1 + BAR_GAP, z0 - BAR_GAP, z1 + BAR_GAP, wall - 1.0, face + 0.1, dims.panel_round + BAR_GAP)
    w = dims.rgb_window
    window = (rgb.X, hz, w, w, 0.6)
    tl, tt, th = dims.rear_tongue
    zt = hs  # the middle of the panel's height (the snap's at its other end)
    slide = tl + dims.tongue_slot  # it slides this far left: the tongue under the recess's left end
    # the filler going on left: its inner face the CB room's rear wall (user, Dec 16: flat with it)
    tongue = box("tongue", x0 - tl, wall, x0 + 1.0, wall + tt, zt - th / 2, zt + th / 2)
    slot = box("tongue's slot", x0 - tl - dims.tongue_slot, wall - dims.tongue_slot, x0 + 1.0 + slide + dims.tongue_slot, wall + tt + dims.tongue_slot, zt - th / 2 - dims.tongue_slot, zt + th / 2 + dims.tongue_slot + dims.tongue_sag)  # dims.tongue_sag more
    # over it: its ceiling is an overhang (user, Dec 16)
    cuts = [
        _through_y(u.X, hz, 8.5, 3.0, 1.2, face - 1.0, rear, flare=0.2),  # the prototype's: 8.5 x 3.0, 8.9 x 3.4 outside
        _through_y(*window, wall - 1.0, rear + 1.0),
        _through_y(knob.X + dims.switch_travel / 2, hs, 2 * reach + dims.switch_travel, 2 * reach, reach, face - 1.0, rear, flare=dims.handle[2], depth=dims.handle[2]),
    ]
    if dims.overmold:
        ow, oh, od = dims.overmold
        cuts.append(_through_y(u.X, hz, ow, oh, 2.0, rear - od, rear + 1.0))
    along, out, _ = dims.pry
    # at its right end (the snap's), in the middle of its height, through the plate only (user, Dec 16: the X+ side,
    # was under its bottom edge; not behind the plate: the snap's socket block is there, x to 144.2)
    pry = box("notch", x1 - 0.05, face, x1 + out, rear + 0.1, hs - along / 2, hs + along / 2)
    return BarSpec(
        bay.name,
        name="control board: rear panel",
        blocks=(plate, filler, tongue, peg),
        cuts=tuple(cuts),
        windows=(_through_y(*window, rear - dims.rgb_cap, rear),),
        room=(
            box("RGB light", rgb.X - w / 2, rgb.Y, rgb.X + w / 2, face + 0.1, hz - w / 2, hz + w / 2),  # as big as the window
            slot,
            peg_hole,
        ),
        pry=(pry,),
        # it prints on its rear face: the tongue, past the plate's end, hangs over the bed (user, Dec 15: enforcers)
        supports=(box("under the tongue", x0 - tl, wall + tt - INTO, x0, rear, zt - th / 2, zt + th / 2),),
        pocket=(
            _xz_plate(x0 - BAR_GAP, x1 + BAR_GAP, z0 - BAR_GAP, z1 + BAR_GAP, face, rear + 1.0, dims.panel_round + BAR_GAP),
            # the fillers' pockets inside the plate's outline (its round corners: no sliver where they meet)
            *(_extruded(box(f"filler {k}", a - BAR_GAP, wall - BAR_GAP, c + BAR_GAP, face + 0.1, z0 - BAR_GAP, z1 + BAR_GAP)) & outline for k, (a, c) in enumerate(spans) if c - a > 0.5),
            # behind the USB-C's room up to the plate: no sliver of case between them; up to the plate's pocket's top
            # (one ceiling, user Dec 20): the filler's pocket over it too
            box("behind the USB-C", behind.min.X, wall - BAR_GAP, behind.max.X, face + 0.1, behind.min.Z, z1 + BAR_GAP),
            # over the slider's channel: the filler's guide over it (the channel itself goes up to the CB's ceiling)
            box("over the slider", sa - BAR_GAP, wall - BAR_GAP, sb + BAR_GAP, face + 0.1, guide - BAR_GAP, z1 + BAR_GAP),
        ),
        snaps=((xr, face, hs),),
        snap=dims.panel_snap,
        insert=(0.0, -1.0, 0.0),
        arms=(1.0, 0.0, 0.0),
        socket="case",
        print_up=(0.0, -1.0, 0.0),
        lifts=False,  # it comes out to the rear
        floor=False,
    )


def _cb_ceiling(bay) -> float:
    """The z of the CB room's ceiling over the board's top parts (the tact switch's region)."""
    top = next(g for g in bay.part.regions() if g.side == "top" and any(n.startswith("SKRPAK") for n in g.labels))
    return _placed(bay, bay.part.board).max.Z + top.height


def rear_panel_left(dims: Dims, bay) -> float:
    """The rear panel's left end (the top panel's too): left of the slider's channel, room for its tongue."""
    xa, _ = _slider_x(dims, bay)
    return xa - 0.15 - 0.8 - 3.75 - 3.2


def _mouth_z(bay, usb) -> float:
    """The middle of the USB-C receptacle's mouth in z (its model's box also has the part over the board)."""
    from build123d import Box, Location

    u = (bay.at * bay.part.datums["usb_c"]).position
    cut = (bay.at * usb.shape) & Box(30, 0.05, 30).moved(Location((u.X, u.Y - 0.2, u.Z)))
    return cut.bounding_box().center().Z


def switch_slider(dims: Dims, kb, bay, rear: float, hs: float) -> BarSpec:
    """The slide switch's slider (user, Dec 10: the sketch): in a channel in the case behind the CB's rear edge
    (the case above and below it, the board in front, the rear panel behind keep it there), a fork in the
    board's notch round the switch's knob, a body dims.slider_body thick (user, Dec 23, 2026) in front of the rear
    panel that covers the panel's slot at both ends of its travel (no look inside), its corners rounded, a round handle
    at `hs` out through the slot, dims.handle[1] proud of the rear face, its end rounded. The fork dims.slider[0] behind the
    notch's edge, as high as the board's top (user, Dec 11: a gap to the board, and taller). dims.slider_ceiling over the
    fork, the body's channel up to the CB's ceiling (user, Dec 16) and into the rear panel's pockets, their corners square (user, Dec 11: the case's ceiling over them bridges; it mustn't lock them). It
    goes in from the rear after the CB (its fork slides onto the knob), before the rear panel. Printed on its left
    side."""
    knob, _ = _switch(bay)
    b = _placed(bay, bay.part.board)
    face = rear - dims.rear_panel
    reach = _slider_reach(dims)
    gap, r = dims.slider
    floor = _placed(bay, bay.part.keepout(pockets=False)).min.Z + BAR_GAP  # on the CB room's floor
    fa, fb = knob.X - 3.4, knob.X + 3.4  # the fork
    notch = _board_edge(bay, fa - 0.15, fb + 0.15 + dims.switch_travel)  # the board's edge all along the fork's travel
    low, high = min(floor, hs - reach - dims.slider_cover), hs + reach + dims.slider_cover
    xa, xb = _slider_x(dims, bay)
    # the fork behind the notch's edge; the body dims.slider_body thick, behind the board's edge all along its own travel
    front, edge = notch + gap, min(b.max.Y + gap, face - BAR_GAP - dims.slider_body)
    if edge < _board_edge(bay, xa - 0.3, xb + 0.3 + dims.switch_travel) + gap - 1e-6:
        raise ValueError(f"the slider's body, {dims.slider_body:g} thick, meets the board's edge")
    handle = _knob(knob.X, hs, dims.handle[0], face - BAR_GAP - 0.5, rear + dims.handle[1], dims.handle[3])
    travel = box("its travel", fa - 0.15, front - BAR_GAP, fb + 0.15 + dims.switch_travel, edge, floor - BAR_GAP, b.max.Z + dims.slider_ceiling)
    # its channel: into the rear panel's filler pockets at its ends, up to the CB's ceiling (user, Dec 16: the 0.1
    # walls between them don't print, the panel and the walls by the fork hold it; one overhang with the CB's ceiling)
    channel = box("its channel", xa - 0.3, edge - BAR_GAP, xb + 0.3 + dims.switch_travel, face + 0.1, low - BAR_GAP, max(high + dims.slider_ceiling, _cb_ceiling(bay)))
    return BarSpec(
        bay.name,
        name="control board: switch slider",
        blocks=(
            box("fork", fa, front, fb, edge + 0.5, floor, b.max.Z),
            _xz_plate(xa, xb, low, high, edge, face - BAR_GAP, r),
            handle,
        ),
        outside=(handle,),  # proud of the rear face
        cuts=(box("fork's slot", knob.X - 0.65 - 0.15, front - 1.0, knob.X + 0.65 + 0.15, knob.Y + 0.25, -20.0, 20.0),),
        pocket=(travel, channel),  # its travel in the notch, its channel behind the board
        print_up=(1.0, 0.0, 0.0),
        lifts=False,  # it comes out the way it goes in
        floor=False,  # its channel goes lower than the CB's room
    )
