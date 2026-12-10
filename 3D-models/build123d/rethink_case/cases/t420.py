"""The T420 case (M3, M4, M5 third try, M7 first try: off): the keyboard (keyboards/t420.py) and the parts under
it, laid out as in the Fusion prototype (user, Dec 9: "prototype layout is good and optimal"), with its features.

Layout, in the keyboard frame K (keyboard.py), from the prototype's assembly (ReThink_T420.step):
    control board  under the rear strip on the right, 3 further back than the prototype's (user, Dec 10: room
                   for the windows and the button; the case 3 deeper): x 39.95..134.95, its top face at -1.5.
                   Way out: forward 18 (its rear from under the case's rear lip), then up
    battery        Framework's, under the rear strip on the left, its bottom at -5.25 (the prototype: -5.75), 8
                   further back than the prototype's (user, Dec 10: room for its cable), the cable end (+X)
                   towards the control board, in a hole 100 long (other cells fit, the envelope fills the rest).
                   With its envelope: forward 16 (its rear from under the rear lip), then up
    adapter board  plugged into the keyboard's connector from below: its top face on the mezzanine datum, its
                   socket's middle under the connector. Way out (user, Dec 10): back until just in front of
                   post 1's room, up over the case under post 1 (its boss stays in the case), back the rest
                   of 20, then up
Walls: the prototype's, the rear 0.6 thicker (the rear panel's sockets), the floor 2.15 (user, Dec 10: thicker;
the AB bar's sockets under it, the rear panel's wall under the USB-C). Angles: kb_angle 0 (flat: the user's
choice, Dec 10, the angle from the rear legs) and 3. Printed on its bottom (as it stands on the desk). All stay
parameters.

Features (M5 third try, user Dec 10: flat bars, the battery's envelope, the panels longer, the slider covering):
    bars           a flat plate per board and for the battery (BAR thick, printed on its top face, the pins up):
                   its underside on the part's top, trapezoid hooks over the part's edge, a rib along the edge
                   (the part's thickness: it can't slide out), an M pin at each end into a socket in the case,
                   the case open over it up to the keyboard. The CB's: in front of the board, from the flat bay
                   between the battery and the CB to past the board's right end; a cutout under its top skin
                   for the FFC cables. The AB's: behind the board on the shelf round post 1 (as the old model:
                   no arm), a hole round the post, its pins behind the way out; finger cutouts at its sides.
                   The battery's: in front of the envelope. The CB's and the battery's lift from the empty ways
                   in front of them
    envelope       round the battery (user, Dec 10): it fills the hole (a wall in front, a lattice block at the far
                   end), one per cell; it slides in with the cell
    flat bay       between the battery and the CB (user, Dec 10): a flat floor at the bars' underside, both
                   bars' sockets in it, the CB's room's wall as high as the board, a trench for the battery cable
    AB's ceiling   one level over the AB (user, Dec 10: no 2 steps to support), the case over its front edge (2.0)
                   and 0.5 over its sides
    CB top panel   a rounded island in the case's top, as long as the rear panel: 4 windows over the status LEDs
                   (a tunnel each in one block; translucent caps), a button over the tact switch on 4 bridges at
                   45° from its chamfered corners, hidden under its skin (a lower level in the case stops it, a
                   plunger presses the switch), an M snap at its right end, a tongue under the case at its left.
                   It goes in tilted (the holes for its tunnels and plunger take the turn)
    CB rear panel  a rounded island in the rear face: the USB-C opening, the RGB LED's window (a translucent
                   cap), the slider's slot (chamfered) in a frame. An S snap at its left end (over the CB's room),
                   an M at its right (beside it), pressed in from the rear
    switch slider  in a channel behind the CB (the case above and below), a fork under the board round the
                   switch's knob, a round handle 1 proud of the rear face; its body covers the slot at both ends
                   of its travel
    channels       the FFC cables from the AB to the CB (under the AB bar, then under the plate)
    feet           rubber in 2 slots along the front (the legs: off, the user sketches them)
    profile (M7)   the palm rest lower at the front, rounded corners and edges (PROFILE: off, the user sketches it)

Putting it together (the keyboard off): the AB (down behind its place, forward 10.6, down 1.7, forward 9.4: into
the keyboard's connector later), its bar (press the pins in). The battery in its envelope (down, back 16), its
bar. The CB (down 18 in front, back 18), its bar. The switch slider from the rear (its fork onto the knob), the
rear panel (press it in). The top panel (tilted, its left tongue first, then press the right end down). The
rubber (press in). The keyboard, its screws.

Cells: Setup → The case → Preview → Stack-up → Check → Angles → Crops → Export. All but the first two run only
when you run THIS file.
"""

# %% Setup
# Setup: the library on sys.path, the imports
import math
import sys
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Pos  # noqa: E402

from rethink_case.case import BAR_GAP, BarSpec, Bay, Case, CaseSpec, Feet, Profile, Walls  # noqa: E402
from rethink_case.clearance import BOARD, KEYBOARD  # noqa: E402
from rethink_case.frames import Frames  # noqa: E402
from rethink_case.keyboard import Post, Prism, box, rounded  # noqa: E402
from rethink_case.keyboards.t420 import t420  # noqa: E402
from rethink_case.moves import Slide  # noqa: E402
from rethink_case.parts.adapter_board import adapter_board  # noqa: E402
from rethink_case.parts.battery import framework_battery  # noqa: E402
from rethink_case.parts.control_board import control_board  # noqa: E402

# %% The case
# The case: its parameters, the bars, panels, channels, feet and profile, t420_case()
KB_ANGLE = 0.0  # degrees, the rear up: the prototype's (flat)
PRINTED_ON = "bottom"  # or "rear": see Frames.printed_on
ANGLES = (0.0, 3.0)  # the ones the tests build and check, and Export writes
STUDY = (ANGLES, ("bottom",))  # the Angles cell's table: kb_angles x print directions ("rear" too, to compare)
LIFT = 12.0  # the last move of every way out: up past the case's top
CROPS = {  # x0, x1, y0, y1 in K: test prints of one place each (the case's whole height there)
    "rear left": (-60.0, -20.0, -20.0, 16.0),  # the rear lip, the tongue in the top bar's slot, the battery bay's end
    "control board end": (78.0, 148.0, -35.0, 20.0),  # the board's ledge at its right end, both panels' recesses
    # and sockets, the slider's channel, the CB bar's right socket: test-fit the panels, the slider, the bar
    "flat bay": (15.0, 45.0, -32.0, 5.0),  # between the battery and the CB: the CB bar's and the battery bar's
    # sockets, the battery cable's trench (to y 5: the lip over the rear strip joins the rest behind y 3.3)
    "front tab": (-25.0, 5.0, -156.0, -125.0),  # the lip over a front tab, post 2's screw boss and hole
}

