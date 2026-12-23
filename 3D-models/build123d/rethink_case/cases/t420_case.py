"""The T420 case (M3, M4, M5 sixth try, M7 first try: off): the keyboard (keyboards/t420_keyboard.py) and the parts under
it, laid out as in the Fusion prototype (user, Dec 9: "prototype layout is good and optimal"). Only what is the T420's:
its layout, walls, palm rest, legs' places, crops. The features it uses (bars, envelope, panels, channels) are in
features/, their dimensions in features/dims.py; what the cells run is in bench.py (split Dec 21, 2026).

Layout, in the keyboard frame K (keyboard.py), from the prototype's assembly (ReThink_T420.step):
    control board  under the rear strip on the right, 6 further back than the prototype's and 1.5 higher (user,
                   Dec 10: room for the windows and the button; its battery connector behind the keyboard's
                   rear strip, so it can go up: the USB-C higher in the rear face): x 39.95..134.95, its top
                   face at 0.0. Way out: forward 21 (its rear from under the case's rear lip), then up
    battery        Framework's, under the rear strip on the left, its bottom at -5.25 (the prototype: -5.75), in
                   a hole for the biggest cell (README: 85 x 35 x 6.5, its swell room on top) with 1 of envelope
                   round it: the cell at the hole's right end (its cable towards the control board), `cell_forward` in
                   front of the hole's rear (user, Dec 18: its cable leaves its rear side and turns towards the
                   board there), the hole's right end 4.8 short of the CB's room (user, Dec 17: its cable is short).
                   With its envelope: forward 21 (its rear from under the rear lip), then up
    adapter board  plugged into the keyboard's connector from below: its top face on the mezzanine datum, its
                   socket's middle under the connector. Way out (user, Dec 21): back until just in front of
                   post 1's room, its rear edge up 5° (over the case under post 1: its boss stays in the case),
                   on back in its own plane, 20 in all, then up
Walls: the prototype's, the rear 0.6 thicker (the rear panel's sockets), the floor 2.15 (user, Dec 10: thicker;
the AB bar's sockets under it, the rear panel's wall under the USB-C), the underside's edge chamfered 1.0 (user,
Dec 11: a chamfer prints better), the convex corners inside rounded (Walls.round, user Dec 13: round the bars,
the FFC tunnel; not where something fits: the sockets, the outline), and the level edges where a floor drops down
a wall (Walls.rim, user Dec 13: not a ceiling's, not where a bar sits). The logo grooved into the underside where
the prototype has it, as big (user, Dec 13). The case right behind the CB's edge (its outline: no slot behind it, no ledge
over it: the boxes over the board reach its rear edge). One ceiling where two levels lay side by side (user, Dec
11, from the slicer: over the battery, over its cable and the CB's battery plug, over the AB's front edge; Dec 13:
all of it over the AB). Angle: kb_angle 0 (flat: the user's choice, Dec 10; Dec 13: other angles parked, the rear
legs will tilt it). Printed on its bottom (as it stands on the desk). All stay parameters.

Cells: Setup → The case → Preview → Battery → Assembly → Stack-up → Check → Small features → Angles → Crops → Export.
The legs, their coupon and molds: legs.py's own cells.
All but the first two run only when you run THIS file. After a change in another file (features/, legs.py, ...) restart the
kernel; a change here needs only its cell run again.
"""

# %% Setup
# Setup: the library on sys.path, the imports
import math
import sys
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Box, Location, Pos  # noqa: E402

