"""The T420 case (M3, M4, M5 sixth try, M7 first try: off): the keyboard (keyboards/t420.py) and the parts under
it, laid out as in the Fusion prototype (user, Dec 9: "prototype layout is good and optimal"), with its features.

Layout, in the keyboard frame K (keyboard.py), from the prototype's assembly (ReThink_T420.step):
    control board  under the rear strip on the right, 6 further back than the prototype's and 1.5 higher (user,
                   Dec 10: room for the windows and the button; its battery connector behind the keyboard's
                   rear strip, so it can go up: the USB-C higher in the rear face): x 39.95..134.95, its top
                   face at 0.0. Way out: forward 21 (its rear from under the case's rear lip), then up
    battery        Framework's, under the rear strip on the left, its bottom at -5.25 (the prototype: -5.75), in
                   a hole for the biggest cell (README: 85 x 35 x 6.5, its swell room on top) with 1 of envelope
                   round it: the cell at the hole's right end (its cable towards the control board), FORWARD in
                   front of the hole's rear (user, Dec 18: its cable leaves its rear side and turns towards the
                   board there), the hole's right end 4.8 short of the CB's room (user, Dec 17: its cable is short).
                   With its envelope: forward 21 (its rear from under the rear lip), then up
    adapter board  plugged into the keyboard's connector from below: its top face on the mezzanine datum, its
                   socket's middle under the connector. Way out (user, Dec 10): back until just in front of
                   post 1's room, up over the case under post 1 (its boss stays in the case), back the rest
                   of 20, then up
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

Features (M5 sixth try; user Dec 10: rounded corners, the bars simpler, the battery's envelope a case):
    bars           a flat plate per board and for the battery (BAR thick, printed on its top face, the pins up),
                   its corners rounded (nothing to catch on), an M pin at each end into a socket in the case, the
                   case open over it up to the keyboard. The boards' bars: the underside on the part's top,
                   trapezoid hooks over its edge (45° both sides), a rib along the edge (the part's thickness: it
                   can't slide out), a cutout under the top skin for the FFC cables (through the rib: the bar
                   bridges them). The CB's: one rectangle in front of the board, from the flat bay to past the
                   board's right end (it covers the FFC cables), its right hook wide (user, Dec 11); it lifts from
                   the empty way in front of it (the finger room) and a pit in front of its right end. The AB's:
                   behind the board on the shelf round post 1, a slot round the post (it moves on the keyboard's
                   way in: the case's hole there, user Dec 13), its pins in the middle between finger cutouts at its
                   ends: UNDER under the bar, their corners FINGER_R, clear of the bar's round corners (user, Dec
                   11). The battery's: a plain bar in front of the envelope (it stops it sliding out), under
                   the keyboard's rooms, over all of the hole's way (user, Dec 18), a skirt along its front down
                   to the hole's floor: a long cable's slack lies under it (user, Dec 17); its right end past the
                   hole as deep as its left (user, Dec 18), its +X+Y corner cut away (the cable comes up there into
                   the flat bay), a pin in the middle of each end, a finger cutout in front of each (under the
                   keyboard's plate). The CB's bar stands on the floor under it (user, Dec 18): over the flat bay,
                   on the deeper floor, on its way's floor; over the FFC tunnel its keel only
    envelope       round the battery (user, Dec 10): a solid block that fills the hole, a pocket for the cell
                   (through for 6.5 thick cells, on a floor for thinner ones), a U slot for its cable from the top
                   that stops short of the bottom (user, Dec 17: the wall joined under it), its outer edges
                   rounded; its top flat, 7.0 over the hole's floor (user, Dec 18: the cell 6.5 and 0.5 of swell;
                   it was 7.75, up to under the rear strip, and met the keyboard's bracket and cables). Held down
                   (user, Dec 18) where the case is over it: ledges along the hole's left and rear walls 0.2 over
                   it, the ceiling between 0.5 over it (HOLD); it slides back under them. One per cell; it slides in with the cell. The slot where the
                   cell's cable leaves: Framework's (short; user, Dec 18) out of its rear side into a room behind
                   the cell for the turn, then through the right end in line with the PicoBlade; the 503450's
                   (5-6 cm) through the front, into the store under the battery bar. The 503450 (user, Dec 20:
                   measured, it didn't fit) END_WALL further left than Framework's (its right wall 2.0), in the
                   middle across (the front and rear walls alike), snug at its sides, room at its far end's corners
                   for the pouch's folded spikes; its slot flush with the pocket's right wall (the cable leaves the
                   corner itself)
    flat bay       between the battery and the CB (user, Dec 10; Dec 18: one floor, it was a mess of floors and
                   walls): the battery bar's underside, from the CB's way's front back to the board's front and
                   on into the CB's way as far as the deeper floor under the board's bottom box; no wall in front
                   of the board; both bars' sockets in it. Beside the board the channel to the CB's battery
                   connector (as high as the plug's box: one ceiling), its floor 0.3 from the board's front back
    AB's ceiling   one level over all of the AB (user, Dec 10: no 2 steps to support; Dec 13: over its front edge
                   too), 0.5 of case over its sides, square corners (a ceiling). Where the keyboard's plate is over
                   the AB's front edge (AB_LIP), open up to it (no thin flap under the plate)
    CB top panel   a rounded island in the case's top, as long as the rear panel: 4 windows over the status LEDs
                   (a tunnel each in one block; translucent caps), a button over the tact switch on 4 bridges at
                   45° from its round corners, hidden under its skin, 0.4 over the panel's underside (the case's
                   flat top under the panel stops it, a plunger presses the switch), an M snap at its right end, a
                   tongue under the case at its left, a peg near it down into the case (user, Dec 20: it stops
                   the panel sliding out along X). TOP_WALL shorter at its rear: a wall between its pocket and the
                   rear panel's recess. It goes in tilted (the holes for its tunnels, plunger and peg take the turn)
    CB rear panel  a rounded island in the rear face: the USB-C opening (a recess round it for the plug's
                   overmold), the RGB LED's window (a translucent cap over a tunnel from the LED), the slider's
                   slot (chamfered) in a frame. A tongue at its left end under the recess's end (the CB higher
                   leaves no room for a snap there), an M snap at its right (beside the CB's room), a peg near the
                   tongue forward into the case (user, Dec 20: it slid out along X as it bulged). Its filler inside
                   as high as the plate (one ceiling over the recess), over the slider's body too (its top guide).
                   It goes in turned: the left end first, slid left, the right end pressed in
    switch slider  in a channel behind the CB (the case above and below, CEILING over it, its corners square),
                   a fork in the board's notch round the switch's knob (0.15 from the board, as high as its top),
                   its body from just behind the board's edge (user, Dec 10: 0.15) to the rear panel, a round
                   handle 1 proud of the rear face, its end rounded; its body covers the slot at both ends of its
                   travel
    channels       the FFC cables from the AB to the CB (under the AB bar, a tunnel down to 2.0 over the
                   underside all the way under the CB bar)
    legs           (LEGS, legs.py; plan H2, Dec 18) silicone strips in slots: 3 along the front, 2 at the rear;
                   a folding leg at each rear corner (PETG, a silicone cap), folded flush in a pocket
    profile (M7)   the palm rest 2.0 under the top, sloping down to the front face, the sides with it, a
                   chamfer between them, on round the opening at the top (along the rear lip, round the top
                   bar's notch); the opening's corners 1.0 seen from above, its edge at the palm rest rounded
                   0.5; the outer top edges rounded (PROFILE). No rounds inside (WALLS)

Putting it together (the keyboard off): the AB (down behind its place, forward 10.6, down 1.7, forward 9.4: into
the keyboard's connector later), its bar (press the pins in). The battery in its envelope (down, back 21), its
bar. The CB (down in front, back 21), its bar. The switch slider from the rear (its fork onto the knob), moved to
its USB-C end; the rear panel: its left end in, slid left 1.6 (its tongue under the case), its right end pressed
in. The top panel (tilted, its left tongue first, then press the right end down). The keyboard, its screws. The
strips (bowed, both tabs in, pressed flat), the folding legs (in at an angle, one peg first). The Assembly cell plays it in the viewer (assembly_movie: the CB's side first).

Cells: Setup → The case → Preview → Assembly → Stack-up → Check → Small features → Angles → Crops → Export. All but the first two
run only when you run THIS file.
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

from build123d import Pos, Vector  # noqa: E402

from rethink_case.case import BAR_GAP, BarSpec, Bay, Case, CaseSpec, Profile, Walls  # noqa: E402
from rethink_case.clearance import BOARD, KEYBOARD  # noqa: E402
from rethink_case.frames import Frames  # noqa: E402
from rethink_case.keyboard import Prism, box, filleted, rounded  # noqa: E402
from rethink_case.keyboards.t420 import CORNER as KB_CORNER, DRAINS, WIDTH, t420  # noqa: E402
from rethink_case.legs import FoldingLeg, Legs, Strip  # noqa: E402
from rethink_case.logo import Logo, logo_faces  # noqa: E402
from rethink_case.moves import Slide  # noqa: E402
from rethink_case.parts.adapter_board import adapter_board  # noqa: E402
from rethink_case.parts.battery import Battery, framework_battery  # noqa: E402
from rethink_case.parts.control_board import control_board  # noqa: E402
from rethink_case.printing import INTO  # noqa: E402

# %% The case
# The case: its parameters, the bars, panels, channels, feet and profile, t420_case()
KB_ANGLE = 0.0  # degrees, the rear up: the prototype's (flat)
PRINTED_ON = "bottom"  # or "rear": see Frames.printed_on
ANGLES = (0.0,)  # the ones Export writes. Other angles parked (user, Dec 13: the rear legs will tilt it; the code
# still takes any kb_angle, the slow tests build 3.0): ANGLES = (0.0, 3.0) brings them back
STUDY = (ANGLES, ("bottom",))  # the Angles cell's table: kb_angles x print directions ("rear" too, to compare)
LIFT = 12.0  # the last move of every way out: up past the case's top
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
BATTERY_AT = Pos(-5.75, -2.0, -5.8)  # the battery frame's origin: the middle of its bottom face (FORWARD in front
# of the hole's rear: 7.0 till Dec 18). 0.05 lower than the
# prototype's (user, Dec 9: 0.5 higher; Dec 18: 0.35 lower again, a floor of 1.8 under it, its top under the keyboard's
# cables' bracket; Dec 18 again: 0.2 lower still, a floor of 1.6): the cell's top 0.7, 0.3 under the bracket (1.0),
# its room (HEADROOM) and the envelope's top 1.05. At the hole's right end (its cable
# towards the CB) and rear (its cable's way to the CB's connector short): the hole's rear as far back as the CB's room.
# 11.8 further right than till Dec 17 (-17.55; user, Dec 17: as close to the PicoBlade as it goes): the hole's right
# end at 35.0, 4.8 short of the CB's room (the cable's channel and a wall); Framework's cable (15-20, their teardown
# video) has about 14 to the plug. The pins that were in that gap went into the CB's way (IN_WAY)
FORWARD = 9.0  # Framework's cell this far in front of the hole's rear (user, Dec 18: its cable leaves its rear side
# near the end towards the CB and turns towards the CB behind it; the slot in the envelope's end then in line with the
# PicoBlade's plug, y 1.75..12.05: the cable out at y 11.05). Cells whose cable doesn't leave the rear (the 503450's)
# stay against the hole's rear. The hole is where it was (BATTERY_AT 9.0 further forward)
BEND = 4.0  # the room behind Framework's cell for its cable's turn (user, Dec 18), from the side it leaves to the
# side it turns to (x: from the cable's exit to the cell's end); the slot through the envelope's end in its middle
HEADROOM = 0.35  # all the room over a cell (Battery.headroom; user, Dec 18: 0.5 of swell is enough, the cell's room
# 6.5 + 0.5 = 7.0 high, was 7.8: 0.15 under the cell (PARTS' floor gap), so 0.35 over it). The envelope as high
BIGGEST = Battery("the biggest cell (README: 85 x 35 x 6.5)", 85.0, 35.0, 6.5, headroom=HEADROOM)  # the hole fits it
WALL = 1.0  # the envelope round the biggest cell (user, Dec 10): the hole that much bigger all round
END_WALL = 1.0  # a cell whose cable doesn't leave its rear (the 503450's) this much further left than Framework's:
# the envelope's right wall 2.0 beside it (user, Dec 20: thicker); across it in the middle (the front and rear walls
# alike, user Dec 20; till then against the rear)
ENVELOPE = (2.0, 0.5)  # the envelope's corners seen from above, its outer top and bottom edges rounded
CABLE_SLOT = (3.0, 1.5)  # the envelope's slot for the cell's cable (user, Dec 17, sketch "Battery": a U from the top
# that stops short of the bottom, the envelope's wall joined under it; till Dec 17 a notch through all of it): its
# width, its round bottom this far under the cable's exit. Where the cable leaves (Battery.cable_out): through the right
# end for Framework's (straight to the PicoBlade), through the front for the 503450's (into the store under the bar)
SKIRT = 1.2  # the battery bar's wall along its front, down to the hole's floor (user, Dec 17: a long cable's slack goes
# under the bar, in the hole's way in front of the envelope): the store's front. The bar covers all of the hole's way
# (user, Dec 18: it was 5.75 deep, the store under it as narrow): the skirt at the way's front
HOLD = (1.5, 0.2, 0.5)  # what holds the envelope down (user, Dec 18: from the walls, as the adapter board): ledges
# this wide along the hole's left and rear walls where the case is over it (behind the keyboard's room), this far over
# the envelope's top (its edges rounded 0.5: 1.0 over its flat top); the ceiling between them this far over it (room
# for the overhang's sag: supports or waves). Till Dec 18 the hole went up to under the rear strip, 1.1 over it
CORNER = (6.0, 5.0)  # the battery bar's +X+Y corner cut away, x from its right end, y from its back (user, Dec 18: the
# 503450's cable, out of the envelope's front at x 31.45, comes up out of the store there into the flat bay: the bar's
# underside lay on the flat bay's floor)
IN_WAY = 3.2  # the CB bar's left pin this far into the CB's way (user, Dec 17: the gap between the battery's hole and
# the CB, where it was, is the hole's now): its socket 7.0 wide, x 39.5..46.5, in the way's floor (z -1.05), 0.3 from
# the deeper floor under the board's bottom box (x 46.8); the CB bar's left end at 39.9. On a post down to the flat
# bay's floor (user, Dec 18: it stood on the way's floor, 1.35 over the flat bay's). The battery bar's right pin was
# there too till Dec 18 (user: the CB bar was cut round it): now RIGHT_PIN
RIGHT_PIN = 0.7  # the battery bar's right socket this far from the hole's way (x 35.0: the socket from 35.7; user,
# Dec 18: forward of the bar, the CB bar not cut, its old place the cable's): the pin at (39.2, -31.9), in the middle of
# the bar's right end (user, Dec 18: as deep as its left end, y -39.85..-23.95; it was a tab 6.2 deep)
OUT_BACK = 20.0  # the adapter board's way back in all: its front out from under the palm rest
SNAP = "M"  # the bars' snap fits (SnapShroom's table): the pins on the bars, the sockets in the case (user, Dec 10)
BAR = 1.8  # the bars' thickness (user, Dec 10: flat, printed on the top face, the pins up; 0.2 more: a stiffer
# bridge over the FFC cables. It fits: the AB bar's top 0.1 under the keyboard's cables, the CB bar's 0.2 under the
# rear strip)
RIB = 1.2  # a bar's rib along the part's edge, as deep as the part is thick there: the part can't slide out
STOP_RIB = 3.0  # the CB and AB bars' rib: wider, and down to the board's room's floor (user, Dec 15: the CB's 1.2 rib,
# as deep as the board, was too small a stop; Dec 16: the AB's too. Its room's floor is the board's underside's level
# all along: the rib there already went down to it)
KEEL = 0.7  # the CB and AB bars thicker under their plates, in the board's way (user, Dec 15: 1.8 too soft, 2.5; over
# them the keyboard's rear strip and plate, so down; Dec 16: the AB's too, from its rib back to the shelf), not over
# the FFC cables
CB_BAR = 13.45  # the CB bar's depth (user, Dec 10: all of it as deep as its wide part was; it covers the FFC cables)
LIP = 1.4  # how far a bar's hooks reach over the part's edge (trapezoids, user Dec 10)
AB_HOOK = 0.8  # the AB bar's long hook on the left (user, Dec 10: one, less deep)
TAB = 3.1  # round a pin: the bar's half width (M: Ø4.2, 1 all round)
ROUND = 1.5  # the bars' corners, seen from above (user, Dec 10: rounded, nothing to catch on)
HOOK_ROUND = 0.5  # the hooks' corners
CLEAR = 0.5  # a socket's block this far from a room
HALF = 4.25  # an M socket's block (8.5 x 7.0 at beta 90): its half, either way
BAR_SKIN = 0.8  # a bar's top over the cutout for the FFC cables (bridged)
FINGER = 10.0  # the cutouts to lift a bar by (user, Dec 10: a finger, open up to the keyboard)
FINGER_R = 0.5  # their corners, seen from above (user, Dec 11: smaller: a big one left slivers where it met the bar)
UNDER = 1.0  # how far they go under the bar (user, Dec 11: more than FINGER_R, the walls cross the bar's edge straight)
MIN_BLOCK = 3.0  # case left standing between two cuts narrower than this goes (user, Dec 18: small blocks in the CB's way)
FFC_FLOOR = 2.0  # the FFC cables' tunnel goes down to this over the underside (user, Dec 10: 1 to 2; Dec 11: 2)
DRAIN = (1.0, 0.75, 1.6)  # the drain slots (user, Dec 17: margins fine): this much wider than the plate's cutout each
# side, under the plate behind its front edge, forward into the case's front wall past the gap (2.5 in all, user Dec
# 18: 3.65 too much); pills seen from above (user, Dec 18: round ends); up to the plate's top
# (an opening about 2 high into the pocket, under the lip: not seen from the top; the palm rest gets thinner later)
AB_LIP = 2.0  # the strip over the AB's front edge: open up to the keyboard's plate where the plate is over it, else
# as high as the rest (user, Dec 13: one ceiling over all of the AB)
PANEL = 2.0  # the CB's top panel: its thickness, in a pocket in the case's top (user, Dec 15: 1.6 bent and bulged out
# on the printed crop when its tongue wasn't fully in)
PANEL_SNAP = "M"  # the panels' snap fits
EDGE = 2.0  # the panels (islands, user Dec 10): at least this far from the case's edges
INSET = 0.5  # and their right and rear ends this much more in (user, Dec 10: the rear panel clear of the case's
# round corner)
LONGER = 6.0  # both panels this much longer to the left than the slider and the rear panel's tongue need (user, Dec
# 13: room for a bigger logo on the top panel)
ISLAND = 2.0  # their corners, rounded
WINDOW = (3.0, 0.8, 1.2)  # the status LEDs' windows: rounded square's side, the translucent cap's thickness, the
# tunnels' block's walls round them
HOLE = 0.4  # round the top panel's tunnels' block and plunger in their holes (user, Dec 10: more room to tilt in)
BUTTON = (6.0, 0.4, 1.0)  # the CB's button: its square's side (user, Dec 11: bigger), the slot round it, its
# corners' fillets (user, Dec 11: not chamfers; the bridges meet the arcs' middles)
BRIDGE = (1.2, 0.4, 3.5)  # its 4 bridges, at 45° from its corners (90° apart; user, Dec 10: about 1 wide, 1 to 3
# layers; Dec 15: 1.2, prints more repeatably): width, thickness (at the button's underside: not on the bed), length
SKIN = 0.6  # the panel's top skin over the bridges' pockets: they don't show
PLUNGER = (2.0, 0.1)  # the button's plunger: its square's side, its gap over the switch
STOP = 0.4  # the button's travel to the case under it: the switch clicks at 0.35 (0.1 to it, then its own 0.25). The
# button and its bridges start this far over the panel's underside, in a recess of the panel: the case under the
# panel is the stop, flat (user, Dec 15: the lower level in the case moved into the panel; the stop over the CB's
# ceiling as thick as it can be)
TILT_IN = 6.0  # degrees: the top panel goes in tilted, its tongue first; the holes for its tunnels and plunger
# take the turn (its M pin clears the case's top at 3.5)
REAR_PANEL = 1.5  # the CB's rear panel: its plate's thickness, in a recess in the rear face, its inner face just
# behind the USB-C's room. Under the CB's ceiling, but where the USB-C and the slider are (its inside recess), it goes
# on in to the board's room: the wall behind the board (user, Dec 15: 2.0 thick, no case wall in front of it; the
# rear face 0.4 nearer the board, the panel with a recess inside)
REAR_LOW = 1.7  # its bottom over the case's underside (the case under it 1.6: the underside's edge is chamfered 1.0)
RGB_WINDOW = 3.0  # the RGB LED's window: a rounded square (user, Dec 10), its tunnel as big
CAP = 0.8  # the RGB window's translucent cap: its thickness
OVERMOLD = None  # a recess round the USB-C opening for the plug's overmold: (width, height, depth). None: no recess
# (user, Dec 15: it doesn't print well; the rear face nearer the board instead, WALLS.rear)
TONGUE = (2.5, 1.2, 5.0)  # the rear panel's tongue at its left end: how far into the case, thick, high. The
# filler going on left (its inner face the CB room's rear wall), in the middle of the panel's height (user, Dec 16:
# was 3.0 x 0.85 under the board's level; taller, thicker, flat with the inside face as the top panel's), SLOT round it
TOP_TONGUE = (2.0, 1.0)  # the top panel's tongue at its left end: how far under the case, thick (user, Dec 15: taller)
SLOT = 0.1  # round both tongues in their slots (user, Dec 15: less room; the rear one had 0.15 to 0.25)
SAG = 0.2  # more over both tongues: their slots' ceilings are overhangs in the case (printed on its bottom) and can
# sag a layer (user, Dec 16)
PRY = (5.0, 1.5, 0.6)  # the notches to lift the panels by (user, Dec 15: back, for a small flathead or tweezers;
# Dec 16: bigger, 5 x 1.5; at the top panel's right end in the middle of its depth, at the rear panel's right end in
# the middle of its height, only through the plate: the snap's socket block is behind it): along the panel's edge,
# into the case from it, past the panel's inner face (the top panel's)
PEG = (2.0, 0.6, 0.15, 11.5)  # a peg on each panel near its tongue (user, Dec 20: the rear panel slid out along X
# as it bulged; a feature that stops it sliding holds it taut): its square's side, how long, the gap round it in its
# hole, how far right of the panel's left end its middle is (far enough that it clears the case while the rear panel
# slides left turned TURN_IN: 0.3; then it swings straight in). The rear panel's points forward into the case wall
# behind the CB (y 16.15..18.05), the top panel's down through its pocket's floor into the CB's room
TOP_WALL = 1.5  # the top panel this much shorter at its rear (user, Dec 20: 1 to 1.5): a wall 1.15 thick stands
# between its pocket and the rear panel's recess, up from the CB's ceiling to the top
GUIDE = 0.15  # over the slider's body, under the rear panel's filler (user, Dec 20: no top guide for the slider)
TURN_IN = 4.0  # degrees: the rear panel's right end out while its left end goes in (its M pin out of the socket)
HANDLE = (4.0, 1.0, 0.5, 0.8)  # the switch slider's round handle (user, Dec 10): its diameter, how far it stands
# out of the rear face, the chamfer round its slot, its end rounded
COVER = 1.0  # the slider's body covers its slot this far at both ends of its travel: no look inside
SLIDER = (0.15, 1.0)  # its body behind the board's edge (user, Dec 10: 0.1 to 0.2; Dec 11: its fork too), its
# corners rounded (its channel's aren't: a ceiling bridges better square)
CEILING = 0.3  # over the slider's fork, under the case (user, Dec 11: 0.2 to 0.3; a bridge sags, it mustn't lock).
# Over its body the channel goes up to the CB's ceiling (user, Dec 16: one overhang; the wall over the fork holds it)
SWITCH_TRAVEL = 3.0  # the slide switch's knob slides 3 mm along +X, towards USB-C (user, Dec 9)
# Legs (user, Dec 16: sketch "Legs"; Dec 17: plan H, a coupon first: rethink_case/legs.py, cell "Legs coupon"; Dec 18:
# into the case, H2, with the third coupon's values before it is printed)
STRIP = Strip(  # silicone (cast; TPU no grip, user Dec 17), front and rear (0°); the section the user's (Dec 16): 3.3 of case under the USB-C's room
    length=40.0,  # 3 at the front, 2 at the rear (plan item 24)
    inside=1.4,  # the lip, and the tabs 1.4 over it: the 2.9 split about in half (user, Dec 16)
    tab_h=1.4,
    over=0.1,  # over the tabs (user, Dec 16)
    ceiling=0.4,  # 2 layers over the tabs' room: 1.4 + 1.4 + 0.1 + 0.4 = 3.3 (user, Dec 16: "like 0.4")
    out=1.0,  # under the underside (user, Dec 16)
)
LEG_TILT = 5.0  # degrees the open legs tilt the case (user, Dec 17, the coupon printed: 3° was an estimate, 3 to 6
# is right, the shorter the leg the stronger; 5: the arms need the length, see arm_len)
LEG_SPAN = 174.0  # from the front strips' middle line to the open legs' caps, along Y (Dec 18: the palm rest 10 longer, was
# 163; test_t420_legs checks the case's against it)
LEG_LEAN = 2.0  # open, the leg leans this far past plumb on the desk (foot behind the hinge: the weight holds it on its
# stop). H1 leaned 2 (5 past square at 3° tilt); the second coupon 1 (user, Dec 17: the force more vertical); user,
# Dec 17, the second coupon printed: back to H1's, it was better
FOLDING_LEG = FoldingLeg(  # PETG + silicone cap, at both rear corners (plan items 25-27; second try Dec 17, the coupon printed)
    width=13.3,  # the 17.75 from the CB's room (x 129.1) to the side face, all of it (user, Dec 17): the pocket 13.7, the holes
    # 8.5 each side of its middle (x 137.55): 0.05 into the CB's room (no wall there, user; the peg's end flush with it),
    # 0.8 to the side face (at least 0.8, user). User, Dec 17 (second coupon): longer pegs, the leg 0.4 narrower for them
    thick=5.0,  # the axis 2.5 up: 0.9 of wall under the holes; beside the CB 6.5 of case: 1.1 over the pocket
    reach=round(LEG_SPAN * math.tan(math.radians(LEG_TILT)) + 1.0, 2),  # over the span from the front strips to the foot, plus the strips' 1.0
    past=LEG_TILT + LEG_LEAN,  # open past square to the underside, on its stop
    cap=1.2,  # silicone 50A (user, Dec 17: TPU gave no grip and peeled off; a friend's 50A sample: grippy, squishy enough)
    cap_wall=1.0,  # cast onto a tenon 3.0 long: 1.2 at the end, 1.0 on the sides and inner face
    tenon_hole=(6.0, 1.4),  # one slot through the tenon (user, Dec 17: small round holes print off size): 0.8 of tenon each side
    cap_out=1.0,  # the cap under the tenon too (user, Dec 17, second coupon: silicone won't stick to PETG, the tenon all
    # round in it): the tenon 1.0 off the bed, its arms' first layer off the shoulder (wave overhangs), the bars a layer up
    draft=2.0,  # the cap's sides and inner face (user, Dec 17: "some taper angle" to demold): 0.15 narrower at its end
    cap_round=1.5,  # the end's edge the open leg stands on (user, Dec 17: "slightly"; second coupon: a bigger fillet there):
    # 0.8 of silicone over the tenon's corner
    cap_edge=0.5,  # the cap's other edges (user, Dec 17: "slight chamfer or fillets on the remaining ones")
    peg=3.0,  # user, Dec 17: 2 might be too little, 2.5 or 3
    peg_in=1.6,  # user, Dec 17 (printed): too short, too much chamfered, almost straight: 1.1 straight (H1: 0.5); second
    # coupon: still slightly longer: 1.4 straight
    chamfer=0.2,
    hole_gap=0.05,  # the holes Ø3.1 (user, Dec 17, second coupon: Ø3.2 too large, the pegs move in them)
    peg_flat=0.6,  # the bottom as printed cut flat (user, Dec 17: room for the wave overhang): at 1.6, a layer's top
    arm=2.0,  # user, Dec 17: the arms too bendy; second coupon: still too easy in and out, at an angle most. 2.0 bent 0.8
    arm_len=11.0,  # over 11.0: 2.0 % strain, 2.4 times as stiff as 1.5 (the middle stays 7.5: the same click)
    slot=0.9,  # half a peg (user, Dec 17: it goes in at an angle, one peg first, the arms share the other's 1.6;
    # pulled along x, no peg comes out on one arm's bend), 0.1 more
    spring=1.0,  # the click: H1's 1.0 the user's best (Dec 17); the middle 7.5 (H1 7.4): the same click. The coupon also has 1.2
    ridge_out=0.45,  # the ridge 0.45 out of the round end, pressed 0.35 in between the notches
    ride=0.35,
    finger=(10.0, 3.0),  # a scoop in front of the folded leg to open it (user, Dec 17): width, depth
)
LEGS = Legs(  # into the case (H2, user Dec 18: "add the newly made legs"; plan item 24, the places Dec 17)
    STRIP,
    FOLDING_LEG,
    front=(-115.0, 0.0, 115.0),  # x -135..-95, -20..20, 95..135: the corners and the middle (the sketch), 5.0 behind the front face
    rear=((-90.0, 14.0), (80.0, 14.0)),  # x -110..-70 (solid) and 60..100 (under the CB: 4.5 of case, a 1.6 ceiling); not
    # under the USB-C (the rear panel's recess, 1.4) nor the slider's channel (x 114..122)
    folding=((-137.55, 12.0), (137.55, 12.0)),  # the right one from the CB's room (x 129.1) to the side face (user, Dec
    # 17), the left one its mirror image; the axis at y 12: the pocket and scoop y -11.6..15 between the CB bar's right
    # socket (y < -12.1) and the rear panel's (y > 17)
)
LEG_SPRINGS = (1.0, 1.2)  # the coupon's legs (Dec 17, second coupon): H1's 1.0 click, and a firmer one (user, Dec 17: both work well)
LEG_HOLE_WALLS = (-0.05, 0.8)  # the coupon's case past the holes as at the right rear corner: open into the CB's room, 0.8 to the side face
WALLS = Walls(front=18.55, rear=1.65, floor=1.6, edge=1.0, round=0.0, rim=0.0)  # the front: the palm rest 10 longer
# than the default's 8.55 (user, Dec 18: 0.5 to 1 cm; 1 cm: every slope 10 longer, the TrackPoint buttons' 19.85, the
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
# inside and outside, from the pocket's floor up (the keyboard's own, keyboards/t420.py CORNER, here KB_CORNER; the first try's R2
# from the plate's top up, 1.0 under it, dropped); the chamfer all round it at the top, behind the sides too: along
# the rear lip and round the top bar's notch, the 1.0 x 1.5 of case left beside the keys' way out at the lip's ends
# (x ±143..±144, y -2.85..-1.35) gone; the edge where the palm rest meets the opening rounded 0.5 all along (it was
# the inside rounds' where they reached: here and there)
LOGO_BOTTOM = Logo(-1.1, -67.2, 121.0, up=(1.0, 1.0, 0.0))  # grooved 0.4 into the underside (user, Dec 11: a big
# one, "stealth": the groove's ceiling prints as a bridge, a texture unlike the bed's; Dec 13: bigger, as the
# prototype's). Its middle (x, y) and width; up: its top as you look at the underside. The prototype's, measured on
# its STEP: as big, 45° across the middle, post 1's screw hole between two letters (3.3 from the groove); the AB
# bar's left socket 0.85 over it. None: no logo
LOGO_PANEL = 22.0  # mm wide (less if it doesn't fit: ISLAND from the panel's left end and from the windows' hole,
# LOGO_EDGE from its front and rear): grooved into the CB's top panel left of its windows (user, Dec 11: a small one
# above the keyboard, stealth too: the panel prints on its top face; Dec 13: a little bigger). 0: none
LOGO_EDGE = 1.5
SHARP = (box("rear ledge", -130.0, 1.55, 25.0, 1.75, 5.3, 5.5), box("beside the CB", 39.6, -10.0, 40.0, 17.0, -1.3, 0.5))
# edges that stay sharp (not rounded): the ledge's front edge at y 1.65, z 5.4, in front of the rear lip (user, Dec
# 16: its round removed); the CB's room's left edge at x 39.8, where the battery cable's channel (z 0.3) drops into
# the room, beside all of the board (user, Dec 18: no round beside the board; there was one at y 3.75..16.15)
KNOWN_SMALL = 37  # the case's small faces (Case.small_features) when last looked at (Dec 20: 38 on Dec 19, 53 on Dec 18; the top panel's
# holes, the AB's ceiling cut, the wall beside the AB, the legs' lead-ins fixed. Left: the palm rest's front-face strips,
# the drains' ends, the AB room's corners and its port's ledges, the battery's ledges, ...; the user goes through them in
# the cell "Small features"): test_t420_small_features fails on more
LAND = 1.5  # the case the lip in front of the CB's top panel stands on: from the rear strip's room to the panel's
# pocket (user, Dec 13: the lip between the keyboard's opening and the pocket stood on 0.1 of case)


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


def _room(kb, name: str):
    """One of the keyboard's rooms (its cables underneath: a template, keyboards/t420.py), by the start of its name."""
    return next(r for r in kb.spec.room if r.name.startswith(name))