CONTROL_BOARD_AT = Pos(87.45, 1.25, -1.5)  # the board frame's origin: the middle of the board, on its top face. 3 further
# back than the prototype's (user, Dec 10): more room behind the keyboard for the light windows and the button, the
# case 3 deeper
BATTERY_AT = Pos(-17.55, 3.0, -5.25)  # the battery frame's origin: the middle of its bottom face. 0.5 higher than the
# prototype's (user, Dec 9): its cell and margin 0.55 under the rear strip, its swell room reaches 0.05 into the
# keyboard's model there (the real keyboard has about 1 mm of cutout underneath). 8 further back than the prototype's
# (user, Dec 10): room in front of it for its cable
BATTERY_HOLE = 100.0  # the battery's hole, along X from its cable end: other cells up to about 98 long fit; the
# envelope fills what the cell doesn't (user, Dec 10)
OUT_BACK = 20.0  # the adapter board's way back in all: its front out from under the palm rest
SNAP = "M"  # the bars' snap fits (snapfit's table): the pins on the bars, the sockets in the case (user, Dec 10)
BAR = 1.6  # the bars' thickness (user, Dec 10: flat, printed on the top face, the pins up; the same for all)
RIB = 1.2  # a bar's rib along the part's edge, as deep as the part is thick there: the part can't slide out
STRAP = 7.2  # a bar's depth across the way out
LIP = 1.4  # how far a bar's hooks reach over the part's edge (trapezoids, user Dec 10)
TAB = 3.1  # round a pin: the tab's half width (M: Ø4.2, 1 all round)
REACH = 2.0  # how far a bar's end tab reaches into the part's room: it joins the strap
ROUND = 1.0  # the corners of tabs, seen from above (user, Dec 10: no spikes)
CLEAR = 0.5  # a socket's block this far from a room
HALF = 4.25  # an M socket's block (8.5 x 7.0 at beta 90): its half, either way
BAR_SKIN = 0.6  # a bar's top over the cutout for the FFC cables (bridged)
FINGER = 10.0  # the cutouts to lift a bar by (user, Dec 10: a finger, open up to the keyboard)
ENVELOPE = (1.2, 0.1, 3.0)  # the battery's envelope (user, Dec 10): its front wall, the gap to the cell, the wall
# stops this short of the cell's cable
LATTICE = (3.0, 1.0, 1.2)  # its block at the cell's far end: square holes, the walls between, the skin round them
AB_LIP = 2.0  # the case over the AB's front edge (it holds it there): the rest of its ceiling one level
PANEL = 1.6  # the CB's top panel: its thickness, in a pocket in the case's top
PANEL_SNAP = "M"  # the panels' snap fits (the rear panel's left one: S, over the CB's room)
EDGE = 2.0  # the panels (islands, user Dec 10): at least this far from the case's edges
ISLAND = 2.0  # their corners, rounded
WINDOW = (3.0, 0.8, 1.2)  # the status LEDs' windows: rounded square's side, the translucent cap's thickness, the
# tunnels' block's walls round them
BUTTON = (5.0, 0.4, 1.0)  # the CB's button: its square's side, the slot round it, its corners' chamfers (the
# bridges meet them square)
BRIDGE = (1.0, 0.4, 3.5)  # its 4 bridges, at 45° from its corners (90° apart; user, Dec 10: about 1 wide, 1 to 3
# layers): width, thickness (the panel's underside: not on the bed), length
SKIN = 0.6  # the panel's top skin over the bridges' pockets: they don't show
PLUNGER = (2.0, 0.1)  # the button's plunger: its square's side, its gap over the switch
STOP = 0.4  # the button's travel to the case under it (the lower level): the switch clicks at 0.35 (0.1 to it,
# then its own 0.25)
TILT_IN = 6.0  # degrees: the top panel goes in tilted, its tongue first; the holes for its tunnels and plunger
# take the turn (its M pin clears the case's top at 3.5)
REAR_PANEL = 1.2  # the CB's rear panel: its thickness, in a recess in the rear face (the wall in front of it 0.85)
CAP = 0.8  # the RGB window's translucent cap: its thickness
HANDLE = (4.0, 1.0, 0.5)  # the switch slider's round handle (user, Dec 10): its diameter, how far it stands out of
# the rear face, the chamfer round its slot
COVER = 1.0  # the slider's body covers its slot this far at both ends of its travel: no look inside
SWITCH_TRAVEL = 3.0  # the slide switch's knob slides 3 mm along +X, towards USB-C (user, Dec 9)
FEET = Feet(  # rubber in 2 slots along the front; the legs off (user, Dec 10: they'll sketch them)
    slots=((-120.0, -40.0), (40.0, 120.0)),
    legs=(),
)
WALLS = Walls(rear=2.05, floor=2.15)  # the prototype's, the rear 0.6 thicker: the rear panel's S socket (4.52 deep
# at beta 0) fits over the CB's room behind its top box. The floor 0.65 thicker (user, Dec 10): the AB bar's M
# sockets (4.6) under its underside (-2.9), the rear panel's wall under the USB-C 1.65
PROFILE = None  # M7 first try (off, user Dec 10: they'll sketch a better one): dict(drop=2.5, dip=1.5, corner=2.0,
# edge=1.0) for the palm rest 2.5 lower at the front, 1.5 more in front of the arrow keys, the case's corners at the
# opening rounded R2, the outer top edges R1
LEG_ANGLES = ()  # the rear legs Export writes, a set per angle (degrees more than kb_angle): off


def adapter_board_at(kb, ab) -> Pos:
    """The adapter board's top face on the keyboard's mezzanine datum, its socket's middle under the connector
    (both frames' X along K's X: no turn)."""
    m, a = kb.datums["mezzanine"].position, ab.datums["mezzanine"].position
    return Pos(m.X - a.X, m.Y - a.Y, m.Z)


def adapter_board_way(kb, ab, at) -> tuple[Slide, ...]:
    """Back until its rear edge is just in front of post 1's room, up over the case under post 1 (its boss stays
    in the case, as in the prototype), back the rest of OUT_BACK, up (user, Dec 10)."""
    rear = (at * ab.keepout()).bounding_box().max.Y
    post = next(p for p in kb.posts if p.name == "post 1")
    room = next(e for e in kb.spec.extras if e.name == "post 1: room")
    first = math.floor((post.y - room.d / 2 - KEYBOARD.side - rear - 0.2) * 10) / 10
    low = (at * ab.keepout(pockets=False)).bounding_box().min.Z  # under the board (its pocket stays in front)
    lift = math.ceil((post.z0 - KEYBOARD.floor - low + 0.1) * 10) / 10
    return (Slide((0, first, 0)), Slide((0, 0, lift)), Slide((0, OUT_BACK - first, 0)), Slide((0, 0, LIFT)))


def _placed(bay, shape):
    return (bay.at * shape).bounding_box()


def _block(kb, name: str):
    return next(b for b in kb.spec.blocks if b.name == name)