from rethink_case.case import BAR_GAP, Bay, Case, CaseSpec, Walls  # noqa: E402
from rethink_case.clearance import BOARD, KEYBOARD  # noqa: E402
from rethink_case.features.bars import adapter_board_at, adapter_board_bar, adapter_board_way, control_board_bar  # noqa: E402
from rethink_case.features.battery import battery_ahead, battery_envelope, battery_home, battery_parts, envelope_hold, envelope_top  # noqa: E402
from rethink_case.features.cb_panels import control_board_rear_panel, control_board_top_panel, rear_panel_left, switch_slider  # noqa: E402
from rethink_case.features.channels import channels, drains  # noqa: E402
from rethink_case.features.common import _ffc_way, _lip_front, _placed  # noqa: E402
from rethink_case.features.dims import Dims  # noqa: E402
from rethink_case.features.profile import front_profile  # noqa: E402
from rethink_case.features.under_plate import lips  # noqa: E402
from rethink_case.frames import Frames  # noqa: E402
from rethink_case.keyboard import Prism, box  # noqa: E402
from rethink_case.keyboards.t420_keyboard import BRACKET_X, CABLES_X, CORNER as KB_CORNER, DRAINS, INNER, MARGIN, PLATE_CORNER, SLOPE, WIDTH, t420  # noqa: E402
from rethink_case.legs import FOLDING_LEG, STRIP, Legs  # noqa: E402
from rethink_case.logo import Logo  # noqa: E402
from rethink_case.moves import Slide  # noqa: E402
from rethink_case.parts.adapter_board import adapter_board  # noqa: E402
from rethink_case.parts.battery import Battery, framework_battery  # noqa: E402
from rethink_case.parts.control_board import control_board  # noqa: E402