def _with_hooks(name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, hooks, edge: str,
                within: tuple[float, float] | None = None) -> Prism:
    """A bar's plate seen from above: the rectangle x0..x1, y0..y1 with trapezoid hooks on its `edge` ("front":
    y0, reaching -Y; "rear": y1, reaching +Y), its corners rounded (ROUND, the hooks' HOOK_ROUND). Each hook
    (a, b, tip): a..b at its tip, at y `tip`, its sides at 45° down to the edge (user, Dec 10). `within` (x0, x1):
    the room the hooks reach into (the board's): a hook's side, with the round at its root and its pocket's
    BAR_GAP, ends inside it, the hook that much narrower (user, Dec 18: the CB bar's right hook's root round, x
    134.95..135.31, cut a small round into the case's wall past the room's end, x 135.1)."""
    if within is not None:
        m = HOOK_ROUND + BAR_GAP  # the root's round reaches HOOK_ROUND tan 22.5° along the edge, its pocket BAR_GAP more
        hooks = tuple((max(a, within[0] + m + abs(tip - (y1 if edge == "rear" else y0))), min(b, within[1] - m - abs(tip - (y1 if edge == "rear" else y0))), tip) for a, b, tip in hooks)
    pts, radii = [], []
    if edge == "front":
        pts, radii = [(x0, y0)], [ROUND]
        for a, b, tip in sorted(hooks):
            d = y0 - tip
            pts += [(a - d, y0), (a, tip), (b, tip), (b + d, y0)]
            radii += [HOOK_ROUND] * 4
        pts += [(x1, y0), (x1, y1), (x0, y1)]
        radii += [ROUND] * 3
    else:
        pts, radii = [(x0, y0), (x1, y0), (x1, y1)], [ROUND] * 3
        corner = True  # the plate's left rear corner: its own, or a hook's side starts there
        for a, b, tip in sorted(hooks, reverse=True):
            d = tip - y1
            if a - d < x0 + ROUND:  # its side would start in the corner's round or past the plate's end (user,
                # Dec 18: a sliver face): it starts at the corner, the hook that much narrower
                pts += [(b + d, y1), (b, tip), (x0 + d, tip), (x0, y1)]
                radii += [HOOK_ROUND] * 4
                corner = False
                continue
            pts += [(b + d, y1), (b, tip), (a, tip), (a - d, y1)]
            radii += [HOOK_ROUND] * 4
        if corner:
            pts += [(x0, y1)]
            radii += [ROUND]
    return filleted(name, pts, z0, z1, radii)