def _hook(name: str, x0: float, x1: float, base: float, tip: float, z0: float, z1: float, lo: float, hi: float) -> Prism:
    """A bar's hook seen from above (user, Dec 10: trapezoids): its base on the bar's edge at y `base`, wider by
    the reach each side at 45° (within lo..hi), its tip over the part at y `tip`, x0..x1."""
    d = abs(tip - base)
    return Prism(name, ((max(x0 - d, lo), base), (min(x1 + d, hi), base), (x1, tip), (x0, tip)), z0, z1)


def _hooks(name: str, xs, width: float, base: float, tip: float, z0: float, z1: float, lo: float, hi: float) -> list[Prism]:
    """Hooks `width` wide at the tip, their middles at xs."""
    return [_hook(f"{name} {k}", x - width / 2, x + width / 2, base, tip, z0, z1, lo, hi) for k, x in enumerate(xs, 1)]


def _open_over(name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> Prism:
    """The room over a bar, BAR_GAP round it, from its top up into the keyboard's room: it lifts out there once
    the keyboard is off (the case would be a thin layer over it anyway)."""
    return box(name, x0 - BAR_GAP, y0 - BAR_GAP, x1 + BAR_GAP, y1 + BAR_GAP, z0, z1 + 0.1)


def _finger(name: str, x: float, y: float, z0: float, z1: float) -> Prism:
    """A cutout to lift a bar by: FINGER square round (x, y), from under the bar's underside up into the
    keyboard's room."""
    return rounded(name, x - FINGER / 2, y - FINGER / 2, x + FINGER / 2, y + FINGER / 2, z0, z1 + 0.1, 2.0)


def control_board_bar(kb, bay, left: tuple[float, float]) -> BarSpec:
    """In front of the CB (user, Dec 10: a flat bar of BAR, printed on its top face): its underside BAR_GAP over
    the board's top, a rib along the board's front edge (as deep as the board: it can't slide out), trapezoid
    hooks over the board's front corners (the mounting holes: no parts there). Its left tab with a pin on the
    flat bay's floor (`left`: in front of the battery bar's), its right tab past the board's room: the sockets in
    the case. A cutout under its top skin for the FFC cables. The case open over its tabs up to the keyboard's
    rear strip; it lifts from the empty way in front of it (10.8 deep)."""
    b, room = _placed(bay, bay.part.board), _placed(bay, bay.part.keepout(pockets=False))
    base = b.max.Z + BAR_GAP
    top = base + BAR
    back = b.min.Y - BOARD.side  # the rib's back: the board's room's front
    front = back - STRAP
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor  # the case's top there
    (lx, ly), (rx, ry) = left, (room.max.X + CLEAR + HALF, (front + back) / 2)
    sockets = [_placed(bay, c.shape) for c in bay.part.components if c.label.startswith("FP243A")]
    c0, c1 = min(s.min.X for s in sockets) - 0.35, max(s.max.X for s in sockets) + 0.35  # the FFC cables' way
    return BarSpec(
        bay.name,
        blocks=(
            box("strap", room.min.X, front, room.max.X, back, base, top),
            box("rib", room.min.X, back - RIB, room.max.X, back, b.min.Z, base),
            rounded("left tab", lx - TAB, ly - TAB, room.min.X + REACH, back, base, top, ROUND),
            rounded("right tab", room.max.X - REACH, front, rx + TAB, back, base, top, ROUND),
            _hook("left hook", b.min.X, b.min.X + 6.55, back, b.min.Y + LIP, base, top, room.min.X, room.max.X),  # to the small parts
            _hook("right hook", b.max.X - 3.95, b.max.X, back, b.min.Y + LIP, base, top, room.min.X, room.max.X),
        ),
        cuts=(box("FFC cables", c0, front - 1.0, c1, back + 1.0, base - 1.0, top - BAR_SKIN),),
        snaps=((lx, ly, base), (rx, ry, base)),
        room=(_open_over("over the bar", lx - TAB, ly - TAB, rx + TAB, back, top, strip),),
        snap=SNAP,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def adapter_board_bar(kb, bay) -> BarSpec:
    """Behind the AB (user, Dec 10: on the shelf round post 1, as the old model; flat, as the CB's): a plate
    from the board's rear edge back past the end of its way out, its underside BAR_GAP over the board's top (on
    the shelf: the AB's way over post 1's boss), a rib along the rear edge, three trapezoid hooks over it (the
    FFC sockets free), a hole round post 1, a cutout under its top skin for the FFC cables. Its pins at its rear
    corners, behind the way out: the sockets in the case under it (the floor 2.15: 4.6 under its underside).
    Finger cutouts at its sides, the case open over it up to the plate."""
    ab = bay.part
    b, keep = _placed(bay, ab.board), _placed(bay, ab.keepout())
    way = keep.max.Y + sum(m.vector[1] for m in bay.removal if isinstance(m, Slide))  # the room's rear end
    base = b.max.Z + BAR_GAP
    top = base + BAR
    front, x0, x1 = keep.max.Y, keep.min.X, keep.max.X  # against the board's rear edge, as wide as its room
    py = way + CLEAR + HALF  # the pins: behind the way out
    back = py + TAB
    sockets = [_placed(bay, c.shape) for c in ab.components if c.label.startswith("FH34SRJ")]
    c0, c1 = min(s.min.X for s in sockets) - 0.35, max(s.max.X for s in sockets) + 0.35  # the FFC cables' way
    post = next(p for p in kb.posts if p.name == "post 1")
    room = next(e for e in kb.spec.extras if e.name == "post 1: room")
    plate = _block(kb, "plate").z0 - KEYBOARD.floor  # the case's top there: under the plate
    tip = b.max.Y - LIP
    # three hooks over the rear edge, clear of the FFC sockets (the only parts that reach within LIP of it): at
    # the left end, between it and the sockets, between them and the right end
    hooks = _hooks("hook", (b.min.X + 4.0, (b.min.X + c0) / 2 + 4.0, (c1 + b.max.X) / 2), 6.0, front, tip, base, top, x0, x1)
    yf = py - TAB - 7.0  # the finger cutouts: in front of the sockets
    return BarSpec(
        bay.name,
        blocks=(
            box("plate", x0, front, x1, back, base, top),
            box("rib", x0, front, x1, front + RIB, b.min.Z, base),
            *hooks,
        ),
        cuts=(
            Post("post 1", post.x, post.y, room.d + 2 * (KEYBOARD.side + BAR_GAP), base - 1.0, top + 1.0),
            box("FFC cables", c0, front - 1.0, c1, back + 1.0, base - 1.0, top - BAR_SKIN),
        ),
        snaps=((x0 + HALF, py, base), (x1 - HALF, py, base)),
        pry=(_finger("left finger", x0 + 1.0 - FINGER / 2, yf, base - 1.5, plate), _finger("right finger", x1 - 1.0 + FINGER / 2, yf, base - 1.5, plate)),
        room=(_open_over("over the bar", x0, front, x1, back, top, plate),),
        snap=SNAP,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def battery_parts(kb, bay, base: float, right: tuple[float, float]) -> tuple[BarSpec, BarSpec]:
    """The battery's envelope and its bar (user, Dec 10). The envelope fills the hole (Bay.hole) round the cell
    and slides in with it: a wall along its front (it stops short of the cable, which leaves at the front corner),
    a lattice block at its far end (other cells: other envelopes). The bar in front of it, as the boards' (flat,
    BAR, printed on its top face): its underside at `base` (the flat bay's floor), hooks over the envelope's wall,
    a rib in front of it; a pin at each end: past the hole's left end, and `right` in the flat bay beside the CB
    bar's. It lifts from the empty way in front of it."""
    cell, k, hole = _placed(bay, bay.part.body()), _placed(bay, bay.part.keepout()), bay.hole
    wall, gap, short = ENVELOPE
    hx0, hx1 = min(x for x, _ in hole.points), max(x for x, _ in hole.points)
    cable = (bay.at * bay.part.datums["cable"]).position
    inner, outer = cell.min.Y - gap, cell.min.Y - gap - wall  # the envelope's wall
    x0, xw = hx0 + BAR_GAP, cable.X - short  # the wall's ends
    xe = cell.min.X - gap  # the end block's
    hole_holes, w, ribs, skin = [], *LATTICE
    pitch = w + ribs
    nx, ny = int((xe - x0 - 2 * skin + ribs) // pitch), int((k.max.Y - BAR_GAP - outer - 2 * skin + ribs) // pitch)
    ox = x0 + (xe - x0 - nx * pitch + ribs) / 2
    oy = outer + (k.max.Y - BAR_GAP - outer - ny * pitch + ribs) / 2
    for i in range(nx):
        for j in range(ny):
            hole_holes.append(box(f"lattice {i} {j}", ox + i * pitch, oy + j * pitch, ox + i * pitch + w, oy + j * pitch + w, hole.z0 - 1.0, cell.max.Z + 1.0))
    envelope = BarSpec(
        bay.name,
        name="battery: envelope",
        blocks=(
            box("front wall", x0, outer, xw, inner, hole.z0, base - BAR_GAP),
            box("end block", x0, outer, xe, k.max.Y - BAR_GAP, hole.z0, cell.max.Z),
        ),
        cuts=tuple(hole_holes),
        lifts=False,  # it comes out with the cell: forward, then up
    )
    top = base + BAR
    back = outer - BAR_GAP  # the rib's back: against the envelope's wall
    front = back - STRAP
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor
    lx, ly = hx0 - CLEAR - HALF, (front + back) / 2
    rx, ry = right
    xs = [xe + (xw - xe) * f for f in (0.1, 0.4, 0.7, 0.95)]  # over the wall only: the end block is as high as the cell
    bar = BarSpec(
        bay.name,
        blocks=(
            box("strap", hx0, front, hx1, back, base, top),
            box("rib", x0, back - RIB, xw, back, base - 1.6, base),
            rounded("left tab", lx - TAB, front, hx0 + REACH, back, base, top, ROUND),
            rounded("right tab", hx1 - REACH, ry - TAB, rx + TAB, ry + TAB, base, top, ROUND),
            *_hooks("hook", xs, 6.0, back, inner - BAR_GAP, base, top, xe + BAR_GAP, xw),
        ),
        snaps=((lx, ly, base), (rx, ry, base)),
        room=(_open_over("over the bar", lx - TAB, front, rx + TAB, back, top, strip),),
        snap=SNAP,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )
    return envelope, bar


def control_board_top_panel(kb, bay, rear: float, x0: float, x1: float) -> BarSpec:
    """A rounded island in the case's top behind the keyboard, over the CB's right end, x0..x1 (user, Dec 10: as
    long as the rear panel). The status LEDs' windows: one block under the panel, a tunnel in it down to each
    LED (walls between them: no light from one to the next), through a big hole in the case; each tunnel's top a
    translucent cap (a second material). The button over the tact switch: a square with chamfered corners in a
    slot, hung on 4 bridges at 45° from its corners (user, Dec 10: 90° apart, about 1 wide), at the panel's
    underside in pockets under its top skin: not on the bed (it prints on its top face) and they don't show. Its
    plunger goes down through a small hole to the switch; the case under the button is STOP lower (the lower
    level), so it stops there before it presses the switch too hard. One M snap at its right end (the socket
    beside the CB's room); a tongue at its left end goes under the case's top. It goes on after the CB and the
    rear panel: tilted TILT_IN, the tongue first, then the right end pressed down: the holes for the tunnels and
    the plunger take the turn."""
    from build123d import Axis, Face, Kind, Wire, extrude, offset

    top, part = kb.spec.lip_top, bay.part
    z0, room = top - PANEL, _placed(bay, part.keepout())
    strip = _block(kb, "rear strip")
    y0, y1 = max(y for _, y in strip.points) + KEYBOARD.side + 0.15, rear - EDGE  # case under it in front
    yc = (y0 + y1) / 2
    leds = [(bay.at * part.datums[f"led_{i}"]).position for i in range(1, 5)]
    switch = (bay.at * part.datums["button"]).position  # the tact switch's top
    small = next(e for e in part.extras if e.name == "small parts (top)")
    bottom = _placed(bay, part.board).max.Z + small.height + BOARD.side  # the tunnels end over the small parts
    w, cap, wall = WINDOW
    tunnels = rounded("tunnels", leds[0].X - w / 2 - wall, leds[0].Y - w / 2 - wall, leds[-1].X + w / 2 + wall, leds[-1].Y + w / 2 + wall, bottom, z0 + 0.1, wall)
    plunger = box("plunger", switch.X - PLUNGER[0] / 2, switch.Y - PLUNGER[0] / 2, switch.X + PLUNGER[0] / 2, switch.Y + PLUNGER[0] / 2, switch.Z + PLUNGER[1], z0 + 0.1)
    side, slot, ch = BUTTON
    width, thick, length = BRIDGE
    bx, by = switch.X, switch.Y + 0.8  # the button: the plunger 0.8 in front of its middle (room for the bridges)
    h = side / 2
    octagon = [(-h + ch, -h), (h - ch, -h), (h, -h + ch), (h, h - ch), (h - ch, h), (-h + ch, h), (-h, h - ch), (-h, -h + ch)]
    button = Face(Wire.make_polygon([(bx + x, by + y, 0) for x, y in octagon], close=True))
    around = offset(button, slot, kind=Kind.INTERSECTION).faces()[0]  # the slot's outline: its chamfers parallel

    def prism(face, za, zb):
        return Pos(0, 0, za) * extrude(face, amount=zb - za)

    ring = prism(around, z0 - 1.0, top + 1.0) - prism(button, z0 - 2.0, top + 2.0)
    pockets, bridges, ends = [], [], []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # from the middle of each chamfer, out at 45°
        mx, my, d = bx + sx * (h - ch / 2), by + sy * (h - ch / 2), (sx / math.sqrt(2), sy / math.sqrt(2))
        end = (mx + d[0] * (slot + length), my + d[1] * (slot + length))
        ends.append(end)
        pockets.append(_along((mx, my), end, width + 2 * slot, z0 - 1.0, top - SKIN))
        bridges.append(_along((mx - d[0] * 0.5, my - d[1] * 0.5), (end[0] + d[0] * 0.3, end[1] + d[1] * 0.3), width, z0, z0 + thick))
    under = prism(around, z0 - STOP, z0 + 0.01)
    stop = under + [_along((bx + sx * (h - ch / 2), by + sy * (h - ch / 2)), e, width + 2 * slot, z0 - STOP, z0 + 0.01) for (sx, sy), e in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ends)]
    px, py = x1 - TAB - 0.75, y1 - EDGE - HALF - 3.4  # the pin: its socket beside the CB's room, in front of the
    # rear panel's right one
    pivot = Axis((x0, 0, z0 + 0.8), (0, 1, 0))  # the tongue's top at the pocket's left end: it turns there
    grown = [_extruded(rounded("tunnels", *_grown(tunnels), tunnels.r + BAR_GAP)), _extruded(box("plunger", *_grown(plunger)))]
    turned = [g.rotate(pivot, -a) for a in (1.5, 3.0, 4.5, TILT_IN) for g in grown]  # the right end up
    return BarSpec(
        bay.name,
        name="control board: top panel",
        blocks=(
            rounded("plate", x0, y0, x1, y1, z0, top, ISLAND),
            box("tongue", x0 - 2.0, yc - 2.5, x0 + 0.5, yc + 2.5, z0, z0 + 0.8),  # under the case's top
            tunnels,
            plunger,
        ),
        cuts=(
            *(rounded(f"tunnel {i}", p.X - w / 2, p.Y - w / 2, p.X + w / 2, p.Y + w / 2, bottom - 1.0, top + 1.0, 0.8) for i, p in enumerate(leds, 1)),
            (ring + pockets) - bridges,  # the slot round the button and the bridges' pockets, the bridges left
        ),
        windows=tuple(rounded(f"cap {i}", p.X - w / 2, p.Y - w / 2, p.X + w / 2, p.Y + w / 2, top - cap, top, 0.8) for i, p in enumerate(leds, 1)),
        room=(stop, turned[0] + turned[1:]),  # the lower level under the button and its bridges; the turn in
        snaps=((px, py, z0),),
        snap=PANEL_SNAP,
        arms=(1.0, 0.0, 0.0),  # the socket's block's short side along X: close to the CB's room
        socket="case",
        print_up=(0.0, 0.0, -1.0),
        lifts=False,  # the tongue: it tilts out
    )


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


def _switch(bay):
    """The slide switch's knob (the datum: the middle of its end) and the rear of the switch's body (y), in K."""
    knob = (bay.at * bay.part.datums["slide_switch"]).position
    body = max(_placed(bay, c.shape).max.Y for c in bay.part.components if c.label.startswith("MSBR-1"))
    return knob, body


def _rear_row(bay) -> float:
    """The z of the USB-C opening and the RGB window: the middle of the USB-C receptacle's mouth."""
    usb = next(c for c in bay.part.components if c.label.startswith("UB227"))
    return _mouth_z(bay, usb)


def _slider_reach() -> float:
    """From the handle's middle to its slot's edge."""
    return HANDLE[0] / 2 + 0.25


def _slider_x(bay) -> tuple[float, float]:
    """The slider's body at rest, along X (user, Dec 10: it covers the slot, COVER past both its ends, at both ends
    of its travel)."""
    knob, _ = _switch(bay)
    half = SWITCH_TRAVEL + _slider_reach() + COVER
    return knob.X - half, knob.X + half


def control_board_rear_panel(kb, bay, rear: float, z0: float, z1: float, x1: float) -> BarSpec:
    """A rounded island in the case's rear face behind the CB (user, Dec 10: the sketch; as long as the top panel),
    REAR_PANEL thick in a recess; the case's wall in front of it has the openings. The USB-C opening (the
    prototype's: the plug's shell goes in, the overmold stays outside; flared outside) and the RGB LED's window
    (its outer CAP a translucent cap: a second material; a tunnel in the case brings the light from the LED) in
    a row at the USB-C's mouth; the slot for the slider's round handle in the middle of the panel's height (a
    frame all round it), chamfered outside. Snaps with the pins on it pointing forward into sockets in the case:
    an S at its left end, over the CB's room behind its top box (an M doesn't fit under the top panel's pocket),
    an M at its right end beside the CB's room. It goes on after the slider, from the rear, pressed in. Printed on
    its rear face (the pins stand)."""
    part = bay.part
    inner = _placed(bay, part.keepout()).max.Y  # the CB's room's rear
    face = rear - REAR_PANEL  # its front face: the recess's floor, where the pins start
    knob, _ = _switch(bay)
    u, rgb = (bay.at * part.datums["usb_c"]).position, (bay.at * part.datums["rgb_led"]).position
    hz, hs = _rear_row(bay), (z0 + z1) / 2  # the row; the handle's middle
    over = _placed(bay, part.board).max.Z + BOARD.ceiling  # the CB's room behind its top box
    xa, xb = _slider_x(bay)
    channel = xb + 0.15 + SWITCH_TRAVEL  # the slider's channel's right end
    xl, zl = xa - 0.15 - 0.8 - 3.75, over + 0.25 + 2.65  # the S pin: its socket's block (7.5 x 5.26 at beta 0)
    # left of the slider's channel, 0.25 over the CB's room
    x0 = xl - 3.2
    xr = x1 - 3.5  # the M pin: its socket beside the CB's room
    plate = _xz_plate(x0, x1, z0, z1, face, rear, ISLAND)
    window = (rgb.X, hz, 3.0, 1.6, 0.6)
    reach = _slider_reach()
    light = max(rgb.X - 2.25, channel + 0.8)  # the RGB light's tunnel: 0.8 of wall from the slider's channel
    return BarSpec(
        bay.name,
        name="control board: rear panel",
        blocks=(plate,),
        cuts=(
            _through_y(u.X, hz, 8.5, 3.0, 1.2, face - 1.0, rear, flare=0.2),  # the prototype's: 8.5 x 3.0, 8.9 x 3.4 outside
            _through_y(*window, face - 1.0, rear + 1.0),
            _through_y(knob.X + SWITCH_TRAVEL / 2, hs, 2 * reach + SWITCH_TRAVEL, 2 * reach, reach, face - 1.0, rear, flare=HANDLE[2], depth=HANDLE[2]),
        ),
        windows=(_through_y(*window, rear - CAP, rear),),
        room=(
            _through_y(u.X, hz, 8.5, 3.0, 1.2, inner - 0.2, face + 0.1),  # through the wall in front of it
            box("RGB light", light, rgb.Y, rgb.X + 2.25, face + 0.1, min(rgb.Z, hz) - 1.05, max(rgb.Z, hz) + 0.9),
        ),
        pocket=(_xz_plate(x0 - BAR_GAP, x1 + BAR_GAP, z0 - BAR_GAP, z1 + BAR_GAP, face, rear + 1.0, ISLAND + BAR_GAP),),
        snaps=((xl, face, zl, "S"), (xr, face, hs, "M")),
        snap=PANEL_SNAP,
        insert=(0.0, -1.0, 0.0),
        arms=(1.0, 0.0, 0.0),
        socket="case",
        print_up=(0.0, -1.0, 0.0),
        lifts=False,  # it comes out to the rear
        floor=False,
    )


def rear_panel_left(bay) -> float:
    """The rear panel's left end (the top panel's too): its S pin's tab left of the slider's channel."""
    xa, _ = _slider_x(bay)
    return xa - 0.15 - 0.8 - 3.75 - 3.2


def _xz_plate(x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, r: float):
    """A plate in a rear or front face: a rectangle in XZ with its corners rounded by r, from y0 to y1."""
    from build123d import Plane, RectangleRounded, extrude

    plane = Plane(((x0 + x1) / 2, y0, (z0 + z1) / 2), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(plane * RectangleRounded(x1 - x0, z1 - z0, r), amount=y1 - y0)


def _mouth_z(bay, usb) -> float:
    """The middle of the USB-C receptacle's mouth in z (its model's box also has the part over the board)."""
    from build123d import Box, Location

    u = (bay.at * bay.part.datums["usb_c"]).position
    cut = (bay.at * usb.shape) & Box(30, 0.05, 30).moved(Location((u.X, u.Y - 0.2, u.Z)))
    return cut.bounding_box().center().Z


def switch_slider(kb, bay, rear: float, hs: float) -> BarSpec:
    """The slide switch's slider (user, Dec 10: the sketch): in a channel in the case behind the CB's rear edge
    (the case above and below it, the board in front, the rear panel behind keep it there), a fork under the
    board round the switch's knob, a body behind the board that covers the rear panel's slot at both ends of
    its travel (no look inside), a round handle at `hs` out through the slot, HANDLE[1] proud of the rear face.
    It goes in from the rear after the CB (its fork slides onto the knob), before the rear panel. Printed on its
    left side."""
    knob, body = _switch(bay)
    b = _placed(bay, bay.part.board)
    face = rear - REAR_PANEL
    reach = _slider_reach()
    under = b.min.Z - BOARD.floor - BAR_GAP  # under the board
    floor = _placed(bay, bay.part.keepout(pockets=False)).min.Z + BAR_GAP  # on the CB room's floor
    front, edge = body + BOARD.side, b.max.Y + BOARD.side + BAR_GAP  # behind the board's rear edge: the body there
    edge = max(edge, _placed(bay, bay.part.keepout()).max.Y + BAR_GAP)  # behind the USB-C too
    low, high = min(floor, hs - reach - COVER), hs + reach + COVER
    xa, xb = _slider_x(bay)
    fa, fb = knob.X - 3.4, knob.X + 3.4  # the fork
    handle = _through_y(knob.X, hs, HANDLE[0], HANDLE[0], HANDLE[0] / 2, face - BAR_GAP - 0.5, rear + HANDLE[1])
    return BarSpec(
        bay.name,
        name="control board: switch slider",
        blocks=(
            box("fork", fa, front, fb, edge + 0.5, floor, under),
            box("body", xa, edge, xb, face - BAR_GAP, low, high),
            handle,
        ),
        outside=(handle,),  # proud of the rear face
        cuts=(box("fork's slot", knob.X - 0.65 - 0.15, front - 1.0, knob.X + 0.65 + 0.15, knob.Y + 0.25, -20.0, 20.0),),
        room=(
            box("its travel", fa - 0.15, front - 0.1, fb + 0.15 + SWITCH_TRAVEL, edge, floor - BAR_GAP, under + BAR_GAP),
            box("its channel", xa - 0.15, edge - BAR_GAP, xb + 0.15 + SWITCH_TRAVEL, face + 0.1, low - BAR_GAP, high + BAR_GAP),
        ),
        print_up=(1.0, 0.0, 0.0),
        lifts=False,  # it comes out the way it goes in
        floor=False,  # its channel goes lower than the CB's room
    )


def front_profile(kb, drop: float, dip: float, corner: float, edge: float) -> Profile:
    """The palm rest from the keyboard opening's front edge, the dip in front of the arrow keys (from the
    opening's corner left of them to the case's right side), the case's convex corners at the opening (the
    opening's reflex corners in front: beside the space bar's row and left of the arrows) rounded."""
    opening = next(r for r in kb.spec.room if r.name == "open over the keys")
    pts = list(opening.points)
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    corners = []
    for a, v, b in zip(pts[-1:] + pts[:-1], pts, pts[1:] + pts[:1]):
        turn = (v[0] - a[0]) * (b[1] - v[1]) - (v[1] - a[1]) * (b[0] - v[0])
        if turn * area < 0 and v[1] < -100.0:  # reflex, in front: the case's corner points into the opening
            sx = math.copysign(1, (a[0] - v[0]) + (b[0] - v[0]))
            sy = math.copysign(1, (a[1] - v[1]) + (b[1] - v[1]))
            corners.append((v[0] + sx * KEYBOARD.side, v[1] + sy * KEYBOARD.side, int(sx), int(sy)))
    start = max(y for _, y, _, _ in corners)
    arrows = max(x for x, _, _, _ in corners)  # the opening's corner left of the arrow keys
    side = max(x for x, _ in pts) + KEYBOARD.side
    plate = _block(kb, "plate")
    return Profile(start, drop, ((arrows, side + 10.0, dip),), corners=tuple(corners), corner=corner, ledge=plate.z1, edge=edge)


def _lip_front(kb) -> float:
    """The front face of the case's rear lip (over the keyboard's rear strip): the keys' room, pushed back on the
    keyboard's way in."""
    keys = _block(kb, "keys")
    back = sum(m.vector[1] for m in kb.spec.removal if isinstance(m, Slide))
    return max(y for _, y in keys.points) + back + KEYBOARD.side


def channels(kb, cb, ab, battery, base: float, ab_base: float, up) -> tuple[tuple[str, Prism], ...]:
    """The FFC cables from the AB's rear edge to the CB's front: under the AB bar's cutout, then under the plate.
    The flat bay between the battery's hole and the CB's room (user, Dec 10): its floor at `base` (the bars'
    underside), the CB's room's wall as high as the board (it holds it), open up into the keyboard's room. The
    battery cable's trench in it: from the cell's front corner (the hole there in front of it) to the CB's
    battery connector over the board (its loop in there, or in the way in front of the cell). The AB's ceiling
    one level (user, Dec 10: no 2 steps to support): over the board, as high as its room goes when it's lifted
    over post 1's boss, the case over its front edge only (AB_LIP). The rooms with the gaps for the printer's
    `up` (in K)."""
    sockets = [_placed(ab, c.shape) for c in ab.part.components if c.label.startswith("FH34SRJ")]
    c0, c1 = min(s.min.X for s in sockets) - 0.35, max(s.max.X for s in sockets) + 0.35
    a, c = _placed(ab, ab.part.board), cb.keepout(up, pockets=False).bounding_box()
    cb_way = c.min.Y + sum(m.vector[1] for m in cb.removal if isinstance(m, Slide))  # its room's front
    ffc = box("FFC cables", c0, a.max.Y + 1.0, c1, cb_way + 1.0, ab_base - BAR_GAP, 0.1)
    hole = battery.hole
    hx1, front = max(x for x, _ in hole.points), _placed(battery, battery.part.body()).min.Y - sum(ENVELOPE[:2]) - BAR_GAP
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor
    flat = box("flat bay", hx1, cb_way, c.min.X, 0.0, base, strip + 0.1)
    trench = box("battery cable", hx1 - 1.1, front, c.min.X - 1.0, 0.0, -3.5, base + 0.01)
    k = ab.keepout(up).bounding_box()
    lift = next(m.vector[2] for m in ab.removal if isinstance(m, Slide) and m.vector[2] > 0)
    # clear of the AB room's faces (OCCT got faces lying on each other wrong: a self-intersection): 0.5 in from its
    # sides (a ledge over the board's side edges), 1.0 in from its rear, one layer over its top when lifted
    over = box("over the adapter board", k.min.X + 0.5, k.min.Y + AB_LIP, k.max.X - 0.5, k.max.Y - 1.0, a.max.Z, k.max.Z + lift + 0.2)
    return (("FFC cables", ffc), ("flat bay", flat), ("battery cable", trench), ("over the adapter board", over))


@lru_cache
def t420_case(kb_angle: float = KB_ANGLE, on: str = PRINTED_ON, walls: Walls = WALLS) -> Case:
    """The case at kb_angle, printed on its `on` (Frames.printed_on: the gaps follow the print)."""
    kb, ab, battery = t420(), adapter_board(), framework_battery()
    ab_at, k = adapter_board_at(kb, ab), (BATTERY_AT * battery.keepout()).bounding_box()
    cell = (BATTERY_AT * battery.body()).bounding_box()
    cb, lip = control_board(), _lip_front(kb)
    forward = math.ceil((CONTROL_BOARD_AT * cb.keepout()).bounding_box().max.Y - lip)  # its rear out from under the lip
    ahead = math.ceil(k.max.Y - lip)  # the battery's too
    front = cell.min.Y - sum(ENVELOPE[:2]) - BAR_GAP  # the envelope's wall in front of the cell
    hole = box("battery hole", k.max.X - BATTERY_HOLE, front - ahead, k.max.X, k.max.Y, k.min.Z, k.max.Z)
    cb_bay = Bay("control board", cb, CONTROL_BOARD_AT, (Slide((0, -forward, 0)), Slide((0, 0, LIFT))))
    battery_bay = Bay("battery", battery, BATTERY_AT, (Slide((0, -ahead, 0)), Slide((0, 0, LIFT))), hole)
    ab_bay = Bay("adapter board", ab, ab_at, adapter_board_way(kb, ab, ab_at))
    board = _placed(cb_bay, cb.board)
    base = board.max.Z + BAR_GAP  # the CB bar's and the battery bar's underside: the flat bay's floor
    room = _placed(cb_bay, cb.keepout(pockets=False))
    ry = front - CLEAR - 3.5  # the battery bar's right pin: in the flat bay, its socket in front of the cable's trench
    left = (room.min.X - CLEAR - HALF, ry - 2 * HALF - 1.5)  # the CB bar's: in front of it, its tab behind the plate
    envelope, battery_bar = battery_parts(kb, battery_bay, base, (k.max.X + CLEAR + HALF, ry))
    rear = room.max.Y + walls.rear  # the case's rear face: the CB's room is the rearmost
    bottom = k.min.Z - walls.floor  # the case's bottom at kb 0
    right = max(x for b in kb.spec.blocks if isinstance(b, Prism) for x, _ in b.points) + KEYBOARD.side + walls.side
    x0, x1 = rear_panel_left(cb_bay), right - EDGE  # both panels (user, Dec 10: as long as each other)
    z0, z1 = bottom + 0.7, kb.spec.lip_top - EDGE  # the rear panel
    panels = (
        control_board_top_panel(kb, cb_bay, rear, x0, x1),
        control_board_rear_panel(kb, cb_bay, rear, z0, z1, x1),
        switch_slider(kb, cb_bay, rear, (z0 + z1) / 2),
    )
    ab_bar = adapter_board_bar(kb, ab_bay)
    bars = (control_board_bar(kb, cb_bay, left), envelope, battery_bar, ab_bar, *panels)
    up = tuple(Frames.printed_on(kb_angle, on).print_up)
    cuts = channels(kb, cb_bay, ab_bay, battery_bay, base, _placed(ab_bay, ab.board).max.Z + BAR_GAP, up)
    profile = front_profile(kb, **PROFILE) if PROFILE else None
    return Case(CaseSpec("ThinkPad T420 case", kb, (cb_bay, battery_bay, ab_bay), walls, Frames.printed_on(kb_angle, on), bars, cuts, FEET, profile))


# %% Preview
# Preview: the case (see-through), the keyboard and the parts in it, the bars and panels, the feet, the prototype
if __name__ == "__main__":
    import time

    from ocp_vscode import show

    SHOW_BARS = True  # the bars and panels in their places, their windows, the feet (M5)
    LEG_ANGLE = 3.5  # the legs shown: for this angle more (one of LEG_ANGLES)
    SHOW_ROOMS = False  # True: every room too (what the case is cut by)
    SHOW_PROTOTYPE = True  # True: the Fusion prototype's case, to compare (reference/, if you have it)

    start = time.time()
    case = t420_case()
    body = case.body
    print(f"built in {time.time() - start:.0f} s: {len(body.faces())} faces, {body.volume / 1000:.0f} cm3")
    colors = {"keyboard": "gray", "control board": "seagreen", "battery": "orange", "adapter board": "royalblue"}
    rows = [(body, "case", "khaki", 0.5)]
    rows += [(shape, name, colors.get(name, "black"), 1) for name, shape in case.parts().items()]
    if SHOW_BARS:
        rows += [(bar, f"bar: {name}", "sandybrown", 1) for name, bar in case.bars.items()]
        rows += [(w, f"windows: {name}", "lightcyan", 0.8) for name, w in case.windows.items()]
        rows += [(r, f"rubber {k}", "dimgray", 1) for k, r in enumerate(case.rubber(), 1)]
        for name, (leg, pad) in case.legs(LEG_ANGLE).items():
            rows += [(leg, f"{name} ({LEG_ANGLE:g}°)", "sandybrown", 1), (pad, f"{name}: pad", "dimgray", 1)]
    if SHOW_ROOMS:
        rows += [(room, f"room: {name}", colors[name], 0.2) for name, room in case.rooms.items()]
        rows += [(layer.solid, f"layer: {layer.under} / {layer.over}", "red", 0.6) for layer in case.layers]
    if SHOW_PROTOTYPE:
        from rethink_case.keyboards.t420 import prototype

        if "case" in (proto := prototype()):
            rows += [(proto["case"], "prototype: case", "lightgray", 0.15)]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Stack-up
# Stack-up: what's where in z, the bottom and what sets it
if __name__ == "__main__":
    x0, x1, y0, y1 = case.extent
    print(f"outline {x1 - x0:.2f} x {y1 - y0:.2f} (x {x0:.2f}..{x1:.2f}, y {y0:.2f}..{y1:.2f})")
    print(f"{'':52} {'lowest':>8} {'highest':>8}")
    for what, z0, z1 in case.stackup():
        print(f"{what:52} {z0:8.2f} {z1:8.2f}")
    print("height on the desk:", ", ".join(f"{k} {v:.2f}" for k, v in case.heights().items()))
    print("the underside needs (along the desk's up, the lowest sets it):")
    for what, z in sorted(case.lowest.items(), key=lambda kv: kv[1]):
        print(f"  {what:20} {z:8.2f}")

# %% Check
# Check: valid, the parts at rest, the ways out, thin places, standoffs, the bars, overhangs, the printer
if __name__ == "__main__":
    from rethink_case.checks import H2D, fits, overhangs, overlaps, problems

    print("problems:", problems(body) or "none", f"| {len(body.solids())} solid(s)")
    print("parts touching the case:", overlaps(case.parts(), {"case": body}) or "none")
    print("ways out through the top, outside the keyboard's opening:", case.cuts_top() or "none")
    for layer in case.layers:
        print(f"thin layer removed: {layer.thickness:.2f} between {layer.under} (under) and {layer.over}, {layer.area:.0f} mm2")
    print("rooms closer than 1 mm:", case.thin_walls() or "none")
    for post, rooms in case.standoffs().items():
        print(f"standoff under {post}: {'the case' if not rooms else 'cut by ' + ', '.join(rooms)}")
    for name, bar in case.bars.items():
        size = bar.bounding_box().size
        snaps = ", ".join(f"beta {beta:g}" for _, beta in case.snaps[name])
        print(f"{name}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.2f}, {bar.volume / 1000:.2f} cm3, snaps {snaps or 'none'}, problems: {problems(bar) or 'none'}")
    print("bars touching the case or a part at rest, or each other (without the snaps' pins):", case.bars_touching() or "none")
    print("bars that can't be lifted out (the ones that should):", case.bars_stuck() or "none")
    print("legs' snaps:", ", ".join(f"beta {beta:g}" for _, beta in case.leg_snaps))
    print("notes:", case.notes or "none")
    ok, size = fits(body, case.frames.kb_to_print, H2D)
    print(f"fits the {H2D.name}: {ok} ({size.X:.1f} x {size.Y:.1f} x {size.Z:.1f})")
    print(f"overhangs steeper than 45° (print_angle {case.frames.print_angle:g}), the biggest:")
    for o in overhangs(body, case.up)[:8]:
        c = o.center
        print(f"  {o.area:8.0f} mm2, worst {o.worst:4.0f}°, around ({c.X:7.1f}, {c.Y:7.1f}, {c.Z:5.1f})")

# %% Angles
# Angles: every kb_angle x print direction of STUDY in a table, and the cases side by side on the desk. The first
# run builds the new sweeps (minutes per new print_angle - kb_angle), then they come from the cache
if __name__ == "__main__":
    print(f"{'kb':>4} {'on':7} {'valid':5} {'front':>6} {'rear':>6} {'set by':14} {'cm3':>5} {'g PETG':>6} {'print size':>21} {'ceilings':>9} {'slopes':>7}  (mm2 steeper than 45°)")
    rows = []
    for angle in STUDY[0]:
        for on in STUDY[1]:
            c = t420_case(angle, on)
            s = c.summary()
            size = " x ".join(f"{v:.0f}" for v in s["size"])
            print(f"{angle:4g} {on:7} {str(s['valid']):5} {s['front']:6.1f} {s['rear']:6.1f} {s['set_by']:14} {s['volume']:5.0f} {s['filament']:6.0f} "
                  f"{size:>21} {s['ceilings']:9.0f} {s['slopes']:7.0f}" + ("" if s["fits"] else "  doesn't fit"))  # fmt: skip
        c = t420_case(angle)  # on the desk: as printed on PRINTED_ON
        at = Pos(0, len(rows) * 100, 0) * c.frames.kb_to_desk
        rows += [(at * c.body, f"case at {angle:g}°", "khaki", 1), (at * c.keyboard.body(), f"keyboard at {angle:g}°", "gray", 1)]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Crops
# Crops: the CROPS of the case at KB_ANGLE, turned for printing (PRINTED_ON) and on the bed, side by side
if __name__ == "__main__":
    crops = {name: case.crop(*box) for name, box in CROPS.items()}
    for name, piece in crops.items():
        size = piece.bounding_box().size
        print(f"{name:18} {size.X:5.1f} x {size.Y:5.1f} x {size.Z:5.1f}, {piece.volume / 1000:5.1f} cm3, problems: {problems(piece) or 'none'}")
    show(*(Pos(k * 70, 0, 0) * piece for k, piece in enumerate(crops.values())), names=list(crops))

# %% Export
# Export into 3D-models/ReThink_case (STEP and 3MF), turned for printing and on the bed: the case at each of ANGLES
# (printed on PRINTED_ON), each bar and panel (its windows a body of their own), the legs, the crops. Not in git
if __name__ == "__main__":
    from build123d import Compound
    from cad_tools import export

    from rethink_case import EXPORTS
    from rethink_case.frames import on_bed

    EXPORT = True  # True: export on every run (a file changes only when the geometry did)
    if EXPORT:
        for angle in ANGLES:
            c = t420_case(angle)
            export(on_bed(c.body, c.frames.kb_to_print), EXPORTS / f"T420_case_skeleton_{angle:g}deg", formats=("step", "3mf"))
            for name, (part, windows) in c.bars_printed().items():
                shape = Compound([part, windows]) if windows is not None else part  # the windows: a body of their own
                export(shape, EXPORTS / f"T420_{name.replace(': ', '_').replace(' ', '_')}_{angle:g}deg", formats=("step", "3mf"))
            for legs in LEG_ANGLES:
                pieces = [piece for leg, pad in c.legs_printed(legs) for piece in (leg, pad)]  # the pads: a body each
                export(Compound(pieces), EXPORTS / f"T420_legs_{legs:g}deg_for_case_{angle:g}deg", formats=("step", "3mf"))
        for name, piece in crops.items():
            export(piece, EXPORTS / f"T420_crop_{name.replace(' ', '_')}_{KB_ANGLE:g}deg_on_{PRINTED_ON}", formats=("step", "3mf"))