# %% The case
# The case: its layout, dimensions, legs, walls and profile, t420_case()
KB_ANGLE = 0.0  # degrees, the rear up: the prototype's (flat)
PRINTED_ON = "bottom"  # or "rear": see Frames.printed_on
ANGLES = (0.0,)  # the ones Export writes. Other angles parked (user, Dec 13: the rear legs will tilt it; the code
# still takes any kb_angle, the slow tests build 3.0): ANGLES = (0.0, 3.0) brings them back
STUDY = (ANGLES, ("bottom",))  # the Angles cell's table: kb_angles x print directions ("rear" too, to compare)
CROPS = {  # x0, x1, y0, y1 in K: test prints of one place each (the case's whole height there)
    "rear left": (-60.0, -20.0, -20.0, 22.0),  # the rear lip, the tongue in the top bar's slot, the battery hole's rear
    "control board": (22.0, 148.0, -35.0, 23.0),  # the case's rear right corner (user, Dec 13): the CB's whole way
    # in, its bar's pocket and both sockets, both panels' pockets and sockets, the slider's channel, the battery bar's
    # right socket: test-fit the CB, its bar, the panels, the slider
    "flat bay": (25.0, 50.0, -34.0, 21.0),  # between the battery and the CB: the hole's right end and its store's,
    # the CB bar's left socket in the CB's way, the battery bar's right one in front of the flat bay, the flat bay's
    # channel, the battery cable's channel to the PicoBlade (user, Dec 17: the hole 11.8 further right; Dec 18: the
    # battery bar's socket forward, the cable's channel only as far back as the PicoBlade's room)
    "front tab": (-25.0, 5.0, -166.0, -125.0),  # the lip over a front tab, post 2's screw boss and hole
    # the CB's ceiling and the lip in front of it, only from 1.0 under the ceiling up (user, Dec 15: a small test of
    # supports as bands against wave overhangs, a fork of OrcaSlicer): the walls' start, the ceilings, the top panel's
    # pocket, the PicoBlade's ceiling
    "CB ceiling": (45.0, 138.0, -3.0, 21.0, 1.95),
    # the palm rest (user, Dec 18): the front left corner (the left keys' slope, the side and its chamfer beside the
    # keyboard and over the palm rest, fading out to the front face, the corner's round), the middle (the TrackPoint
    # buttons' short slope, the keys' starts eased to it beside them, the rounded corners at the opening)
    "palm left": (-150.0, -105.0, -166.0, -112.0),  # (Dec 18: the palm rest 10 longer, the crops too)
    "palm middle": (-70.0, 40.0, -166.0, -120.0),
    # the rim (user, Dec 18): the left side's chamfer running on to the rear lip, round the lip's corner (where the
    # 1.0 x 1.5 of case beside the keys' way out was), along the lip, round the top bar's notch's corners
    "rim left": (-150.0, -110.0, -12.0, 8.0),
    # the AB (user, Dec 19: from the palm rest to its bar): its room and ceiling, the lip over its front edge open
    # up to the plate, the bar's pocket, sockets and finger cutouts, post 1's slot, the FFC cables' cutout, the
    # TrackPoint shield's legs' room beside it, the middle front strip's slot
    "adapter board": (-9.0, 94.0, -166.0, -66.0),
}
CONTROL_BOARD_AT = Pos(87.45, 4.25, 0.0)  # the board frame's origin: the middle of the board, on its top face. 6 further
# back than the prototype's (user, Dec 10: room for the windows and the button; Dec 10 again: its battery connector
# behind the keyboard's rear strip, which ends at 1.75 on its way in), 1.5 higher (user, Dec 10: up to the plate's
# thickness, 1.85; the CB bar's top stays 0.2 under the rear strip): the USB-C higher in the rear face
# Where the battery's envelope goes up to the keyboard's rear strip (user, Dec 23, 2026: the keyboard gave way at the power button
# and PrtSc; nothing held the strip there): right of its cables, and behind them right of their bracket; 0.5 clear of
# their rooms, on the keyboard's way in too (its last slide)
_CLEAR = KEYBOARD.side + 0.35
ENVELOPE_REST = (
    (CABLES_X[1] - WIDTH / 2 + MARGIN + _CLEAR, -20.0, 36.0, 1.0),
    (BRACKET_X[1] - WIDTH / 2 + MARGIN + _CLEAR, SLOPE[1] + MARGIN + 1.5 + _CLEAR, 36.0, 1.0),
)
# The envelope's front wall lower under the keyboard's cables and their bracket (Dec 23, 2026): the bracket slides forward over it, its
# underside at 1.0 if it is as thin as measured (1.1), the wall at 1.05. In the prototype nothing stood there, and the keyboard went all
# the way in. Now room for a bracket 1.8 thick. (Not what stopped the slide: it did without the envelope too; user, the same day. One cause for
# certain is the corner left of the arrows: t420_keyboard.py, INNER. Kept: it does no harm.) Behind the wall is the cell (its top 0.7)
ENVELOPE_LOW = ((BRACKET_X[0] - WIDTH / 2 - MARGIN - 0.5, -25.0, CABLES_X[1] - WIDTH / 2 + MARGIN + 0.1, -12.0, 0.3),)
DIMS = Dims(  # features/dims.py: what isn't here is as every case has it
    battery_place=(-5.75, -2.0, -5.8),  # the battery frame's origin: the middle of its bottom face (`cell_forward` in front
    # of the hole's rear: 7.0 till Dec 18). 0.05 lower than the
    # prototype's (user, Dec 9: 0.5 higher; Dec 18: 0.35 lower again, a floor of 1.8 under it, its top under the keyboard's
    # cables' bracket; Dec 18 again: 0.2 lower still, a floor of 1.6): the cell's top 0.7, 0.3 under the bracket (1.0),
    # its room (`headroom`) and the envelope's top 1.05. At the hole's right end (its cable
    # towards the CB) and rear (its cable's way to the CB's connector short): the hole's rear as far back as the CB's room.
    # 11.8 further right than till Dec 17 (-17.55; user, Dec 17: as close to the PicoBlade as it goes): the hole's right
    # end at 35.0, 4.8 short of the CB's room (the cable's channel and a wall); Framework's cable (15-20, their teardown
    # video) has about 14 to the plug. The pins that were in that gap went into the CB's way (`cb_pin_in_way`)
    envelope_rest=ENVELOPE_REST,
    envelope_low=ENVELOPE_LOW,
    skirt=2.0,  # the bar's front wall (user, Dec 23, 2026: 1.2 is delicate), as the E480's
    back_wall=(2.0, 0.75),  # and one along the envelope, over 3/4 of the hole's length: the rest for a cable out of the envelope's front
)
# Legs (user, Dec 16: sketch "Legs"; plan H): legs.py, the strips and folding legs every case uses
LEG_TILT = FOLDING_LEG.tilt  # degrees the open legs tilt the case
LEG_AXIS = 12.0  # y of the folding legs' hinges: the pocket and scoop y -12..15.5, between the CB bar's right socket and the rear panel's;
# 172 behind the front strips' middle line (y -160: Legs.inset behind the front face), the leg's `span` (test_t420_legs)
LEGS = Legs(  # into the case (H2, user Dec 18; the places: Dec 21)
    STRIP,
    FOLDING_LEG,  # all its holes the full teardrop (user, Dec 23, 2026; the inner ones' roof was cut flat under the CB's room): the right
    # leg's inner one opens into that room, a slit 0.65 x 0.4 (user: fine)
    front=(-119.0, 0.0, 119.0),  # 5.0 behind the front face; closer to the sides (user, Dec 21; ±115 before): 3.6 to the chamfer
    rear=((-103.0, 14.0), (103.0, 14.0), (-140.85, -73.0, 90.0), (140.85, -73.0, 90.0)),  # the last two at the sides, turned 90° (user,
    # Dec 23, 2026: for full stiffness), 2.0 to the chamfer (user, the same day; 1.0 before), their outer edges in line with the folding
    # legs' (x 143.85), halfway between front and rear;
    # the first two  # closer to the sides (user, Dec 21; -90 and 80 before): 2.6 to the legs' holes. The right one
    # under the USB-C's pocket: 0.245 of floor between them, one layer (user, Dec 21: closed, even with a single layer)
    folding=((-137.2, LEG_AXIS), (137.2, LEG_AXIS)),  # the pocket and its holes x 128.45..145.95: 0.9 to the side face; the left hole under
    # the CB's room (user, Dec 21: they may overlap: the board's parts start 6.5 from its end); the left leg its mirror image. 0.35 further in than till Dec 21: longer pegs
)
WALLS = Walls(side=3.0, front=18.2, rear=1.65, floor=1.6, edge=1.0, round=0.0, rim=0.0)  # the front: the palm rest 10 longer
# than the default's 8.55 (0.35 less since Dec 23, 2026: the tabs' room is that much deeper; the sides 0.15 more for the pocket's 0.15 less: the
# case as big as before) (user, Dec 18: 0.5 to 1 cm; 1 cm: every slope 10 longer, the TrackPoint buttons' 19.85, the
# front face at y -165). The rear: from the USB-C's room (the
# receptacle's mouth 1.8 behind the rear face; user, Dec 15: 0.4 less than 2.05, no overmold recess: it doesn't
# print well), all of it the rear panel's recess there. The floor 0.65 thicker (user, Dec 10): the AB bar's M sockets (4.6) under its
# underside (-2.9); 1.6 under the battery (user, Dec 18: the battery 0.35 lower, 1.8; Dec 18 again: 0.2 lower
# still, its room 7.0 high; the case's bottom where it was, -7.55). The underside's edge chamfered (user, Dec 11: 1.0, a chamfer prints better than a fillet).
# The rounds inside off (user, Dec 18: they hide the geometry, and the cleanup for other keyboards comes next; they
# were: round=1.0, the convex corners inside, 0.5 where a wall is short, user Dec 13: round the bars and the FFC
# tunnel; rim=1.0, the level edges where a floor drops down a wall, 0.5 where that doesn't fit, user Dec 13: not a
# ceiling's, not where a bar sits). The opening's own rounds are the profile's (PROFILE)
PROFILE = dict(palm=2.0, front=-3.0, steep=80.0, ease=10.0, chamfer=1.0, round=0.5, edge=1.0)  # M7 second try
# (user, Dec 18; the first try, Dec 10, a surface dropping 2.5 with a dip at the arrows, dropped). The palm rest 2.0
# under the case's top (4.0 over the plate's underside, the top 6.0 over it) along the opening's front edge, each
# stretch from its own edge (the TrackPoint buttons' only 9.85 from the front face, the keys' 30.25, the arrows'
# 23.25: the one further back eased to its neighbour over 10, beside the step), then a quarter ellipse down to -3.0
# at the front face (user: lower than -1.5, a thinner edge; 4.55 of front face over the underside), 80° there,
# the 1.0 round of the outer top edges turning it vertical. The sides drop to the same -3.0 from where their
# stretch starts, a 45° chamfer between them (user: 1 into the sides, 1 into the palm rest): beside the keyboard
# 1.0 deep, over the palm rest 2.0, flat at the front face. The sides keep 0.85 level between the chamfer and the
# round (user: 1.0; the sides can get wider if needed). The front face where it is (Walls.front 8.55; user: it
# could be longer, undecided). Round the opening (user, Dec 18, after the crops): its corners 1.0 seen from above,
# inside and outside, from the pocket's floor up (the keyboard's own, keyboards/t420_keyboard.py `battery_bar_corner`, here KB_CORNER; the first try's R2
# from the plate's top up, 1.0 under it, dropped); the chamfer all round it at the top, behind the sides too: along
# the rear lip and round the top bar's notch, the 1.0 x 1.5 of case left beside the keys' way out at the lip's ends
# (x ±143..±144, y -2.85..-1.35) gone; the edge where the palm rest meets the opening rounded 0.5 all along (it was
# the inside rounds' where they reached: here and there)
LOGO_BOTTOM = Logo(-1.1, -67.2, 121.0, up=(1.0, 1.0, 0.0))  # grooved 0.4 into the underside (user, Dec 11: a big
# one, "stealth": the groove's ceiling prints as a bridge, a texture unlike the bed's; Dec 13: bigger, as the
# prototype's). Its middle (x, y) and width; up: its top as you look at the underside. The prototype's, measured on
# its STEP: as big, 45° across the middle, post 1's screw hole between two letters (3.3 from the groove); the AB
# bar's left socket 0.85 over it. None: no logo
SHARP = (box("rear ledge", -130.0, 1.55, 25.0, 1.75, 5.3, 5.5), box("beside the CB", 39.6, -10.0, 40.0, 17.0, -1.3, 0.5))
# edges that stay sharp (not rounded): the ledge's front edge at y 1.65, z 5.4, in front of the rear lip (user, Dec
# 16: its round removed); the CB's room's left edge at x 39.8, where the battery cable's channel (z 0.3) drops into
# the room, beside all of the board (user, Dec 18: no round beside the board; there was one at y 3.75..16.15)
KNOWN_SMALL = 57  # (38 before the front lip, Dec 23, 2026: its edge, 0.25 high under the round, its slope's ends, its notches over the tabs. 30 before that: 4 where the tabs' room meets the adapter board's, 4 at the rear lip's ends, all beside what was there) the case's small faces (Case.small_features) when last looked at (Dec 21: 37 on Dec 20, 38 on Dec 19, 53 on Dec 18; the top panel's
# holes, the AB's ceiling cut, the wall beside the AB, the legs' lead-ins fixed. Left: the palm rest's front-face strips,
# the drains' ends, the AB bar's pocket's edges, the battery's ledges, ...; the user goes through them in
# the cell "Small features"): test_t420_small_features fails on more