def _open_over(name: str, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> Prism:
    """The room over a bar's plate x0..x1, y0..y1 (its hooks not: they stay under the board's room's ceiling), from
    its top z0 up into the keyboard's room (z1): it lifts out there once the keyboard is off (the case would be a
    thin layer over it anyway). As big as its pocket, its corners round as the plate's, from inside the pocket's
    top: it goes in BarSpec.over, fused with the pocket, so the pocket's walls go straight up (user, Dec 13: 0.05
    bigger and from the plate's top, it left ledges round the pocket)."""
    return rounded(name, x0 - BAR_GAP, y0 - BAR_GAP, x1 + BAR_GAP, y1 + BAR_GAP, z0 + BAR_GAP / 2, z1 + 0.1, ROUND + BAR_GAP)


def _finger(name: str, x: float, y: float, z0: float, z1: float) -> Prism:
    """A cutout to lift a bar by: FINGER square round (x, y), its corners FINGER_R, from under the bar's underside
    up into the keyboard's room."""
    return rounded(name, x - FINGER / 2, y - FINGER / 2, x + FINGER / 2, y + FINGER / 2, z0, z1 + 0.1, FINGER_R)


def _ffc_way(bay, label: str) -> tuple[float, float]:
    """x0, x1 of the FFC cables at a board: its FFC sockets (the label's start), 0.35 more each side."""
    sockets = [_placed(bay, c.shape) for c in bay.part.components if c.label.startswith(label)]
    return min(s.min.X for s in sockets) - 0.35, max(s.max.X for s in sockets) + 0.35


def control_board_bar(kb, bay, left: tuple[float, float], post_z: float, deep: tuple[float, float], tunnel: tuple[float, float]) -> BarSpec:
    """In front of the CB (user, Dec 10: a flat rectangle of BAR, printed on its top face, CB_BAR deep): its
    underside BAR_GAP over the board's top, a rib along the board's front edge (STOP_RIB wide, as deep as the board,
    deeper where the board's room is: it can't slide out), a keel under the plate in front of it (KEEL: stiffer),
    trapezoid hooks over the board's front corners (the mounting holes: no parts there; 45° both sides).
    Its pins at its ends: the left one in the CB's way at `left` (x, y: behind the battery bar's; user, Dec 17), the
    right one past the board's room. Down to the floor under it (user, Dec 18: it floated 0.45 to 2.45 over it, and
    its left pin stood on a post): over the flat bay a block down to `post_z` (its floor), its left corners the
    plate's, to the FFC tunnel (`tunnel`, x: over the deeper floor's first 1.6, `deep`, 0.6 over it); right of the
    tunnel down to the deeper floor under the board's bottom box swept forward, then to the way's floor, short of
    the pit in front of its right end; over the tunnel the keel only; the sockets in the case. (Dec 17 till 18
    its front left corner was cut away round the battery bar's right end: user, Dec 18, not cut.) A cutout under its top skin for the FFC cables, through the rib: it
    bridges them. The case open over it up to the keyboard's rear strip; it lifts from the empty way in front of
    it (the finger room), and past the board's right end from a pit in front of it (user, Dec 11)."""
    b, room = _placed(bay, bay.part.board), _placed(bay, bay.part.keepout(pockets=False))
    base = b.max.Z + BAR_GAP
    top = base + BAR
    back = b.min.Y - BOARD.side  # the rib's back: the board's room's front
    front = back - CB_BAR
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor  # the case's top there
    (lx, left_y), rx = left, room.max.X + CLEAR + HALF
    x0, x1 = lx - TAB, rx + TAB
    tip = b.min.Y + LIP
    # the left one to the small parts; the right one from 0.4 right of the last header column (x 125.0; user, Dec 11:
    # wider, R5 under the column is further in than LIP), over the mounting hole's pad
    hooks = ((b.min.X + LIP, b.min.X + 6.55, tip), (b.max.X - 8.0, b.max.X - LIP, tip))
    # the board's room in front of it (its way in) goes down to the box under the board, swept forward: the rib that
    # deep over that box's length, BAR_GAP over its floor and in from its ends (user, Dec 15: down to z -3.05)
    under = next(r for r in bay.part.regions() if r.side == "bottom" and r.pocket is None)
    u, at = under.area.bounding_box(), bay.at.position
    floor = b.min.Z - under.height
    way = room.min.Y + sum(m.vector[1] for m in bay.removal if isinstance(m, Slide))  # the room's front
    inset = BAR_GAP + 0.05
    from build123d import Box

    ky0, ky1 = max(front, way + inset), back - STOP_RIB + 0.01  # the keel's front and back

    def floor_at(x: float) -> float:  # the CB's way's floor in front of the board
        return (bay.room() & Pos(x, (ky0 + ky1) / 2, 0.0) * Box(0.1, 0.1, 50.0)).bounding_box().min.Z

    (t0, t1), (d0, d1) = tunnel, deep
    rx1 = room.max.X - UNDER - BAR_GAP  # short of the pit in front of its right end
    # each from its front back to the board's room (under the rib: one underside there), as the rib, deep, ends
    ux1 = u.max.X + at.X - inset  # the rib, deep's right end
    floors = (
        filleted("keel: over the flat bay", ((x0, front), (t0 - BAR_GAP, front), (t0 - BAR_GAP, back), (x0, back)), post_z, base + 0.01, (ROUND, 0.0, 0.0, HOOK_ROUND)),
        box("keel: on the deeper floor", t1 + BAR_GAP, ky0, ux1, back, floor + BAR_GAP, base + 0.01),
        box("keel: on the way's floor", ux1 - 0.01, ky0, rx1, back, floor_at((d1 + rx1) / 2), base + 0.01),
    )
    return BarSpec(
        bay.name,
        name="control board: bar",
        blocks=(
            _with_hooks("plate", x0, front, x1, back, base, top, hooks, "rear", within=(room.min.X, room.max.X)),
            # as long as the board: its pocket (BAR_GAP bigger) inside the board's room (user, Dec 13: as long as the
            # room, it cut 0.1 into the room's end walls)
            # from the block over the flat bay on (user, Dec 18: their square ends stood out of the plate's round corners)
            box("rib", t0 - BAR_GAP - 0.01, back - STOP_RIB, b.max.X, back, b.min.Z, base),
            box("rib, deep", u.min.X + at.X + inset, back - STOP_RIB, u.max.X + at.X - inset, back, floor + BAR_GAP, b.min.Z + 0.01),
            box("keel", t0 - BAR_GAP - 0.01, ky0, room.max.X - inset, ky1, base - KEEL, base + 0.01),
            *floors,
        ),
        cuts=(
            # through the rib; as wide as the tunnel under it and BAR_GAP more, as the blocks beside it end (user, Dec 18:
            # it was the CB's sockets' way, x 48.6..75.2, the blocks' ends 48.4 and 75.3: slivers)
            box("FFC cables", t0 - BAR_GAP, front - 1.0, t1 + BAR_GAP, back + 1.0, floor - 1.0, top - BAR_SKIN),
        ),
        snaps=((lx, left_y, post_z), (rx, (front + back) / 2, base)),  # the right one on the plate (the pit beside it)
        # past the CB's way in front of it, the case stood up to the keyboard in front of its right end (user,
        # Dec 11: no finger room there): a pit, from under its underside up into the keyboard's room. UNDER under
        # the bar, its left end as far into the CB's way, its right end short of the bar's round corner: its walls
        # cross the bar's edge and the way's straight (user, Dec 11: no slivers from the corners' rounds)
        pry=(rounded("right finger", room.max.X - UNDER, front - 5.0, x1 - ROUND - 0.5, front + UNDER, base - 1.5, strip + 0.1, FINGER_R),),
        over=(_open_over("over the bar", x0, front, x1, back, top, strip),),
        snap=SNAP,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def adapter_board_bar(kb, bay, tunnel: float, up) -> BarSpec:
    """Behind the AB (user, Dec 10: on the shelf round post 1, as the old model; flat, as the CB's): a plate
    from the board's rear edge back over the shelf (where the AB's way goes up over post 1's boss), its underside
    BAR_GAP over the board's top, a rib along the rear edge, two trapezoid hooks over it (the FFC sockets free: a
    long shallow one on the left, AB_HOOK; LIP on the right), a slot round post 1 (it moves through on the
    keyboard's way in): the case's hole there, the keyboard's room round the post (for the printer's `up`), BAR_GAP
    bigger (user, Dec 13: they didn't match). A cutout under its top skin for the FFC cables, through the rib. Its
    pins in the middle of the shelf (user, Dec 10), between finger cutouts at its sides and the FFC cables' tunnel
    (its right end at `tunnel`): the sockets in the case under it (the floor 2.15: 4.6 under its underside). The
    case open over it up to the plate."""
    from build123d import Box

    ab = bay.part
    b, keep = _placed(bay, ab.board), _placed(bay, ab.keepout())
    slides = [m.vector[1] for m in bay.removal if isinstance(m, Slide)]
    shelf, way = keep.max.Y + slides[0], keep.max.Y + sum(slides)  # the shelf's front, the room's rear end
    base = b.max.Z + BAR_GAP
    top = base + BAR
    front, x0, x1 = keep.max.Y, keep.min.X, keep.max.X  # against the board's rear edge, as wide as its room
    inset = BAR_GAP + 0.05  # the keel in from the room's walls (its pocket inside the room)
    py = (shelf + way) / 2  # the pins and the fingers: the middle of the shelf
    c0, c1 = _ffc_way(bay, "FH34SRJ")
    post = next(p for p in kb.posts if p.name == "post 1")
    hole = (kb.room_of("post 1: room", up=up) & Pos(post.x, post.y, (base + top) / 2) * Box(30.0, 30.0, top - base)).bounding_box()
    # the post moves along Y only (back, then the turn about X): seen from above its room is round at both ends
    slot = (hole.min.X - BAR_GAP, hole.min.Y - BAR_GAP, hole.max.X + BAR_GAP, hole.max.Y + BAR_GAP)
    back = max(py + TAB + 1.0, slot[3] + 2.0)  # 2 of bar behind post 1's slot
    plate = _block(kb, "plate").z0 - KEYBOARD.floor  # the case's top there: under the plate
    reach = UNDER  # the finger cutouts under the bar's ends
    side = 7.0 / 2 + 0.65  # the socket's block (its short side along X) and room to the fingers and the tunnel
    lx, rx = x0 + reach + side, (tunnel + x1 - reach) / 2
    # the fingers by the pins, but along the bar's straight ends, 0.5 clear of its round corners (user, Dec 11: a
    # finger's edge through a corner's round left a sliver)
    fy = min(max(py, front + ROUND + 0.5 + FINGER / 2), back - ROUND - 0.5 - FINGER / 2)
    dl, dr = front - (b.max.Y - AB_HOOK), front - (b.max.Y - LIP)  # how far each hook reaches from the plate
    hooks = (  # their 45° sides clear of the plate's round corners and of the FFC cables' way
        (max(b.min.X + 1.0, x0 + ROUND + dl + 0.3), (b.min.X + c0) / 2 + 7.0, b.max.Y - AB_HOOK),  # the left two of
        # before as one, shallower (user, Dec 10)
        (c1 + dr + 0.1, x1 - ROUND - dr - 0.3, b.max.Y - LIP),
    )
    return BarSpec(
        bay.name,
        name="adapter board: bar",
        blocks=(
            _with_hooks("plate", x0, front, x1, back, base, top, hooks, "front"),
            # the rib down to the room's floor (the board's underside's level all along its way back: a rib as
            # deep as the board goes all the way down), the keel behind it back to the shelf (user, Dec 16: as the CB's)
            box("rib", x0 + ROUND, front, x1 - ROUND, front + STOP_RIB, b.min.Z, base),
            box("keel", x0 + inset, front + STOP_RIB - 0.01, x1 - inset, shelf - inset, base - KEEL, base + 0.01),
        ),
        cuts=(
            rounded("post 1", *slot, base - 1.0, top + 1.0, (slot[2] - slot[0]) / 2),
            box("FFC cables", c0, front - 1.0, c1, back + 1.0, b.min.Z - 1.0, top - BAR_SKIN),
        ),
        snaps=((lx, py, base), (rx, py, base)),
        pry=(_finger("left finger", x0 + reach - FINGER / 2, fy, base - 1.5, plate), _finger("right finger", x1 - reach + FINGER / 2, fy, base - 1.5, plate)),
        over=(_open_over("over the bar", x0, front, x1, back, top, plate),),
        snap=SNAP,
        arms=(1.0, 0.0, 0.0),  # the socket's block's short side along X: between the fingers and the tunnel
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )


def battery_home(kb, battery) -> tuple[float, ...]:
    """x0, y0, x1, y1, z0, z1 of the battery's hole without its way out: the biggest cell's keepout with WALL of
    envelope round it and BAR_GAP round that, from the cell's right end and FORWARD behind its rear; from the floor under the cell to
    0.1 into the keyboard's room (no faces on each other)."""
    k = (BATTERY_AT * battery.keepout()).bounding_box()
    big = BIGGEST.keepout().bounding_box().size
    side = WALL + BAR_GAP
    x1, y1 = k.max.X + side, k.max.Y + FORWARD + side  # Framework's cell FORWARD in front of the rear
    return (x1 - big.X - 2 * side, y1 - big.Y - 2 * side, x1, y1, k.min.Z, _block(kb, "rear strip").z0 - KEYBOARD.floor + 0.1)


def cell_at(cell: Battery) -> Pos:
    """Where a cell sits in the battery's hole: as Framework's, its right end and rear against the same walls of
    the envelope; its top as high (a thinner cell on the envelope's floor). A cell whose cable leaves its rear
    side FORWARD in front of the hole's rear (Framework's: BATTERY_AT); any other END_WALL further left and in the
    middle across the hole (user, Dec 20; Dec 18: against the rear)."""
    fw = framework_battery()
    k, c = (BATTERY_AT * fw.keepout()).bounding_box(), cell.keepout().bounding_box()
    z = BATTERY_AT.position.Z + fw.thickness - cell.thickness
    if cell.cable_out == "rear":
        return Pos(k.max.X - c.max.X, k.max.Y - c.max.Y, z)
    rear = k.max.Y + FORWARD  # the biggest cell's room's rear: its middle across
    middle = rear - BIGGEST.keepout().bounding_box().size.Y / 2
    return Pos(k.max.X - END_WALL - c.max.X, middle - c.center().Y, z)


def cable_exit_y(cell: Battery) -> float:
    """y in K where the cell's cable leaves the envelope's right end (cable_out "end" or "rear"): for "rear" the
    middle of the room behind the cell (BEND); for "end" where it leaves the cell."""
    at = cell_at(cell)
    if cell.cable_out == "rear":
        return (at * cell.keepout()).bounding_box().max.Y + BEND / 2
    return (at * cell.datums["cable"]).position.Y


def battery_envelope(kb, cell: Battery, home: tuple[float, ...]):
    """The envelope for `cell` (user, Dec 10): a solid block that fills the battery's hole (BAR_GAP in from its
    sides), from the hole's floor as high as the biggest cell's room (user, Dec 18: 7.0, HEADROOM; till then up to
    BAR_GAP under the keyboard's rear strip, 7.75: it met the keyboard's bracket and cables). Its corners round,
    its outer top and bottom edges rounded (it slides in). A pocket for the cell (its keepout at cell_at): through
    for the thickest cells, a floor under thinner ones. A U slot for the cable (cable_slot), the wall joined under
    it. Its top flat (user, Dec 18: over the cell and its swell, it doesn't rattle; Dec 18 before: cut under the
    keyboard's cables' bracket and stairs, the Battery cell shows where they meet it). Solid: the slicer makes it
    hollow."""
    from build123d import Compound, Part

    x0, y0, x1, y1, z0, _ = home
    g, (corner, edge) = BAR_GAP, ENVELOPE
    top = envelope_top(home)  # the biggest cell's room: 7.0
    solid = _extruded(rounded("envelope", x0 + g, y0 + g, x1 - g, y1 - g, z0, top, corner)).solids()[0]
    try:
        solid = solid.fillet(edge, [e for e in solid.edges() if abs(e.tangent_at(0.5).Z) < 0.5])  # the top and bottom outlines
    except ValueError:  # OCCT says no: square edges
        pass
    at = cell_at(cell)
    k = (at * cell.keepout()).bounding_box()
    low = z0 - 1.0 if cell.thickness >= BIGGEST.thickness - 1e-6 else k.min.Z  # through, or on a floor
    pocket = box("cell", k.min.X, k.min.Y, k.max.X, k.max.Y, low, top + 1.0)
    # the folded seal's spikes (Battery.ears; user, Dec 20: the 503450 didn't fit), as deep as the pocket
    corners = [_extruded(box("ear", e.min.X, e.min.Y, e.max.X, e.max.Y, low, top + 1.0)) for e in ((at * c).bounding_box() for c in cell.corners())]
    return Part(Compound([solid]).wrapped) - [_extruded(pocket), *corners, *cable_slot(cell, x1 - g, y0 + g, top)]


def cable_slot(cell: Battery, x1: float, y0: float, top: float):
    """The envelope's slot for the cell's cable (user, Dec 17, sketch "Battery"): a U open at the top, CABLE_SLOT[0]
    wide, its round bottom CABLE_SLOT[1] under the cable's exit, from the cell's pocket out through the envelope's
    wall: its right end (x1) for a cable that leaves the cell's end (Framework's: straight to the PicoBlade), its
    front (y0) for one that leaves the front side (the 503450's: into the store under the bar). A cable that
    leaves the rear side (Framework's, user Dec 18) first goes into a room behind the cell (BEND deep, from the
    cable's exit to the cell's end, its floor as low as the U's bottom), then out through the right end in that
    room's middle (cable_exit_y). Under them the wall goes on: the envelope stays one ring. A slot through the
    front never past the pocket's right wall (user, Dec 20: the 503450's cable leaves the corner itself; a bit of
    wall beside it pinched it): flush with it. In K, at cell_at."""
    from build123d import Box, Cylinder

    at = cell_at(cell)
    k, c = (at * cell.keepout()).bounding_box(), (at * cell.datums["cable"]).position
    (w, under), up = CABLE_SLOT, top + 1.0
    zc = c.Z - under + w / 2  # the round bottom's axis
    if cell.cable_out in ("end", "rear"):
        a, b = k.max.X - 0.1, x1 + 1.0
        m = Vector((a + b) / 2, cable_exit_y(cell), 0.0)
        u = Pos(m.X, m.Y, (zc + up) / 2) * Box(b - a, w, up - zc) + Pos(m.X, m.Y, zc) * Cylinder(w / 2, b - a, rotation=(0, 90, 0))
    else:
        a, b = y0 - 1.0, k.min.Y + 0.1
        m = Vector(min(c.X, k.max.X - w / 2), (a + b) / 2, 0.0)
        u = Pos(m.X, m.Y, (zc + up) / 2) * Box(w, b - a, up - zc) + Pos(m.X, m.Y, zc) * Cylinder(w / 2, b - a, rotation=(90, 0, 0))
    if cell.cable_out != "rear":
        return [u]
    z0, bx0 = zc - w / 2, c.X - w / 2  # the turn's room: as low as the U's bottom, from the cable's left side
    turn = box("the cable's turn", bx0, k.max.Y - 0.1, k.max.X + 0.1, k.max.Y + BEND, z0, up)
    return [u, _extruded(turn)]


def envelope_top(home: tuple[float, ...]) -> float:
    """z of the envelope's top: as high as the biggest cell's room over the hole's floor (7.0)."""
    return home[4] + BIGGEST.keepout().bounding_box().size.Z


def envelope_hold(kb, home: tuple[float, ...], up) -> tuple[tuple[str, Prism], ...]:
    """What holds the envelope down (user, Dec 18: as the adapter board): where the case is over the battery's hole
    (behind the keyboard's room), its ceiling HOLD[2] over the envelope (room for the overhang's sag: supports or
    waves), ledges HOLD[0] wide along the hole's left and rear walls HOLD[1] over it; the envelope slides back under
    them (its way out: forward, then up where the keyboard's room is over it). Under the keyboard the hole open up
    into the keyboard's room, as before. Cuts in K (the hole itself goes up to the ledges)."""
    from build123d import Box, Location

    x0, y0, x1, y1, _, z1 = home
    ahead = battery_ahead(kb, home)
    ledge, ceiling = envelope_top(home) + HOLD[1], envelope_top(home) + HOLD[2]
    over = kb.keepout(up=up) & Box(x1 - x0, 60.0, z1 - ledge).moved(Location(((x0 + x1) / 2, (y0 + y1) / 2, (ledge + z1) / 2)))
    open_y = over.bounding_box().max.Y  # the keyboard's room over the hole: its rear
    return (
        ("battery: under the keyboard", box("battery: under the keyboard", x0, y0 - ahead, x1, open_y, ledge - 0.01, z1)),
        ("battery: over the envelope", box("battery: over the envelope", x0 + HOLD[0], open_y - 0.1, x1, y1 - HOLD[0], ledge - 0.01, ceiling)),
    )


def battery_bar_top(kb, x0: float, x1: float, front: float, back: float) -> float:
    """z of the battery bar's top: 0.15 under the keyboard's rooms over it, x0..x1, front..back (the room of the
    cables' bracket; the cables' up the step, measured, user Dec 17: they slope up over its front, the stairs of their
    room; under the plate, user Dec 18: the bar covers the hole's way). Flat: it prints on its top face (a notch in it
    would be a long bridge)."""
    from build123d import Box

    over = kb.keepout() & Pos((x0 + x1) / 2, (front + back) / 2, -10.0) * Box(x1 - x0, back - front, 30.0)
    return over.bounding_box().min.Z + KEYBOARD.floor - 0.15  # the rooms' floors, without the keyboard's gap


def battery_ahead(kb, home: tuple[float, ...]) -> float:
    """How far the battery's way goes forward: the envelope's rear out from under the rear lip."""
    return math.ceil(home[3] - BAR_GAP - _lip_front(kb))


def battery_bar_front(kb, home: tuple[float, ...]) -> float:
    """y of the battery bar's front: the hole's way's front, BAR_GAP in (user, Dec 18: it covers all of the way in
    front of the envelope; till then 7.2 deep or less, behind the plate's rear edge on the keyboard's way in)."""
    return home[1] - battery_ahead(kb, home) + BAR_GAP


def battery_parts(kb, bay, home: tuple[float, ...]) -> tuple[BarSpec, BarSpec]:
    """The battery's envelope (battery_envelope, for its cell) and its bar (user, Dec 10): a plain flat bar in
    front of the envelope from past the hole's left end to past its right end, over all of the hole's way (user, Dec
    18), a pin at each end, both past the hole: the left one in the middle of the bar's depth, the right one in the
    middle of its right end, which is as deep as the left one but for the +X+Y corner, cut away (CORNER; user, Dec 18:
    the cable comes up out of the store there into the flat bay; the bar's underside lay on the flat bay's floor),
    its socket RIGHT_PIN from the hole's way (the CB bar not cut). It stops the envelope sliding out. Under the
    keyboard's rooms (battery_bar_top). A skirt along its front down to the hole's floor (user, Dec 17): under the
    bar, in front of the envelope, a store for a long cable's slack. Finger cutouts in front of its ends (user, Dec
    18), under the keyboard's plate: a pit UNDER under the bar's front edge, by each pin, clear of its round corners."""
    x0, y0, x1, _, z0, _ = home
    envelope = battery_envelope(kb, bay.part, home)
    env = BarSpec(
        bay.name,
        name="battery: envelope",
        blocks=(envelope,),
        pocket=(envelope,),  # the hole is its room: nothing more
        lifts=False,  # it comes out with the cell: forward, then up
    )
    back = y0  # against the envelope (BAR_GAP)
    front = battery_bar_front(kb, home)
    lx, mid = x0 - CLEAR - HALF, (front + back) / 2
    end = x1 - BAR_GAP  # the hole's right end
    cx, cy = end - CORNER[0], back - CORNER[1]  # the corner cut away
    rx, ry = x1 + RIGHT_PIN + 3.5, (front + cy) / 2  # the right pin: its socket 7.0 x 8.5
    left, right = lx - TAB, rx + TAB
    top = battery_bar_top(kb, left, right, front, back)
    base = top - BAR
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor
    plate = _block(kb, "plate").z0 - KEYBOARD.floor  # the case's top in front of the bar: under the keyboard's plate
    outline = ((left, front), (right, front), (right, cy), (cx, cy), (cx, back), (left, back))
    fy = front + UNDER - FINGER / 2  # the fingers: UNDER under its front edge
    fl, fr = max(lx, left + ROUND + 0.5 + FINGER / 2), min(rx, right - ROUND - 0.5 - FINGER / 2)  # clear of its corners
    bar = BarSpec(
        bay.name,
        name="battery: bar",
        blocks=(
            filleted("plate", outline, base, top, ROUND),
            # in the hole's way only (its pocket is the way): it stands on the hole's floor
            box("rib: the store's front", x0 + BAR_GAP, front, x1 - BAR_GAP, front + SKIRT, z0, base + 0.01),
        ),
        snaps=((lx, mid, base), (rx, ry, base)),
        over=(
            _open_over("over the bar", left, front, end, back, top, strip),
            _open_over("over its right end", cx, front, right, cy, top, strip),
        ),
        pry=(_finger("left finger", fl, fy, base - 1.5, plate), _finger("right finger", fr, fy, base - 1.5, plate)),
        snap=SNAP,
        socket="case",
        print_up=(0.0, 0.0, -1.0),
    )
    return env, bar


def control_board_top_panel(kb, bay, rear: float, x0: float, x1: float) -> BarSpec:
    """A rounded island in the case's top behind the keyboard, over the CB's right end, x0..x1 (user, Dec 10: as
    long as the rear panel). The status LEDs' windows: one block under the panel, a tunnel in it down to each
    LED (walls between them: no light from one to the next), through a big hole in the case; each tunnel's top a
    translucent cap (a second material). The button over the tact switch: a square with round corners (user,
    Dec 11: bigger, fillets) in a slot, hung on 4 bridges at 45° from its corners (user, Dec 10: 90° apart,
    about 1 wide), at the panel's underside in pockets under its top skin: not on the bed (it prints on its top
    face) and they don't show. Its
    plunger goes down through a small hole to the switch; the button and its bridges start STOP over the panel's
    underside (a recess in it), so the case's flat top under the panel stops it before it presses the switch too
    hard (user, Dec 15: the case's lower level moved into the panel). One M snap at its right end, about the middle
    of its depth (user, Dec 10), level with the button; a tongue at its left end goes under the case's top. It goes on after the CB and
    the rear panel: tilted TILT_IN, the tongue first, then the right end pressed down: the holes for the tunnels
    and the plunger take the turn, HOLE round them. The logo (LOGO_PANEL) grooved into its top, left of the windows.
    Its pocket LAND behind the rear strip's room (user, Dec 13: the lip between the keyboard's opening and the
    pocket stood on 0.1 of case)."""
    from build123d import Axis, Kind, RectangleRounded, extrude, offset

    top, part = kb.spec.lip_top, bay.part
    z0 = top - PANEL
    strip = _block(kb, "rear strip")
    # LAND behind the rear strip's room (user, Dec 13: the lip in front of the panel stood on 0.1 of case), its pocket
    y0 = max(y for _, y in strip.points) + KEYBOARD.side + LAND + BAR_GAP  # its pocket BAR_GAP bigger
    y1 = rear - EDGE - INSET - TOP_WALL
    yc = (y0 + y1) / 2
    leds = [(bay.at * part.datums[f"led_{i}"]).position for i in range(1, 5)]
    switch = (bay.at * part.datums["button"]).position  # the tact switch's top
    small = next(e for e in part.extras if e.name == "small parts (top)")
    bottom = _placed(bay, part.board).max.Z + small.height + BOARD.side  # the tunnels end over the small parts
    w, cap, wall = WINDOW
    tunnels = rounded("tunnels", leds[0].X - w / 2 - wall, leds[0].Y - w / 2 - wall, leds[-1].X + w / 2 + wall, leds[-1].Y + w / 2 + wall, bottom, z0 + 0.1, wall)
    zb = z0 + STOP  # the button's underside and the bridges'
    plunger = box("plunger", switch.X - PLUNGER[0] / 2, switch.Y - PLUNGER[0] / 2, switch.X + PLUNGER[0] / 2, switch.Y + PLUNGER[0] / 2, switch.Z + PLUNGER[1], zb + 0.1)
    side, slot, fr = BUTTON
    width, thick, length = BRIDGE
    bx, by = switch.X, switch.Y + 0.8  # the button: the plunger 0.8 in front of its middle (room for the bridges)
    h = side / 2
    button = (Pos(bx, by, 0) * RectangleRounded(side, side, fr)).faces()[0]
    around = offset(button, slot, kind=Kind.ARC).faces()[0]  # the slot's outline: its arcs round the button's
    mid = h - fr + fr / math.sqrt(2)  # the middle of a corner's arc, from the button's middle along X and Y

    def prism(face, za, zb):
        return Pos(0, 0, za) * extrude(face, amount=zb - za)

    ring = prism(around, z0 - 1.0, top + 1.0) - prism(button, z0 - 2.0, top + 2.0)
    pockets, bridges, ends = [], [], []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # from the middle of each corner's arc, out at 45°
        mx, my, d = bx + sx * mid, by + sy * mid, (sx / math.sqrt(2), sy / math.sqrt(2))
        end = (mx + d[0] * (slot + length), my + d[1] * (slot + length))
        ends.append(end)
        pockets.append(_along((mx, my), end, width + 2 * slot, z0 - 1.0, top - SKIN))
        bridges.append(_along((mx - d[0] * 0.5, my - d[1] * 0.5), (end[0] + d[0] * 0.3, end[1] + d[1] * 0.3), width, zb, zb + thick))
    # the button's travel: a recess in the panel's underside under it and its bridges, STOP deep (user, Dec 15: was a
    # lower level in the case; the case's flat top under the panel stops it)
    under = prism(around, z0 - 1.0, zb)
    travel = under + [_along((bx + sx * mid, by + sy * mid), e, width + 2 * slot, z0 - 1.0, zb) for (sx, sy), e in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ends)]
    # the pin: its socket beside the CB's room, in front of the rear panel's, about level with the button (Dec 13:
    # the panel's middle, 0.7 further back, clipped the button's lower level then; Dec 15: 0.5 forward, clear of the
    # rear panel's socket, its face 0.7 nearer now)
    px, py = x1 - TAB - 0.75, by - 0.5
    tl, tt = TOP_TONGUE
    # the holes: HOLE round the tunnels' block and the plunger, turned about the tongue up to TILT_IN, the right end
    # up. The tunnels': a box round every angle (user, Dec 19: 5 turned copies left steps under 0.1 at the pocket's
    # floor, x 122.4..124, y 6.5..12.7; a hull of every angle slivered on the CB room's ceiling); square seen from
    # above, over the pocket's floor in the pocket. The plunger's: the copies at 0, 1.5 .. TILT_IN (a box round it ate
    # the button's stop beside it: its foot swings 0.12 right, under the stop's level)
    pivot = Axis((x0, 0, z0 + tt), (0, 1, 0))  # the tongue's top at the pocket's left end: it turns there
    plunger_hole = _extruded(box("plunger's hole", *_grown(plunger, HOLE)))
    holes = [_extruded(box("tunnels' hole", *_turned_bounds(_grown(tunnels, HOLE), (x0, z0 + tt), TILT_IN))),
             plunger_hole + [plunger_hole.rotate(pivot, -a) for a in (1.5, 3.0, 4.5, TILT_IN)]]
    # the peg (PEG; user, Dec 20): down from the underside near the tongue; its hole round every angle it tilts in
    # by, through the pocket's floor into the CB's room (the floor is 1.05: a blind hole would leave 0.35 of bridge)
    ps, pl, pg, pa = PEG
    peg = box("peg", x0 + pa - ps / 2, yc - ps / 2, x0 + pa + ps / 2, yc + ps / 2, z0 - pl, z0 + 0.1)
    px0, py0, px1, py1, _, _ = _turned_bounds((*_grown(peg, pg)[:4], z0 - pl - pg, z0), (x0, z0 + tt), TILT_IN)
    peg_hole = box("peg's hole", px0, py0, px1, py1, _cb_ceiling(bay) - 0.5, z0 + 0.01)
    free = (x0 + ISLAND, leds[0].X - w / 2 - wall - HOLE - ISLAND)  # the logo: between the panel's rounded left
    tall = logo_faces(1.0).bounding_box().size.Y  # end and the windows' hole in the case; its height per mm of width
    width = min(LOGO_PANEL, free[1] - free[0], (y1 - y0 - 2 * LOGO_EDGE) / tall)
    logo = (Logo(sum(free) / 2, yc, width).cut(top),) if LOGO_PANEL > 0 and width > 5.0 else ()
    return BarSpec(
        bay.name,
        name="control board: top panel",
        blocks=(
            rounded("plate", x0, y0, x1, y1, z0, top, ISLAND),
            box("tongue", x0 - tl, yc - 2.5, x0 + 0.5, yc + 2.5, z0, z0 + tt),  # under the case's top (its pocket SLOT
            # bigger: BAR_GAP)
            tunnels,
            plunger,
            peg,
        ),
        cuts=(
            *(rounded(f"tunnel {i}", p.X - w / 2, p.Y - w / 2, p.X + w / 2, p.Y + w / 2, bottom - 1.0, top + 1.0, 0.8) for i, p in enumerate(leds, 1)),
            (ring + pockets + travel) - bridges - _extruded(plunger),  # the slot round the button, the bridges'
            # pockets, the button's travel under it: the bridges and the plunger left
            *logo,  # grooved into its top (LOGO_PANEL)
        ),
        windows=tuple(rounded(f"cap {i}", p.X - w / 2, p.Y - w / 2, p.X + w / 2, p.Y + w / 2, top - cap, top, 0.8) for i, p in enumerate(leds, 1)),
        room=(
            holes[0] + holes[1],
            peg_hole,
            # SAG more over the tongue (its pocket's ceiling is an overhang: user, Dec 16)
            box("over the tongue", x0 - tl - BAR_GAP, yc - 2.5 - BAR_GAP, x0, yc + 2.5 + BAR_GAP, z0 + tt + BAR_GAP - 0.01, z0 + tt + BAR_GAP + SAG),
        ),
        # it prints on its top face: the tongue, past the plate's end, hangs over the bed (user, Dec 15: enforcers)
        supports=(box("under the tongue", x0 - tl, yc - 2.5, x0, yc + 2.5, z0 + tt - INTO, top),),
        # the notch to lift it by: beside its right end (the snap's), in the middle of its depth (user, Dec 16; was in
        # front of the socket), below its underside
        pry=(box("notch", x1 - 0.05, yc - PRY[0] / 2, x1 + PRY[1], yc + PRY[0] / 2, z0 - PRY[2], top + 0.1),),
        snaps=((px, py, z0),),
        snap=PANEL_SNAP,
        arms=(1.0, 0.0, 0.0),  # the socket's block's short side along X: close to the CB's room
        socket="case",
        print_up=(0.0, 0.0, -1.0),
        lifts=False,  # the tongue: it tilts out
    )


def _swung_bounds(bounds: tuple[float, float, float, float], pivot: tuple[float, float], angle: float) -> tuple[float, ...]:
    """A rectangle (x0, y0, x1, y1) and every copy of it turned about the Z axis through pivot (x, y) from 0 to
    `angle` degrees (the +X end to +Y: the rear panel's right end out): the rectangle round them all (0.5° steps)."""
    x0, y0, x1, y1 = bounds
    px, py = pivot
    steps = max(2, math.ceil(angle / 0.5))
    xs, ys = [], []
    for i in range(steps + 1):
        a = math.radians(angle * i / steps)
        c, s = math.cos(a), math.sin(a)
        for x in (x0, x1):
            for y in (y0, y1):
                xs.append(px + (x - px) * c - (y - py) * s)
                ys.append(py + (x - px) * s + (y - py) * c)
    return (min(xs), min(ys), max(xs), max(ys))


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


def control_board_rear_panel(kb, bay, rear: float, z0: float, z1: float, x0: float, x1: float) -> BarSpec:
    """A rounded island in the case's rear face behind the CB (user, Dec 10: the sketch; as long as the top panel),
    REAR_PANEL thick in a recess; the case's wall in front of it has the openings. The USB-C opening (the
    prototype's: the plug's shell goes in, the overmold stays outside; flared outside, a recess round it for the
    overmold) and the RGB LED's window (a rounded square, its outer CAP a translucent cap: a second material; a
    tunnel as big in the case brings the light from the LED) in a row at the USB-C's mouth; the slot for the
    slider's round handle in the middle of the panel's height (a frame all round it), chamfered outside. Its
    right end: an M snap, the pin on it pointing forward into a socket beside the CB's room. Its left end: a
    tongue on its inner face under the recess's end (over the CB's room there's no room for a socket any more: the
    board higher, the top panel's pocket over it). It goes on after the slider (moved to its USB-C end): turned
    TURN_IN (the right end out), the left end in, slid left (the tongue under the case), the right end pressed
    in. Printed on its rear face (the pin and the tongue stand).

    Dec 15 (user: 2.0 thick, no case wall in front of it): the plate REAR_PANEL thick, its inner face just behind the
    USB-C's room; under the CB's ceiling a filler on it goes on in to the board's room (the wall behind the board,
    BOARD.side from its edge) but where the slider's channel is and under BAR_GAP over the USB-C's room (the recess
    inside). Dec 16 (user): the filler over the USB-C too; the tongue the filler going on left, flat with the CB
    room's rear wall, in the middle of the panel's height, SLOT round it; the notch to lift it by (PRY) at its right
    end."""
    from build123d import Box, Location

    part = bay.part
    b = _placed(bay, part.board)
    room = bay.at * part.keepout(pockets=False)
    wall = b.max.Y + BOARD.side  # the board's room's rear: the filler's face
    face = rear - REAR_PANEL  # the plate's inner face: the recess's floor, where the pin starts
    knob, _ = _switch(bay)
    u, rgb = (bay.at * part.datums["usb_c"]).position, (bay.at * part.datums["rgb_led"]).position
    hz, hs = _rear_row(bay), (z0 + z1) / 2  # the row; the handle's middle
    xr = x1 - 3.5  # the M pin: its socket beside the CB's room
    plate = _xz_plate(x0, x1, z0, z1, face, rear, ISLAND)
    # the filler: from the plate in to the board's room, as high as the plate, over the room's length; not where
    # the room goes on behind the board (the USB-C) nor the slider's channel
    r = room.bounding_box()
    whole = bay.at * part.keepout()  # with the USB-C's pocket under the board; behind the wall: the USB-C's piece only
    pieces = (whole & Box(r.size.X + 2.0, 10.0, 20.0).moved(Location((r.center().X, wall + 5.05, 0.0)))).solids()
    behind = next(p.bounding_box() for p in pieces if p.bounding_box().min.X <= u.X <= p.bounding_box().max.X)
    xa, xb = _slider_x(bay)
    # the gaps: the slider's channel, the USB-C's room; a filler BAR_GAP short of each (its pocket up to the gap: not
    # over the channel's ceiling, no case between it and the room behind the USB-C)
    gaps = sorted([(xa - 0.25, xb + SWITCH_TRAVEL + 0.25), (behind.min.X, behind.max.X)])
    end, spans, at = min(x1, r.max.X - 0.05), [], x0
    for g0, g1 in gaps:
        spans.append((at, g0 - BAR_GAP))
        at = g1 + BAR_GAP
    spans.append((at, end))
    # one piece as high as the plate (user, Dec 20: one ceiling over the recess), its outer corners round as the
    # plate's (it prints on the plate: nothing past the plate's round corner); the slider's gap up to GUIDE over its
    # body (user, Dec 20: its top guide), the USB-C's up to BAR_GAP over its room (user, Dec 16)
    filler = _xz_plate(x0, end, z0, z1, wall, face + 0.05, ISLAND)
    usb = behind.max.Z + BAR_GAP
    reach = _slider_reach()
    guide = (z0 + z1) / 2 + reach + COVER + GUIDE  # the slider's body's top (switch_slider: high) and GUIDE
    sa, sb = xa - 0.25 - BAR_GAP, xb + SWITCH_TRAVEL + 0.25 + BAR_GAP  # the slider's gap
    filler -= _extruded(box("slider's gap", sa, wall - 1.0, sb, face + 1.0, z0 - 1.0, guide))
    filler -= _extruded(box("USB-C's gap", behind.min.X - BAR_GAP, wall - 1.0, behind.max.X + BAR_GAP, face + 1.0, z0 - 1.0, usb if z1 - usb > 0.4 else z1 + 1.0))
    # the peg (PEG; user, Dec 20): forward from the filler near the tongue, in the middle of the panel's height; its
    # hole round every angle the panel turns in by about its left end (TURN_IN)
    ps, pl, pg, pa = PEG
    peg = box("peg", x0 + pa - ps / 2, wall - pl, x0 + pa + ps / 2, wall + 0.1, hs - ps / 2, hs + ps / 2)
    hx0, hy0, hx1, hy1 = _swung_bounds((x0 + pa - ps / 2 - pg, wall - pl - pg, x0 + pa + ps / 2 + pg, wall), (x0, face), TURN_IN)
    peg_hole = box("peg's hole", hx0, hy0, hx1, hy1 + BAR_GAP, hs - ps / 2 - pg, hs + ps / 2 + pg)
    outline = _xz_plate(x0 - BAR_GAP, x1 + BAR_GAP, z0 - BAR_GAP, z1 + BAR_GAP, wall - 1.0, face + 0.1, ISLAND + BAR_GAP)
    w = RGB_WINDOW
    window = (rgb.X, hz, w, w, 0.6)
    tl, tt, th = TONGUE
    zt = hs  # the middle of the panel's height (the snap's at its other end)
    slide = tl + SLOT  # it slides this far left: the tongue under the recess's left end
    # the filler going on left: its inner face the CB room's rear wall (user, Dec 16: flat with it)
    tongue = box("tongue", x0 - tl, wall, x0 + 1.0, wall + tt, zt - th / 2, zt + th / 2)
    slot = box("tongue's slot", x0 - tl - SLOT, wall - SLOT, x0 + 1.0 + slide + SLOT, wall + tt + SLOT, zt - th / 2 - SLOT, zt + th / 2 + SLOT + SAG)  # SAG more
    # over it: its ceiling is an overhang (user, Dec 16)
    cuts = [
        _through_y(u.X, hz, 8.5, 3.0, 1.2, face - 1.0, rear, flare=0.2),  # the prototype's: 8.5 x 3.0, 8.9 x 3.4 outside
        _through_y(*window, wall - 1.0, rear + 1.0),
        _through_y(knob.X + SWITCH_TRAVEL / 2, hs, 2 * reach + SWITCH_TRAVEL, 2 * reach, reach, face - 1.0, rear, flare=HANDLE[2], depth=HANDLE[2]),
    ]
    if OVERMOLD:
        ow, oh, od = OVERMOLD
        cuts.append(_through_y(u.X, hz, ow, oh, 2.0, rear - od, rear + 1.0))
    along, out, _ = PRY
    # at its right end (the snap's), in the middle of its height, through the plate only (user, Dec 16: the X+ side,
    # was under its bottom edge; not behind the plate: the snap's socket block is there, x to 144.2)
    pry = box("notch", x1 - 0.05, face, x1 + out, rear + 0.1, hs - along / 2, hs + along / 2)
    return BarSpec(
        bay.name,
        name="control board: rear panel",
        blocks=(plate, filler, tongue, peg),
        cuts=tuple(cuts),
        windows=(_through_y(*window, rear - CAP, rear),),
        room=(
            box("RGB light", rgb.X - w / 2, rgb.Y, rgb.X + w / 2, face + 0.1, hz - w / 2, hz + w / 2),  # as big as the window
            slot,
            peg_hole,
        ),
        pry=(pry,),
        # it prints on its rear face: the tongue, past the plate's end, hangs over the bed (user, Dec 15: enforcers)
        supports=(box("under the tongue", x0 - tl, wall + tt - INTO, x0, rear, zt - th / 2, zt + th / 2),),
        pocket=(
            _xz_plate(x0 - BAR_GAP, x1 + BAR_GAP, z0 - BAR_GAP, z1 + BAR_GAP, face, rear + 1.0, ISLAND + BAR_GAP),
            # the fillers' pockets inside the plate's outline (its round corners: no sliver where they meet)
            *(_extruded(box(f"filler {k}", a - BAR_GAP, wall - BAR_GAP, c + BAR_GAP, face + 0.1, z0 - BAR_GAP, z1 + BAR_GAP)) & outline for k, (a, c) in enumerate(spans) if c - a > 0.5),
            # behind the USB-C's room up to the plate: no sliver of case between them; up to the plate's pocket's top
            # (one ceiling, user Dec 20): the filler's pocket over it too
            box("behind the USB-C", behind.min.X, wall - BAR_GAP, behind.max.X, face + 0.1, behind.min.Z, z1 + BAR_GAP),
            # over the slider's channel: the filler's guide over it (the channel itself goes up to the CB's ceiling)
            box("over the slider", sa - BAR_GAP, wall - BAR_GAP, sb + BAR_GAP, face + 0.1, guide - BAR_GAP, z1 + BAR_GAP),
        ),
        snaps=((xr, face, hs),),
        snap=PANEL_SNAP,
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


def rear_panel_left(bay) -> float:
    """The rear panel's left end (the top panel's too): left of the slider's channel, room for its tongue."""
    xa, _ = _slider_x(bay)
    return xa - 0.15 - 0.8 - 3.75 - 3.2


def _xz_plate(x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, r: float):
    """A plate in a rear or front face: a rectangle in XZ with its corners rounded by r, from y0 to y1."""
    from build123d import Plane, RectangleRounded, extrude

    plane = Plane(((x0 + x1) / 2, y0, (z0 + z1) / 2), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(plane * RectangleRounded(x1 - x0, z1 - z0, min(r, (x1 - x0) / 2 - 0.01, (z1 - z0) / 2 - 0.01)), amount=y1 - y0)


def _mouth_z(bay, usb) -> float:
    """The middle of the USB-C receptacle's mouth in z (its model's box also has the part over the board)."""
    from build123d import Box, Location

    u = (bay.at * bay.part.datums["usb_c"]).position
    cut = (bay.at * usb.shape) & Box(30, 0.05, 30).moved(Location((u.X, u.Y - 0.2, u.Z)))
    return cut.bounding_box().center().Z


def _board_edge(bay, x0: float, x1: float) -> float:
    """The board's rear edge over x0..x1 in K: its outline's furthest back there (in a notch, the notch's edge)."""
    from build123d import Box, Location

    outline = bay.at * bay.part.outline
    b = outline.bounding_box()
    return (outline & Box(x1 - x0, b.size.Y + 2.0, 2.0).moved(Location(((x0 + x1) / 2, b.center().Y, b.center().Z)))).bounding_box().max.Y


def switch_slider(kb, bay, rear: float, hs: float) -> BarSpec:
    """The slide switch's slider (user, Dec 10: the sketch): in a channel in the case behind the CB's rear edge
    (the case above and below it, the board in front, the rear panel behind keep it there), a fork in the
    board's notch round the switch's knob, a body from SLIDER[0] behind the board's edge (user, Dec 10) to the rear
    panel that covers the panel's slot at both ends of its travel (no look inside), its corners rounded, a round handle
    at `hs` out through the slot, HANDLE[1] proud of the rear face, its end rounded. The fork SLIDER[0] behind the
    notch's edge, as high as the board's top (user, Dec 11: a gap to the board, and taller). CEILING over the
    fork, the body's channel up to the CB's ceiling (user, Dec 16) and into the rear panel's pockets, their corners square (user, Dec 11: the case's ceiling over them bridges; it mustn't lock them). It
    goes in from the rear after the CB (its fork slides onto the knob), before the rear panel. Printed on its left
    side."""
    knob, _ = _switch(bay)
    b = _placed(bay, bay.part.board)
    face = rear - REAR_PANEL
    reach = _slider_reach()
    gap, r = SLIDER
    floor = _placed(bay, bay.part.keepout(pockets=False)).min.Z + BAR_GAP  # on the CB room's floor
    fa, fb = knob.X - 3.4, knob.X + 3.4  # the fork
    notch = _board_edge(bay, fa - 0.15, fb + 0.15 + SWITCH_TRAVEL)  # the board's edge all along the fork's travel
    front, edge = notch + gap, b.max.Y + gap  # the fork behind the notch's edge; the body behind the board's
    low, high = min(floor, hs - reach - COVER), hs + reach + COVER
    xa, xb = _slider_x(bay)
    handle = _knob(knob.X, hs, HANDLE[0], face - BAR_GAP - 0.5, rear + HANDLE[1], HANDLE[3])
    travel = box("its travel", fa - 0.15, front - BAR_GAP, fb + 0.15 + SWITCH_TRAVEL, edge, floor - BAR_GAP, b.max.Z + CEILING)
    # its channel: into the rear panel's filler pockets at its ends, up to the CB's ceiling (user, Dec 16: the 0.1
    # walls between them don't print, the panel and the walls by the fork hold it; one overhang with the CB's ceiling)
    channel = box("its channel", xa - 0.3, edge - BAR_GAP, xb + 0.3 + SWITCH_TRAVEL, face + 0.1, low - BAR_GAP, max(high + CEILING, _cb_ceiling(bay)))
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


def front_profile(kb, palm: float, front: float, steep: float, ease: float, chamfer: float, round: float, edge: float) -> Profile:
    """The palm rest from the keyboard opening's front edge (its room's: KEYBOARD.side out), stretch by stretch
    (the left keys, the TrackPoint buttons, the right keys, the arrows); the sides and their chamfer from the
    stretches to halfway to the rear lip; from there the rim: the opening's outline at the case's top, where the
    keyboard's way out (back 1.5 first) leaves the case: the sides up to the rear lip (where the keys' room ends,
    their rear 1.5 back), the lip, the top bar's notch (its overhang's room, 1.5 back). Its corners round as the
    keyboard's (KB_CORNER), but the notch's rear ones: the top bar's corners aren't known to be round. The notch's
    rear wall is only as tall as from the case's top to its tongue's (under the top bar's overhang): its chamfer
    no deeper."""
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
    bar = _block(kb, "top bar: overhang").points
    nx0, nx1, ny = min(x for x, _ in bar) - s, max(x for x, _ in bar) + s, max(y for _, y in bar) + s + back
    rear = (max(starts[0][2], starts[-1][2]) + lip) / 2.0
    tongue = next(e for e in kb.spec.extras if e.name == "play over the tongue").z0 - KEYBOARD.floor  # its top
    notch = min(chamfer, kb.spec.lip_top - tongue)  # the notch's rear wall stands on the tongue: no deeper
    rim = ((-sides, rear, 0.0), (-sides, lip, KB_CORNER), (nx0, lip, KB_CORNER), (nx0, ny, 0.0, notch), (nx1, ny, 0.0), (nx1, lip, KB_CORNER),
           (sides, lip, KB_CORNER), (sides, rear, 0.0))  # fmt: skip
    plate = _block(kb, "plate")
    return Profile(tuple(starts), sides, rear, rim, palm=palm, front=front, steep=steep, ease=ease, chamfer=chamfer, corner=KB_CORNER,
                   round=round, ledge=plate.z1, edge=edge)


def _lip_front(kb) -> float:
    """The front face of the case's rear lip (over the keyboard's rear strip): the keys' room, pushed back on the
    keyboard's way in."""
    keys = _block(kb, "keys")
    back = sum(m.vector[1] for m in kb.spec.removal if isinstance(m, Slide))
    return max(y for _, y in keys.points) + back + KEYBOARD.side


def drains(kb) -> tuple[tuple[str, Prism], ...]:
    """The drain slots (user, Dec 17): where the plate's rim is cut away at its front edge (DRAINS), the water runs
    forward over the edge, then down: a slot from DRAIN[1] under the plate to DRAIN[2] into the front wall, straight
    down through the case's floor, up to the plate's top. The lip over it stays: not seen from the top."""
    wider, under, into = DRAIN
    top = _block(kb, "plate").z1
    return tuple(
        (f"drain, {side}", rounded(f"drain, {side}", x0 - wider - WIDTH / 2, edge - KEYBOARD.side - into, x1 + wider - WIDTH / 2, edge + under, -30.0, top, 99.0))
        for side, (x0, x1, edge) in zip(("left", "right"), sorted(DRAINS))
    )


def channels(kb, cb, ab, battery, base: float, bottom: float, up, floor: float, way: float, deep: float) -> tuple[tuple[str, Prism], ...]:
    """The FFC cables from the AB's rear edge to the CB's front: under the AB bar's cutout, then a tunnel under
    the plate and the CB bar down to FFC_FLOOR over the underside (user, Dec 10: room for them under the bars;
    Dec 11: under the CB bar too). The flat bay
    between the battery's hole and the CB's room (user, Dec 10): its floor at `base` (the CB bar's underside),
    the CB's room's wall as high as the board (it holds it), open up into the keyboard's room. The battery
    cable's channel from the flat bay (the envelope's notch opens into it) back to the CB's battery connector,
    over the wall beside the board. The AB's ceiling one level (user, Dec 10: no 2 steps to support; Dec 13: over
    its front edge too, AB_LIP): as high as its room goes when it's lifted over post 1's boss, as wide as the room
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
    from build123d import Box, Location, extrude

    (c0, c1), (d0, d1) = _ffc_way(ab, "FH34SRJ"), _ffc_way(cb, "FP243A")
    a, c = _placed(ab, ab.part.board), cb.keepout(up, pockets=False).bounding_box()
    cb_way = c.min.Y + sum(m.vector[1] for m in cb.removal if isinstance(m, Slide))  # its room's front
    # all the way to the CB's room (user, Dec 11: under the CB bar too), just short of the ledge under its front edge
    ffc = box("FFC cables", min(c0, d0), a.max.Y + 1.0, max(c1, d1), c.min.Y - 0.05, bottom + FFC_FLOOR, 0.1)
    hx1 = max(x for x, _ in battery.hole.points)
    strip = _block(kb, "rear strip").z0 - KEYBOARD.floor
    # in front of the board (into the hole: no faces on each other), into the CB's way, to where the floor under the
    # board's bottom box goes deeper, or on to the FFC tunnel if less than MIN_BLOCK of case would stand between them
    # (user, Dec 18: a block 1.6 x 2.0 at x 46.9..48.5, y -30.65..-28.65). Back to the CB bar's pocket's rear
    # (BAR_GAP behind the board's room's front; user, Dec 18: the channel's step 0.1 in front of the pocket's wall)
    t0 = min(c0, d0)
    right = t0 + 0.1 if 0 < t0 - deep < MIN_BLOCK else deep + 0.1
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
        rear = max(rear, cable_exit_y(battery.part) + CABLE_SLOT[0] / 2 + 0.5)
    cable = box("battery cable", hx1 - 0.3, c.min.Y, c.min.X + 1.5, rear, base + 0.2, level)  # beside all of the board
    k = ab.keepout(up).bounding_box()
    lift = next(m.vector[2] for m in ab.removal if isinstance(m, Slide) and m.vector[2] > 0)
    # clear of the AB room's faces (OCCT got faces lying on each other wrong: a self-intersection): 0.5 in from its
    # sides (a ledge over the board's side edges), 1.0 in from its rear, one layer over its top when lifted. Its
    # corners square: a ceiling (user, Dec 11: it bridges better). From the board's top + 0.05 and over its front
    # edge, as the two cuts there (user, Dec 19: it started at the top itself and AB_LIP back: 0.05 steps and slivers
    # at y -141.045, x 2.7..3.15 and 83.55..84)
    x0, x1, ceiling = k.min.X + 0.5, k.max.X - 0.5, k.max.Z + lift + 0.2
    over = box("over the adapter board", x0, k.min.Y - 0.05, x1, k.max.Y - 1.0, a.max.Z + 0.05, ceiling)
    top = next(r for r in ab.part.regions(up=ab.up(up)) if r.side == "top" and r.pocket is None).area.bounding_box()
    t0 = top.min.X + ab.at.position.X - 0.05  # just past its parts' room
    # over its front edge one rectangle as wide as the room over it (user, Dec 11: the slicer's bridge had a jog):
    # where the keyboard's plate is over the edge, open up into the keyboard's room (the case there was a thin flap
    # under the plate, thinned away along the AB parts' slanted outline)
    plate = _block(kb, "plate")
    lip_y = k.min.Y + AB_LIP / 2
    kx = (plate.face() & Box(400.0, 0.2, 2.0).moved(Location((0.0, lip_y, 0.0)))).bounding_box().max.X + KEYBOARD.side
    under = box("under the keyboard over the adapter board's front", t0, k.min.Y - 0.05, kx, k.min.Y + AB_LIP + 0.5, a.max.Z + 0.05, plate.z0 - KEYBOARD.floor + 0.1)
    front = box("over the adapter board's front", kx - 0.1, k.min.Y - 0.05, x1, k.min.Y + AB_LIP + 0.5, a.max.Z + 0.05, ceiling)
    found = [("FFC cables", ffc), ("flat bay", flat), ("battery cable", cable), ("under the lip, level", lip_flat), ("PicoBlade", picoblade), ("over the adapter board", over),
             ("over the adapter board's front", front), ("under the keyboard over the adapter board's front", under)]
    # beside the AB's room (and its way back to the bar's pocket): where one of the keyboard's blocks goes down beside
    # it (under the board's top) with less than MIN_BLOCK of case between their rooms, that case goes, down to the
    # block's room's floor (user, Dec 19: a wall 1.1 thick at x 1.0..2.1, y -109.45..-81.05, between the TrackPoint
    # shield's legs' room and the AB's). Only the nearest block where several are (the TrackPoint inside its shield's
    # legs' room: two cuts on each other made the case take 10 minutes)
    rear = k.max.Y + sum(m.vector[1] for m in ab.removal if isinstance(m, Slide))  # its room's rear: its way's end
    near = {-1: [], 1: []}  # side -> (gap, x from, x to, y0, y1, floor, name)
    for b in (b for b in (*kb.spec.blocks, *kb.spec.extras) if isinstance(b, Prism)):  # posts are round: not beside it
        xs, ys = [x for x, _ in b.points], [y for _, y in b.points]
        bx0, by0, bx1, by1 = min(xs) - KEYBOARD.side, min(ys) - KEYBOARD.side, max(xs) + KEYBOARD.side, max(ys) + KEYBOARD.side
        floor = b.z0 - KEYBOARD.floor
        ya, yb = max(by0, k.min.Y), min(by1, rear)
        if floor >= a.max.Z or yb <= ya:  # not down beside the board, or not beside its room
            continue
        for side, xa, xb in ((-1, bx1, k.min.X), (1, k.max.X, bx0)):  # the block left of the room, right of it
            if 0 < xb - xa < MIN_BLOCK:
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


@lru_cache
def t420_case(kb_angle: float = KB_ANGLE, on: str = PRINTED_ON, walls: Walls = WALLS) -> Case:
    """The case at kb_angle, printed on its `on` (Frames.printed_on: the gaps follow the print)."""
    kb, ab, battery = t420(), adapter_board(), replace(framework_battery(), headroom=HEADROOM)
    ab_at = adapter_board_at(kb, ab)
    cb, lip = control_board(), _lip_front(kb)
    forward = math.ceil((CONTROL_BOARD_AT * cb.keepout()).bounding_box().max.Y - lip)  # its rear out from under the lip
    home = battery_home(kb, battery)
    hx0, hy0, hx1, hy1, hz0, hz1 = home
    ahead = battery_ahead(kb, home)  # the envelope's rear out from under the lip
    up = tuple(Frames.printed_on(kb_angle, on).print_up)
    battery_way = (Slide((0, -ahead, 0)), Slide((0, 0, LIFT)))
    # with the envelope's way forward; up to the ledges over the envelope (HOLD; user, Dec 18: up to under the
    # keyboard's rear strip till then, 1.1 over the envelope): the hole's top under the keyboard opened by envelope_hold
    hole = box("battery hole", hx0, hy0 - ahead, hx1, hy1, hz0, envelope_top(home) + HOLD[1])
    cb_bay = Bay("control board", cb, CONTROL_BOARD_AT, (Slide((0, -forward, 0)), Slide((0, 0, LIFT))))
    battery_bay = Bay("battery", battery, BATTERY_AT, battery_way, hole)
    ab_bay = Bay("adapter board", ab, ab_at, adapter_board_way(kb, ab, ab_at))
    board = _placed(cb_bay, cb.board)
    base = board.max.Z + BAR_GAP  # the CB bar's underside: the flat bay's floor
    room = _placed(cb_bay, cb.keepout(pockets=False))
    pin_x = room.min.X + IN_WAY  # the CB bar's left pin: in the CB's way (user, Dec 17)
    c = cb_bay.keepout(up, pockets=False).bounding_box()
    way = c.min.Y + sum(m.vector[1] for m in cb_bay.removal if isinstance(m, Slide))  # the CB's way's front
    envelope, battery_bar = battery_parts(kb, battery_bay, home)
    flat_bay = battery_bar.snaps[0][2]  # the battery bar's underside: the flat bay's floor
    from build123d import Box, Location

    slab = cb_bay.keepout(up, pockets=False) & Box(400.0, 400.0, 0.1).moved(Location((0.0, 0.0, flat_bay - 0.2)))
    deep = (slab.bounding_box().min.X, slab.bounding_box().max.X)  # the deeper floor under the board's bottom box
    (a0, a1), (f0, f1) = _ffc_way(ab_bay, "FH34SRJ"), _ffc_way(cb_bay, "FP243A")
    tunnel = (min(a0, f0), max(a1, f1))  # the FFC cables' tunnel (channels)
    rear = room.max.Y + walls.rear  # the case's rear face: the CB's room is the rearmost (the battery's hole as far)
    bottom = hz0 - walls.floor  # the case's bottom at kb 0
    right = max(x for b in kb.spec.blocks if isinstance(b, Prism) for x, _ in b.points) + KEYBOARD.side + walls.side
    x0, x1 = rear_panel_left(cb_bay) - LONGER, right - walls.corner - INSET  # both panels (user, Dec 10: as long as
    # each other, clear of the case's round corner)
    z0, z1 = bottom + REAR_LOW, kb.spec.lip_top - EDGE  # the rear panel
    panels = (
        control_board_top_panel(kb, cb_bay, rear, x0, x1),
        control_board_rear_panel(kb, cb_bay, rear, z0, z1, x0, x1),
        switch_slider(kb, cb_bay, rear, (z0 + z1) / 2),
    )
    left_y = board.min.Y - BOARD.side - TAB - 0.1  # the CB bar's left pin: at its rear, behind the battery bar's
    ffc = _ffc_way(ab_bay, "FH34SRJ")
    cb_bar = control_board_bar(kb, cb_bay, (pin_x, left_y), flat_bay, deep, tunnel)
    bars = (cb_bar, envelope, battery_bar, adapter_board_bar(kb, ab_bay, ffc[1], up), *panels)
    cuts = channels(kb, cb_bay, ab_bay, battery_bay, base, bottom, up, flat_bay, way, deep[0]) + envelope_hold(kb, home, up) + drains(kb)
    profile = front_profile(kb, **PROFILE) if PROFILE else None
    flat = tuple(Frames.printed_on(0.0, on).print_up)  # the pins are placed for the flat case: the same at every angle
    return Case(CaseSpec("ThinkPad T420 case", kb, (cb_bay, battery_bay, ab_bay), walls, Frames.printed_on(kb_angle, on), bars, cuts, LEGS, profile, logo=LOGO_BOTTOM, pin_up=flat, sharp=SHARP))


def envelope_for(cell: Battery):
    """The battery's envelope for another cell (cell_at: its place in the hole), in K: to print instead."""
    kb = t420()
    return battery_envelope(kb, cell, battery_home(kb, framework_battery()))


def assembly_movie(case: Case):
    """The T420 put together step by step (user, Dec 11): a Movie (assembly.py) for the viewer. The case stands
    still, see-through. The CB along its way in; the slider from the rear, then to its USB-C end while the rear
    panel goes on (turned, its left end in, slid left, its right end pressed in), then back; the top panel (tilted,
    its tongue first); the CB's bar; the battery in its envelope; its bar; the AB along its way and its bar; the
    keyboard (its way in: keyboards/t420.py); its screws; the strips, the folding legs."""
    from rethink_case.assembly import Movie, Pose, piece, way_in

    bays = {b.name: b for b in case.spec.bays}
    colors = {"control board": "seagreen", "battery": "orange", "adapter board": "royalblue"}
    movie = Movie("T420", still=(piece("case", case.body, "khaki", 0.35),))
    movie.add(*(piece(name, bay.shape(), colors[name]) for name, bay in bays.items()))

    def bar(name, **kw):
        extra = ((case.windows[name], "lightcyan", 0.8),) if name in case.windows else ()
        return piece(name, case.bars[name], "sandybrown", extra=extra, **kw)

    rear_panel, top_panel = (case.bars[f"control board: {n}"].bounding_box() for n in ("rear panel", "top panel"))
    x0 = rear_panel.min.X + TONGUE[0]  # both panels' left end, without the rear panel's tongue
    hs = case.snaps["control board: rear panel"][0][0].position.Z  # the rear panel's middle
    slide = TONGUE[0] + SLOT  # as far as its tongue goes under the case
    movie.add(
        bar("control board: switch slider"),
        bar("control board: rear panel", pivot=(x0, case.extent[3] - REAR_PANEL, hs), axis="z"),
        bar("control board: top panel", pivot=(x0, top_panel.center().Y, case.top - PANEL + TOP_TONGUE[1]), axis="y"),
        *(bar(name) for name in ("control board: bar", "battery: envelope", "battery: bar", "adapter board: bar")),
    )
    kb = case.keyboard
    back, turn = kb.spec.removal  # its way out: back, then the front up about an axis along X
    pivot = turn.axis.position - Vector(*back.vector)  # the axis on the keyboard where it rests
    tilt = turn.angle * turn.axis.direction.X  # about +X
    movie.add(piece("keyboard", kb.body(), "gray", pivot=tuple(pivot), axis="x"))
    screws = [f"screw {k}" for k, s in enumerate(kb.screws(), 1)]
    movie.add(*(piece(name, s, "black") for name, s in zip(screws, kb.screws())))
    strips = case.strips() if case.spec.legs else {}
    legs = case.folding_legs() if case.spec.legs else {}
    movie.add(*(piece(name, s, "dimgray") for name, s in strips.items()))
    movie.add(*(piece(name, body, "sandybrown", extra=((cap, "dimgray", 1.0),)) for name, (body, cap) in legs.items()))

    down, usb_end = [Pose((0, 0, 20)), Pose()], Pose((SWITCH_TRAVEL, 0, 0))
    movie.step("the control board: down into its way, back into its place", {"control board": way_in(bays["control board"].removal)})
    movie.step("the switch slider: in from the rear, its fork onto the switch's knob", {"control board: switch slider": [Pose((0, 25, 0)), Pose()]})
    movie.step("the slider to its USB-C end: out of the rear panel's way", {"control board: switch slider": [Pose(), usb_end]})
    rear_way = [Pose((slide, 25, 0), TURN_IN), Pose((slide, 0, 0), TURN_IN), Pose((0, 0, 0), TURN_IN), Pose()]
    movie.step("the rear panel: turned, its left end in, slid left (its tongue under the case), its right end pressed in", {"control board: rear panel": rear_way})
    movie.step("the slider back", {"control board: switch slider": [usb_end, Pose()]})
    top_way = [Pose((2.5, 0, 25), -TILT_IN), Pose((2.5, 0, 0), -TILT_IN), Pose((0, 0, 0), -TILT_IN), Pose()]
    movie.step("the top panel: tilted, its tongue under the case, its right end pressed down", {"control board: top panel": top_way})
    movie.step("the control board's bar: pressed onto its pins", {"control board: bar": down})
    cell = way_in(bays["battery"].removal)
    movie.step("the battery in its envelope: down, back into its hole (its cable into the CB)", {"battery": cell, "battery: envelope": cell})
    movie.step("the battery's bar", {"battery: bar": down})
    movie.step("the adapter board: along its way, under post 1's boss", {"adapter board": way_in(bays["adapter board"].removal)})
    movie.step("the adapter board's bar", {"adapter board: bar": down})
    a, b = math.radians(abs(tilt)), Vector(*back.vector)
    out = Vector(0, -30 * math.cos(a), 30 * math.sin(a))  # in its own tilted plane: forward and up
    keyboard_way = [Pose(tuple(b + out + Vector(0, 0, 25)), tilt), Pose(tuple(b + out), tilt), Pose(tuple(b), tilt), Pose(tuple(b)), Pose()]
    movie.step("the keyboard: tilted, its rear under the rear lip, dropped flat, slid forward", {"keyboard": keyboard_way})
    movie.step("its screws, from below", {name: [Pose((0, 0, -15)), Pose()] for name in screws})
    if strips:
        movie.step("the strips: bowed, both tabs in, pressed flat", {name: [Pose((0, 0, -10)), Pose()] for name in strips})
    if legs:
        movie.step("the folding legs: in at an angle, one peg first, folded", {name: [Pose((0, 0, -15)), Pose()] for name in legs})
    return movie


# %% Preview
# Preview: the case (see-through), the keyboard and the parts in it, the bars and panels, the feet, the prototype
if __name__ == "__main__":
    import time

    from ocp_vscode import show

    SHOW_BARS = True  # the bars and panels in their places, their windows, the feet (M5)
    LEGS_OPEN = True  # the folding legs open too (see-through)
    SHOW_ROOMS = False  # True: every room too (what the case is cut by)
    SHOW_PROTOTYPE = True  # True: the Fusion prototype's case, to compare (reference/, if you have it)
    SHOW_PRINTING = True  # True: the slicer's helpers too (printing.py): the fuzzy skin's band, the supports

    start = time.time()
    case = t420_case()  # built on the first call, then the same case (lru_cache): every cell calls it
    body = case.body
    print(f"built in {time.time() - start:.0f} s: {len(body.faces())} faces, {body.volume / 1000:.0f} cm3")
    colors = {"keyboard": "gray", "control board": "seagreen", "battery": "orange", "adapter board": "royalblue"}
    rows = [(body, "case", "khaki", 1)]
    rows += [(shape, name, colors.get(name, "black"), 1) for name, shape in case.parts().items()]
    if SHOW_BARS:
        rows += [(bar, name, "sandybrown", 1) for name, bar in case.bars.items()]  # "control board: bar", ...
        rows += [(w, f"{name}: windows", "lightcyan", 0.8) for name, w in case.windows.items()]
        rows += [(s, name, "dimgray", 1) for name, s in case.strips().items()]
        for name, (leg, cap) in case.folding_legs().items():
            rows += [(leg, name, "sandybrown", 1), (cap, f"{name}: cap", "dimgray", 1)]
        if LEGS_OPEN:
            for name, (leg, cap) in case.folding_legs(open=True).items():
                rows += [(leg, f"{name}, open", "sandybrown", 0.4), (cap, f"{name}, open: cap", "dimgray", 0.4)]
    if SHOW_ROOMS:
        rows += [(room, f"{name}: room", colors[name], 0.2) for name, room in case.rooms.items()]
        rows += [(layer.solid, f"layer: {layer.under} / {layer.over}", "red", 0.6) for layer in case.layers]
    if SHOW_PRINTING:
        from rethink_case.printing import fuzzy_skin, supports

        rows += [(fuzzy_skin(case), "printing: fuzzy skin", "violet", 0.3)]
        if (enforcers := supports(case)) is not None:
            rows += [(enforcers, "printing: supports", "green", 0.8)]
    if SHOW_PROTOTYPE:
        from rethink_case.keyboards.t420 import prototype

        if "case" in (proto := prototype()):
            rows += [(proto["case"], "prototype: case", "lightgray", 0.15)]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Battery
# Battery: both cells (Framework's, the 503450) in their envelopes, and the keyboard's room over them (the keyboard's
# negative volume: what it cuts into the case; red) with where they meet it (user, Dec 18: is the collision fatal?)
if __name__ == "__main__":
    from build123d import Box

    from ocp_vscode import show
    from rethink_case.parts.battery import POUCH_503450

    kb, fw = t420(), framework_battery()
    home = battery_home(kb, fw)
    hx0, hy0, hx1, hy1, hz0, _ = home
    up = tuple(Frames.printed_on(KB_ANGLE, PRINTED_ON).print_up)
    region = Pos((hx0 + hx1) / 2, (hy0 + hy1) / 2 - 5.0, 0.0) * Box(hx1 - hx0 + 20.0, hy1 - hy0 + 20.0, 20.0)
    keyboard = kb.keepout(up=up) & region  # the keyboard's room round the hole
    rows = [(keyboard, "keyboard: room", "red", 0.25)]
    for cell, color in ((fw, "orange"), (POUCH_503450, "gold")):
        cell = replace(cell, headroom=HEADROOM)  # its room 7.0 high (user, Dec 18)
        at, envelope = cell_at(cell), envelope_for(cell)
        room = at * cell.keepout(up=up)  # with its swell (HEADROOM)
        rows += [(at * cell.shape(), f"{cell.name[:20]}: cell", color, 1), (room, f"{cell.name[:20]}: cell's room (swell)", color, 0.2)]
        rows += [(envelope, f"{cell.name[:20]}: envelope", "sandybrown", 0.6)]
        for name, shape in (("envelope", envelope), ("cell", at * cell.shape()), ("cell's room with swell", room)):
            meet = shape & keyboard
            v = meet.volume if meet is not None else 0.0
            if v > 1e-3:
                rows += [(meet, f"{cell.name[:20]}: {name} meets the keyboard", "red", 1)]
                b = meet.bounding_box()
                print(f"{cell.name[:24]:24} {name:24} into the keyboard {v:7.1f} mm3: x {b.min.X:.2f}..{b.max.X:.2f}, y {b.min.Y:.2f}..{b.max.Y:.2f}, z {b.min.Z:.2f}..{b.max.Z:.2f}")
            else:
                print(f"{cell.name[:24]:24} {name:24} clear of the keyboard")
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Assembly
# Assembly: every part goes in, step by step, as a movie in the viewer (its controls replay it; the steps print here)
if __name__ == "__main__":
    case = t420_case()  # every cell on its own: built on the first call, then the same case (lru_cache)
    SPEED = 1.0  # 2.0: twice as fast
    assembly_movie(case).show(speed=SPEED)

# %% Stack-up
# Stack-up: what's where in z, the bottom and what sets it
if __name__ == "__main__":
    case = t420_case()  # every cell on its own: built on the first call, then the same case (lru_cache)
    x0, x1, y0, y1 = case.extent
    print(f"outline {x1 - x0:.2f} x {y1 - y0:.2f} (x {x0:.2f}..{x1:.2f}, y {y0:.2f}..{y1:.2f})")
    print(f"{'':52} {'lowest':>8} {'highest':>8}")
    for what, z0, z1 in case.stackup():
        print(f"{what:52} {z0:8.2f} {z1:8.2f}")
    print("height on the desk:", ", ".join(f"{k} {v:.2f}" for k, v in case.heights().items()))
    print("the underside needs (along the desk's up, the lowest sets it):")
    for what, z in sorted(case.lowest.items(), key=lambda kv: kv[1]):
        print(f"  {what:28} {z:8.2f}")

# %% Check
# Check: valid, the parts at rest, the ways out, thin places, standoffs, the bars, overhangs, the printer
if __name__ == "__main__":
    case = t420_case()  # every cell on its own: built on the first call, then the same case (lru_cache)
    body = case.body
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
        snaps = ", ".join(f"{s} beta {beta:g}" for (_, beta), s in zip(case.snaps[name], case.snap_sizes[name]))
        print(f"{name}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.2f}, {bar.volume / 1000:.2f} cm3, snaps {snaps or 'none'}, problems: {problems(bar) or 'none'}")
    print("bars touching the case or a part at rest, or each other (without the snaps' pins):", case.bars_touching() or "none")
    print("bars that can't be lifted out (the ones that should):", case.bars_stuck() or "none")
    print(f"legs open: the case leans back {case.leg_tilt():.2f}° (LEG_TILT {LEG_TILT:g}°)")
    print("notes:", case.notes or "none")
    ok, size = fits(body, case.frames.kb_to_print, H2D)
    print(f"fits the {H2D.name}: {ok} ({size.X:.1f} x {size.Y:.1f} x {size.Z:.1f})")
    print(f"overhangs steeper than 45° (print_angle {case.frames.print_angle:g}), the biggest:")
    for o in overhangs(body, case.up)[:8]:
        c = o.center
        print(f"  {o.area:8.0f} mm2, worst {o.worst:4.0f}°, around ({c.X:7.1f}, {c.Y:7.1f}, {c.Z:5.1f})")
    from rethink_case.printing import ceilings

    found = ceilings(case)
    print("ceilings (faces that look down while printing):", ", ".join(f"{sum(c.kind == k for c in found)} {k}" for k in ("bridge", "ledge", "support")))
    for c in (c for c in found if c.kind == "support"):  # the supports file holds their loose parts
        m = c.face.center()
        print(f"  needs support: {sum(p.area for p in c.loose):6.0f} of {c.face.area:6.0f} mm2, {c.size[0]:5.1f} x {c.size[1]:5.1f}, around ({m.X:7.1f}, {m.Y:7.1f}, {m.Z:5.1f})")

# %% Small features
# Small features (user, Dec 18: the slivers, jogs and blocks where two features nearly meet; found here on every
# keyboard, each then fixed by a rule in the feature that makes it): every face of the case smaller than 1 mm² or
# narrower than 0.3 that isn't a cutter's own (a socket's chamfer, a hook's end: Case.small_features), with the cutters
# it lies on or touches ("the block": the outside); in red over the case (see-through). The bars' small faces listed too
if __name__ == "__main__":
    from build123d import Compound
    from ocp_vscode import show

    from rethink_case.checks import small_faces

    case = t420_case()
    found = case.small_features()
    print(f"{len(found)} small faces in the case (not a cutter's own; KNOWN_SMALL {KNOWN_SMALL}):")
    for f in sorted(found, key=lambda f: (f["at"][0], f["at"][1])):
        x, y, z = f["at"]
        print(f"  ({x:7.2f}, {y:7.2f}, {z:6.2f}) {f['area']:6.3f} mm2, {f['width']:.3f} wide: {', '.join(f['by']) or 'the block'}")
    for key, part in case.bars.items():
        print(f"{key}: {len(small_faces(part))} small faces (its rounds, its pins' details)")
    show(case.body, Compound([f["face"] for f in found]), names=["case", "small faces"], colors=["khaki", "red"], alphas=[0.3, 1.0])

# %% Angles
# Angles: every kb_angle x print direction of STUDY in a table, and the cases side by side on the desk. The first
# run builds the new sweeps (minutes per new print_angle - kb_angle), then they come from the cache
if __name__ == "__main__":
    from ocp_vscode import show

    print(f"{'kb':>4} {'on':7} {'valid':5} {'front':>6} {'rear':>6} {'set by':14} {'cm3':>5} {'g PETG':>6} {'print size':>21} {'ceilings':>9} {'slopes':>7}  (mm2 steeper than 45°)")
    rows = []
    for angle in STUDY[0]:
        for on in STUDY[1]:
            c = t420_case(angle, on)
            s = c.summary()
            size = " x ".join(f"{v:.0f}" for v in s["size"])
            print(f"{angle:4g} {on:7} {str(s['valid']):5} {s['front']:6.1f} {s['rear']:6.1f} {s['set_by']:14} {s['volume']:5.0f} {s['filament']:6.0f} "
                  f"{size:>21} {s['ceilings']:9.0f} {s['slopes']:7.0f}" + ("" if s["fits"] else "  doesn't fit"))  # fmt: skip
            for note in c.notes:
                print(f"{'':13}note: {note}")
        c = t420_case(angle)  # on the desk: as printed on PRINTED_ON
        at = Pos(0, len(rows) * 100, 0) * c.frames.kb_to_desk
        rows += [(at * c.body, f"case at {angle:g}°", "khaki", 1), (at * c.keyboard.body(), f"keyboard at {angle:g}°", "gray", 1)]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Crops
# Crops: the CROPS of the case at KB_ANGLE, turned for printing (PRINTED_ON) and on the bed, side by side, each with
# the slicer's helpers in its place (user, Dec 13: printing.py, crop=): the fuzzy skin's band, the supports
if __name__ == "__main__":
    from ocp_vscode import show

    case = t420_case()  # every cell on its own: built on the first call, then the same case (lru_cache)
    from rethink_case.checks import problems
    from rethink_case.printing import printed

    LOOKS = {"case": ("khaki", 1), "fuzzy skin": ("violet", 0.3), "supports": ("green", 0.8)}
    crops, rows, x = {}, [], 0.0  # crops: name -> the crop and its helpers as they print (printed())
    for name, extent in CROPS.items():  # not `box`: the cells share one namespace (box() makes the rooms)
        crops[name] = printed(case, f"T420 crop: {name}", crop=extent)
        piece, *helpers = crops[name].children
        bb = piece.bounding_box()
        print(f"{name:18} {bb.size.X:5.1f} x {bb.size.Y:5.1f} x {bb.size.Z:5.1f}, {piece.volume / 1000:5.1f} cm3, problems: {problems(piece) or 'none'}, "
              f"helpers: {', '.join(h.label for h in helpers) or 'none'}")
        at = Pos(x - bb.min.X, 0, 0)  # side by side, 10 apart
        x += bb.size.X + 10.0
        rows += [(at * piece, name, *LOOKS["case"])] + [(at * h, f"{name}: {h.label}", *LOOKS[h.label]) for h in helpers]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Legs coupon
# Legs coupon (plan H, user Dec 17: a coupon first; second coupon Dec 17): a block of case with one folding leg's
# pocket and one strip's slot (legs.coupon: the strip's block 3.3 thick as under the USB-C, the leg's 6.5 as beside the
# CB), printed on its underside; a leg for each of LEG_SPRINGS (PETG; and with a TPU cap, 2 filaments); the molds (PETG, open up): the strips' (5, the
# keyboard's) and the caps' (2 legs). Shown in the coupon's frame: the strip in its slot, the leg folded and open
# (see-through), its cap; beside it the cap's mold with a leg in it. Exported (EXPORT_LEGS) into 3D-models/tests/T420
if __name__ == "__main__":
    from dataclasses import replace

    from build123d import Compound
    from cad_tools import export
    from ocp_vscode import show

    from rethink_case import TESTS
    from rethink_case.legs import coupon, coupon_strip_at
    from rethink_case.printing import SLICER_PARTS

    block = coupon(STRIP, FOLDING_LEG, hole_walls=LEG_HOLE_WALLS)
    strip_at = coupon_strip_at(STRIP, FOLDING_LEG)
    body, cap = FOLDING_LEG.body(), FOLDING_LEG.cap_part()
    cap_mold, strip_mold = FOLDING_LEG.mold(), STRIP.mold()
    bb = block.bounding_box()
    print(f"coupon {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, {block.volume / 1000:.1f} cm3, valid {block.is_valid}; "
          f"leg {FOLDING_LEG.length:.2f} from its axis, {FOLDING_LEG.reach} under the underside open ({LEG_TILT:g}°), "
          f"its cap {cap.volume:.0f} mm3; strip needs {STRIP.needs:.1f} of case, {STRIP.part().volume:.0f} mm3")
    pitch = 2 * (FOLDING_LEG.width / 2 - FOLDING_LEG.cap_inset + 3.0)  # mold()'s cavities (side 3.0)
    in_mold = Pos(80 - pitch / 2, 0, 1.2) * FOLDING_LEG.in_mold()  # the first cavity, the floor 1.2
    show(
        block, strip_at * STRIP.part(), *(FOLDING_LEG.pose(a) * p for a in (0, FOLDING_LEG.open_angle) for p in (body, cap)),
        Pos(80, 0, 0) * cap_mold, in_mold * body, in_mold * cap,
        names=["coupon", "strip", "leg folded", "cap folded", "leg open", "cap open", "cap mold", "leg in the mold", "cap in the mold"],
        colors=["khaki", "dimgray", "steelblue", "dimgray", "steelblue", "dimgray", "khaki", "steelblue", "dimgray"],
        alphas=[1, 1, 1, 1, 0.35, 0.35, 0.5, 1, 1],
    )

    EXPORT_LEGS = True  # a file changes only when the geometry did
    if EXPORT_LEGS:
        TRY = TESTS / "T420"
        block.label = "T420 legs coupon"
        export(Compound(label=block.label, children=[block]), TRY / "T420_legs_coupon", formats=("step", "3mf"))
        strip = STRIP.printed()
        strip.label = f"T420 strip {STRIP.length:g}"
        export(Compound(label=strip.label, children=[strip]), TRY / f"T420_strip_{STRIP.length:g}", formats=("step", "3mf"))
        stale = [f"T420_folding_leg_spring_{s:.1f}" for s in (0.6, 0.8, 1.0)] + ["T420_folding_leg_cap_spring_0.8"]
        for stem in stale:  # our own earlier exports: the first coupon's legs (TPU pad), the second's first 0.8
            for suffix in (".step", ".3mf"):
                old = TRY / f"{stem}{suffix}"
                if old.exists():
                    old.unlink()
                    print(f"  {old.name}: removed")
        for spring in LEG_SPRINGS:
            leg = replace(FOLDING_LEG, spring=spring).printed()
            leg.label = f"T420 folding leg cap spring {spring:.1f}"
            export(Compound(label=leg.label, children=[leg]), TRY / f"T420_folding_leg_cap_spring_{spring:.1f}", formats=("step", "3mf"))
            bodies = []  # the same with its cap printed in TPU (user, Dec 17: until the silicone comes): one object, 2 filaments
            for name, shape in replace(FOLDING_LEG, spring=spring).printed(cap=True).items():
                shape.label = name
                bodies.append(shape)
            label = f"T420 folding leg tpu cap spring {spring:.1f}"
            export(Compound(label=label, children=bodies), TRY / label.replace(" ", "_"), formats=("step", "3mf"), parts=SLICER_PARTS)
        for name, mold in ((f"T420_strip_mold_{STRIP.length:g}", strip_mold), ("T420_leg_cap_mold", cap_mold)):
            mold.label = name.replace("_", " ")
            export(Compound(label=mold.label, children=[mold]), TRY / name, formats=("step", "3mf"))

# %% Export
# Export (STEP and 3MF), turned for printing and on the bed. Into 3D-models/release/T420: the case at each of ANGLES
# (printed on PRINTED_ON) with the slicer's helpers, one file (user, Dec 14): one object with the parts "case", "fuzzy
# skin" (a modifier) and "supports" (support enforcers), see printing.py; each bar and panel (one file when it's the
# same at every angle, user Dec 11; a panel one object with the parts "part", "windows" on the second filament and
# "supports" under its tongue, user Dec 15: printing.printed_bar), the envelope for the README's known good cell
# too, the legs. Into 3D-models/tests/T420: the crops, each with its helpers as the case (the Crops cell's)
if __name__ == "__main__":
    case = t420_case()  # every cell on its own: built on the first call, then the same case (lru_cache)
    import re

    from build123d import Compound
    from cad_tools import export

    from rethink_case import RELEASE, TESTS
    from rethink_case.checks import same
    from rethink_case.frames import on_bed
    from rethink_case.parts.battery import POUCH_503450
    from rethink_case.printing import SLICER_PARTS, printed, printed_bar

    OUT, TRY = RELEASE / "T420", TESTS / "T420"
    FORMATS = ("step", "3mf")

    def remove(*patterns: str, keep: tuple[float, ...] = ()) -> None:
        """Delete the files an earlier export wrote under these names (globs without the extension: now they're written
        under others), but those for an angle in `keep` (the "...deg" in the name)."""
        for pattern in patterns:
            for old in sorted(p for fmt in FORMATS for p in OUT.glob(f"{pattern}.{fmt}")):
                angle = re.search(r"_(-?\d+(?:\.\d+)?)deg", old.stem)
                if not (angle and float(angle.group(1)) in keep):
                    old.unlink()
                    print(f"  {old.name}: removed")

    EXPORT = True  # True: export on every run (a file changes only when the geometry did)
    if EXPORT:
        pieces, kinds = {}, {}  # file name -> {angle: the piece as it prints}; -> its parts' types (or None)
        remove("T420_case_*deg*", keep=ANGLES)  # angles parked (user, Dec 13)
        for angle in ANGLES:
            c = t420_case(angle)
            for note in c.notes:  # e.g. a snap fit left out: its bar exports without the pin
                print(f"  T420 at {angle:g}°: {note}")
            stem = f"T420_case_{angle:g}deg"
            export(printed(c, f"T420 case {angle:g}deg"), OUT / stem, formats=FORMATS, parts=SLICER_PARTS)
            remove(f"{stem}_fuzzy_skin", f"{stem}_supports")  # files of their own before Dec 14
            for spec in c.spec.bars:  # with windows or supports: one object, its parts typed (user, Dec 15)
                stem = f"T420_{spec.key.replace(': ', '_').replace(' ', '_')}"
                typed = bool(spec.windows or spec.supports)
                shape = printed_bar(c, spec.key, f"T420 {spec.key}") if typed else c.bars_printed()[spec.key][0]
                pieces.setdefault(stem, {})[angle] = shape
                kinds[stem] = SLICER_PARTS if typed else None
        for stem, shapes in pieces.items():  # the same at every angle: one file without the angle
            first = next(iter(shapes.values()))
            if all(same(first, shape) for shape in shapes.values()):
                export(first, OUT / stem, formats=FORMATS, parts=kinds[stem])
                remove(f"{stem}_*deg")
            else:
                for angle, shape in shapes.items():
                    export(shape, OUT / f"{stem}_{angle:g}deg", formats=FORMATS, parts=kinds[stem])
                remove(stem, f"{stem}_*deg", keep=ANGLES)
        export(on_bed(envelope_for(POUCH_503450), Pos()), OUT / "T420_battery_envelope_for_503450", formats=FORMATS)
        made = set()
        for name, extent in CROPS.items():  # as the Crops cell makes them
            crop = printed(case, f"T420 crop: {name}", crop=extent)
            stem = f"T420_crop_{name.replace(' ', '_')}_{KB_ANGLE:g}deg_on_{PRINTED_ON}"
            export(crop, TRY / stem, formats=FORMATS, parts=SLICER_PARTS)
            made.add(stem)
        for old in sorted(TRY.glob("T420_crop_*")):  # crops that aren't in CROPS any more, helpers' own files (Dec 13)
            if old.stem not in made:
                old.unlink()
                print(f"  {old.name}: removed")