@lru_cache
def t420_case(kb_angle: float = KB_ANGLE, on: str = PRINTED_ON, walls: Walls = WALLS) -> Case:
    """The case at kb_angle, printed on its `on` (Frames.printed_on: the gaps follow the print)."""
    kb, ab, battery = t420(), adapter_board(), replace(framework_battery(), headroom=DIMS.headroom)
    ab_at = adapter_board_at(kb, ab)
    cb, lip = control_board(), _lip_front(kb)
    forward = math.ceil((CONTROL_BOARD_AT * cb.keepout()).bounding_box().max.Y - lip)  # its rear out from under the lip
    home = battery_home(DIMS, kb, battery)
    hx0, hy0, hx1, hy1, hz0, _ = home
    ahead = battery_ahead(kb, home)  # the envelope's rear out from under the lip
    up = tuple(Frames.printed_on(kb_angle, on).print_up)
    battery_way = (Slide((0, -ahead, 0)), Slide((0, 0, DIMS.lift)))
    # with the envelope's way forward; up to the ledges over the envelope (DIMS.hold; user, Dec 18: up to under the
    # keyboard's rear strip till then, 1.1 over the envelope): the hole's top under the keyboard opened by envelope_hold
    hole = box("battery hole", hx0, hy0 - ahead, hx1, hy1, hz0, envelope_top(DIMS, home) + DIMS.hold[1])
    cb_bay = Bay("control board", cb, CONTROL_BOARD_AT, (Slide((0, -forward, 0)), Slide((0, 0, DIMS.lift))))
    battery_bay = Bay("battery", battery, DIMS.battery_at, battery_way, hole)
    ab_way, ab_rooms = adapter_board_way(DIMS, kb, ab, ab_at)
    ab_bay = Bay("adapter board", ab, ab_at, ab_way, rooms=ab_rooms, swept=1)  # tilted from its second move on: its rooms by hand
    board = _placed(cb_bay, cb.board)
    base = board.max.Z + BAR_GAP  # the CB bar's underside: the flat bay's floor
    room = _placed(cb_bay, cb.keepout(pockets=False))
    pin_x = room.min.X + DIMS.cb_pin_in_way  # the CB bar's left pin: in the CB's way (user, Dec 17)
    c = cb_bay.keepout(up, pockets=False).bounding_box()
    way = c.min.Y + sum(m.vector[1] for m in cb_bay.removal if isinstance(m, Slide))  # the CB's way's front
    envelope, battery_bar = battery_parts(DIMS, kb, battery_bay, home)
    flat_bay = battery_bar.snaps[0][2]  # the battery bar's underside: the flat bay's floor
    slab = cb_bay.keepout(up, pockets=False) & Box(400.0, 400.0, 0.1).moved(Location((0.0, 0.0, flat_bay - 0.2)))
    deep = (slab.bounding_box().min.X, slab.bounding_box().max.X)  # the deeper floor under the board's bottom box
    (a0, a1), (f0, f1) = _ffc_way(ab_bay, "FH34SRJ"), _ffc_way(cb_bay, "FP243A")
    tunnel = (min(a0, f0), max(a1, f1))  # the FFC cables' tunnel (channels)
    rear = room.max.Y + walls.rear  # the case's rear face: the CB's room is the rearmost (the battery's hole as far)
    bottom = hz0 - walls.floor  # the case's bottom at kb 0
    right = max(x for b in kb.spec.blocks if isinstance(b, Prism) for x, _ in b.points) + KEYBOARD.side + walls.side
    x0, x1 = rear_panel_left(DIMS, cb_bay) - DIMS.panel_longer, right - walls.corner - DIMS.panel_inset  # both panels (user, Dec 10: as long as
    # each other, clear of the case's round corner)
    z0, z1 = bottom + DIMS.rear_low, kb.spec.lip_top - DIMS.panel_edge  # the rear panel
    panels = (
        control_board_top_panel(DIMS, kb, cb_bay, rear, x0, x1),
        control_board_rear_panel(DIMS, kb, cb_bay, rear, z0, z1, x0, x1),
        switch_slider(DIMS, kb, cb_bay, rear, (z0 + z1) / 2),
    )
    left_y = board.min.Y - BOARD.side - DIMS.pin_tab - 0.1  # the CB bar's left pin: at its rear, behind the battery bar's
    ffc = _ffc_way(ab_bay, "FH34SRJ")
    cb_bar = control_board_bar(DIMS, kb, cb_bay, (pin_x, left_y), flat_bay, deep, tunnel)
    bars = (cb_bar, envelope, battery_bar, adapter_board_bar(DIMS, kb, ab_bay, ffc[1], up), *panels)
    cuts = channels(DIMS, kb, cb_bay, ab_bay, battery_bay, base, bottom, up, flat_bay, way, deep[0]) + envelope_hold(DIMS, kb, home, up) + drains(DIMS, kb, tuple((x0 - WIDTH / 2, x1 - WIDTH / 2, y) for x0, x1, y in DRAINS))
    out, into = INNER, PLATE_CORNER  # the opening's front edge's corners, left of the arrows where the case stands out, and where it doesn't: as its room's
    profile = front_profile(kb, KB_CORNER, steps=((KB_CORNER, into), (into, KB_CORNER), (out, into)), front_corner=into, **PROFILE) if PROFILE else None
    flat = tuple(Frames.printed_on(0.0, on).print_up)  # the pins are placed for the flat case: the same at every angle
    return Case(CaseSpec("ThinkPad T420 case", kb, (cb_bay, battery_bay, ab_bay), walls, Frames.printed_on(kb_angle, on), bars, cuts, LEGS, profile, logo=LOGO_BOTTOM, pin_up=flat, sharp=SHARP, fills=lips(kb, ab_bay, right=8.7, up=up, front=ab_bay.keepout(up).bounding_box().min.Y - 0.05)))


def envelope_for(cell: Battery):
    """The battery's envelope for another cell (cell_at: its place in the hole), in K: to print instead."""
    kb = t420()
    return battery_envelope(DIMS, kb, cell, battery_home(DIMS, kb, framework_battery()))


# %% Preview
# Preview: the case (see-through), the keyboard and the parts in it, the bars and panels, the legs, the prototype
if __name__ == "__main__":
    from rethink_case import bench
    from rethink_case.keyboards.t420_keyboard import prototype

    SHOW_PROTOTYPE = True  # the Fusion prototype's case, to compare (reference/, if you have it)
    # bars: the bars, panels, legs in their places; rooms=True: what the case is cut by; printing: the slicer's helpers
    # t420_case() builds on the first call, then it's the same case (lru_cache): every cell calls it
    bench.preview(t420_case(), bars=True, legs_open=True, rooms=False, printing=True, prototype=prototype().get("case") if SHOW_PROTOTYPE else None)

# %% Battery
# Battery: both cells (Framework's, the 503450) in their envelopes, and the keyboard's room over them (red where they meet)
if __name__ == "__main__":
    from rethink_case import bench
    from rethink_case.parts.battery import POUCH_503450

    bench.cells_in_hole(t420_case(), DIMS, envelope_for, ((framework_battery(), "orange"), (POUCH_503450, "gold")))

# %% Assembly
# Assembly: every part goes in, step by step, as a movie in the viewer (its controls replay it; the steps print here)
if __name__ == "__main__":
    from rethink_case import bench

    bench.assembly_movie(DIMS, t420_case(), "T420").show(speed=1.0)  # 2.0: twice as fast

# %% Stack-up
# Stack-up: what's where in z, the bottom and what sets it
if __name__ == "__main__":
    from rethink_case import bench

    bench.stackup(t420_case())

# %% Check
# Check: valid, the parts at rest, the ways out, thin places, standoffs, the bars, overhangs, the printer
if __name__ == "__main__":
    from rethink_case import bench

    bench.check(t420_case(), LEG_TILT)

# %% Small features
# Small features: the case's faces under 1 mm² or narrower than 0.3, with what makes them; in red over the case
if __name__ == "__main__":
    from rethink_case import bench

    bench.small_features(t420_case(), KNOWN_SMALL)

# %% Angles
# Angles: every kb_angle x print direction of STUDY in a table, and the cases side by side on the desk
if __name__ == "__main__":
    from rethink_case import bench

    bench.angles(t420_case, *STUDY, PRINTED_ON)

# %% Crops
# Crops: the CROPS of the case, turned for printing, side by side, each with the slicer's helpers in its place
if __name__ == "__main__":
    from rethink_case import bench

    crops = bench.crops(t420_case(), CROPS, "T420")

# %% Export
# Export (STEP and 3MF), turned for printing and on the bed: into 3D-models/release/T420 the case at each of ANGLES with
# the slicer's helpers, the bars and panels, the envelope for the README's known good cell too; into
# 3D-models/tests/T420 the crops
if __name__ == "__main__":
    from rethink_case import RELEASE, TESTS, bench
    from rethink_case.parts.battery import POUCH_503450

    EXPORT = True  # a file changes only when the geometry did
    if EXPORT:
        bench.export_case({angle: t420_case(angle) for angle in ANGLES}, RELEASE / "T420", "T420", PRINTED_ON, {"T420_battery_envelope_for_503450": envelope_for(POUCH_503450)})
        bench.export_crops(t420_case(), CROPS, TESTS / "T420", "T420", KB_ANGLE, PRINTED_ON)
