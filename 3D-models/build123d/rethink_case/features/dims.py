"""The features' dimensions (split out of cases/t420_case.py, Dec 21, 2026): one object, Dims, that every builder in
features/ gets. The defaults are what the T420's test prints settled on, each with its reason; a variant (cases/t420_case.py)
gives its layout (`battery_place`) and overrides only what differs: Dims(battery_place=..., keel=0.9)."""

from dataclasses import dataclass
from functools import cached_property

from build123d import Pos

from rethink_case.parts.battery import Battery


@dataclass(frozen=True)
class Dims:
    """Millimetres and degrees, in K."""

    battery_place: tuple[float, float, float]  # the battery frame's origin in K: the middle of its bottom face (the variant's)

    # --- Ways out
    lift: float = 12.0  # the last move of every way out: up past the case's top

    # --- The battery: its hole, envelope and bar
    cell_forward: float = 9.0  # Framework's cell this far in front of the hole's rear (user, Dec 18: its cable leaves its rear side
    # near the end towards the CB and turns towards the CB behind it; the slot in the envelope's end then in line with the
    # PicoBlade's plug, y 1.75..12.05: the cable out at y 11.05). Cells whose cable doesn't leave the rear (the 503450's)
    # stay against the hole's rear. The hole is where it was (`battery_at` 9.0 further forward)
    cable_bend: float = 4.0  # the room behind Framework's cell for its cable's turn (user, Dec 18), from the side it leaves to the
    # side it turns to (x: from the cable's exit to the cell's end); the slot through the envelope's end in its middle
    cable_edge: float = 2.0  # the edge the battery's cable goes over, from its hole up into its channel, rounded (user, Dec 21:
    # it pinched the cable)
    headroom: float = 0.35  # all the room over a cell (Battery.headroom; user, Dec 18: 0.5 of swell is enough, the cell's room
    # 6.5 + 0.5 = 7.0 high, was 7.8: 0.15 under the cell (PARTS' floor gap), so 0.35 over it). The envelope as high
    envelope_wall: float = 1.0  # the envelope round the biggest cell (user, Dec 10): the hole that much bigger all round
    envelope_end_wall: float = 1.0  # a cell whose cable doesn't leave its rear (the 503450's) this much further left than Framework's:
    # the envelope's right wall 2.0 beside it (user, Dec 20: thicker); across it in the middle (the front and rear walls
    # alike, user Dec 20; till then against the rear)
    envelope_rounds: tuple[float, float] = (2.0, 0.5)  # the envelope's corners seen from above, its outer top and bottom edges rounded
    envelope_rest: tuple[tuple[float, float, float, float], ...] = ()  # the envelope up to the case's level under the keyboard over these
    # boxes (x0, y0, x1, y1 in K), where it has a wall there: the keyboard rests on it (the T420's; user, Dec 23, 2026)
    cable_slot: tuple[float, float] = (3.0, 1.5)  # the envelope's slot for the cell's cable (user, Dec 17, sketch "Battery": a U from the top
    # that stops short of the bottom, the envelope's wall joined under it; till Dec 17 a notch through all of it): its
    # width, its round bottom this far under the cable's exit. Where the cable leaves (Battery.cable_out): through the right
    # end for Framework's (straight to the PicoBlade), through the front for the 503450's (into the store under the bar)
    skirt: float = 1.2  # the battery bar's wall along its front, down to the hole's floor (user, Dec 17: a long cable's slack goes
    # under the bar, in the hole's way in front of the envelope): the store's front. The bar covers all of the hole's way
    # (user, Dec 18: it was 5.75 deep, the store under it as narrow): the skirt at the way's front
    back_wall: tuple[float, float] | None = None  # the battery bar's wall along the envelope, down to the hole's floor (user, Dec 23, 2026, as the
    # E480's): thick, how much of the hole's length from its left end (the rest open for a cable that leaves the front)
    hold: tuple[float, float, float] = (1.5, 0.2, 0.5)  # what holds the envelope down (user, Dec 18: from the walls, as the adapter board): ledges
    # this wide along the hole's left and rear walls where the case is over it (behind the keyboard's room), this far over
    # the envelope's top (its edges rounded 0.5: 1.0 over its flat top); the ceiling between them this far over it (room
    # for the overhang's sag: supports or waves). Till Dec 18 the hole went up to under the rear strip, 1.1 over it
    battery_bar_corner: tuple[float, float] = (6.0, 5.0)  # the battery bar's +X+Y corner cut away, x from its right end, y from its back (user, Dec 18: the
    # 503450's cable, out of the envelope's front at x 31.45, comes up out of the store there into the flat bay: the bar's
    # underside lay on the flat bay's floor)
    cb_pin_in_way: float = 3.2  # the CB bar's left pin this far into the CB's way (user, Dec 17: the gap between the battery's hole and
    # the CB, where it was, is the hole's now): its socket 7.0 wide, x 39.5..46.5, in the way's floor (z -1.05), 0.3 from
    # the deeper floor under the board's bottom box (x 46.8); the CB bar's left end at 39.9. On a post down to the flat
    # bay's floor (user, Dec 18: it stood on the way's floor, 1.35 over the flat bay's). The battery bar's right pin was
    # there too till Dec 18 (user: the CB bar was cut round it): now `battery_right_pin`
    battery_right_pin: float = 0.7  # the battery bar's right socket this far from the hole's way (x 35.0: the socket from 35.7; user,
    # Dec 18: forward of the bar, the CB bar not cut, its old place the cable's): the pin at (39.2, -31.9), in the middle of
    # the bar's right end (user, Dec 18: as deep as its left end, y -39.85..-23.95; it was a tab 6.2 deep)
    ab_out_back: float = 20.0  # the adapter board's way back in all: its front out from under the palm rest
    ab_tilt: float = 5.0  # degrees: out, its rear lifted this much at the first stop, then on back in its own plane (user, Dec
    # 21: 5 to 10; till then lifted level over post 1's boss, 1.7: the ceiling had to be that much higher)
    ab_hold: float = 1.15  # its front edge held by two lips 1.0 deep (under_plate.lips(), the E480's), free from this far behind it on
    # (user, Dec 23, 2026: only the very end of the slide; till then ledges over its side edges, 8 long)
    ab_headroom: float = 0.9  # over the room of its parts under the palm rest (user, Dec 21: the ceiling 1.0 lower, it was the
    # 1.7 and 0.2): tilted 5° its parts' room comes to 0.1 under it

    # --- The bars
    bar_snap: str = "M"  # the bars' snap fits (SnapShroom's table): the pins on the bars, the sockets in the case (user, Dec 10)
    bar: float = 1.8  # the bars' thickness (user, Dec 10: flat, printed on the top face, the pins up; 0.2 more: a stiffer
    # bridge over the FFC cables. It fits: the AB bar's top 0.1 under the keyboard's cables, the CB bar's 0.2 under the
    # rear strip)
    cb_bar: float | None = None  # the CB's bar's own thickness (the E480's: thinner, the CB higher; user, Dec 22). None: `bar`
    stop_rib: float = 3.0  # the CB and AB bars' rib: wider, and down to the board's room's floor (user, Dec 15: the CB's 1.2 rib,
    # as deep as the board, was too small a stop; Dec 16: the AB's too. Its room's floor is the board's underside's level
    # all along: the rib there already went down to it)
    keel: float = 0.7  # the CB and AB bars thicker under their plates, in the board's way (user, Dec 15: 1.8 too soft, 2.5; over
    # them the keyboard's rear strip and plate, so down; Dec 16: the AB's too, from its rib back to the shelf), not over
    # the FFC cables
    cb_bar_depth: float = 13.45  # the CB bar's depth (user, Dec 10: all of it as deep as its wide part was; it covers the FFC cables)
    hook_lip: float = 1.4  # how far a bar's hooks reach over the part's edge (trapezoids, user Dec 10)
    ab_hook: float = 0.8  # the AB bar's long hook on the left (user, Dec 10: one, less deep)
    pin_tab: float = 3.1  # round a pin: the bar's half width (M: Ø4.2, 1 all round)
    bar_round: float = 1.5  # the bars' corners, seen from above (user, Dec 10: rounded, nothing to catch on)
    hook_round: float = 0.5  # the hooks' corners
    socket_clear: float = 0.5  # a socket's block this far from a room
    socket_half: float = 4.25  # an M socket's block (8.5 x 7.0 at beta 90): its half, either way
    bar_skin: float = 0.8  # a bar's top over the cutout for the FFC cables (bridged)
    finger: float = 10.0  # the cutouts to lift a bar by (user, Dec 10: a finger, open up to the keyboard)
    finger_round: float = 0.5  # their corners, seen from above (user, Dec 11: smaller: a big one left slivers where it met the bar)
    finger_under: float = 1.0  # how far they go under the bar (user, Dec 11: more than `finger_round`, the walls cross the bar's edge straight)
    big_pit: tuple[float, float, float] = (2.0, 3.0, 9.0)  # the E480's pits beside its bars' pins (user, Dec 28, 2026: better holes to take the bars out by): how
    # far under the bar, how deep under its underside, how much free in front of it
    min_block: float = 3.0  # case left standing between two cuts narrower than this goes (user, Dec 18: small blocks in the CB's way)

    # --- Channels, drains
    ffc_floor: float = 2.0  # the FFC cables' tunnel goes down to this over the underside (user, Dec 10: 1 to 2; Dec 11: 2)
    drain: tuple[float, float, float] = (1.0, 0.75, 1.6)  # the drain slots (user, Dec 17: margins fine): this much wider than the plate's cutout each
    # side, under the plate behind its front edge, forward into the case's front wall past the gap (2.5 in all, user Dec
    # 18: 3.65 too much); pills seen from above (user, Dec 18: round ends); up to the plate's top
    # (an opening about 2 high into the pocket, under the lip: not seen from the top; the palm rest gets thinner later)
    ab_lip: float = 2.0  # the strip over the AB's front edge: open up to the keyboard's plate where the plate is over it, else
    # as high as the rest (user, Dec 13: one ceiling over all of the AB)

    # --- The control board's panels and slider
    top_panel: float = 2.0  # the CB's top panel: its thickness, in a pocket in the case's top (user, Dec 15: 1.6 bent and bulged out
    # on the printed crop when its tongue wasn't fully in)
    panel_snap: str = "M"  # the panels' snap fits
    panel_edge: float = 2.0  # the panels (islands, user Dec 10): at least this far from the case's edges
    panel_inset: float = 0.5  # and their right and rear ends this much more in (user, Dec 10: the rear panel clear of the case's
    # round corner)
    panel_longer: float = 6.0  # both panels this much longer to the left than the slider and the rear panel's tongue need (user, Dec
    # 13: room for a bigger logo on the top panel)
    panel_round: float = 2.0  # their corners, rounded
    led_window: tuple[float, float, float] = (3.0, 0.8, 1.2)  # the status LEDs' windows: rounded square's side, the translucent cap's thickness, the
    # tunnels' block's walls round them
    tunnel_hole: float = 0.4  # round the top panel's tunnels' block in its hole (user, Dec 10: more room to tilt in)
    plunger_hole: float = 0.6  # round the button's plunger in its hole (user, Dec 29, 2026: bigger, it should move easily; 0.4 till then)
    button: tuple[float, float, float] = (6.0, 0.4, 1.0)  # the CB's button: its square's side (user, Dec 11: bigger), the slot round it, its
    # corners' fillets (user, Dec 11: not chamfers; the bridges meet the arcs' middles)
    button_bridge: tuple[float, float, float] = (1.2, 0.4, 4.8)  # its 4 bridges, from its corners (user, Dec 10: about 1 wide, 1 to 3
    # layers; Dec 15: 1.2, prints more repeatably): width, thickness (at the button's underside: not on the bed), length (3.8 till
    # Dec 28, 2026)
    button_spread: float = 25.0  # degrees of the bridges from X (user, Dec 28, 2026: a wider X, ><; 45 till then left 0.34 of panel between
    # their pockets and its edge, now 0.9)
    button_skin: float = 0.6  # the panel's top skin over the bridges' pockets: they don't show
    plunger: tuple[float, float] = (2.0, 0.2)  # the button's plunger: its square's side, its gap over the switch (user, Dec 23, 2026: pressing
    # the panel in front of the button clicked it, at 0.1). Printed (E480, Dec 28) it pressed all the time: 0.4 for a day, with 0.8 of travel;
    # back (user, Dec 29: the movement was fine, the hole was the problem: `plunger_hole`, BarSpec.edges)
    button_stop: float = 0.6  # the button's travel to the case under it: the switch clicks at 0.45 (0.2 to it, then its own 0.25). In
    # steps of a layer: the bridges lie on one (the panel prints on its top; 0.5 till Dec 23, 2026: between two). The
    # button and its bridges start this far over the panel's underside, in a recess of the panel: the case under the
    # panel is the stop, flat (user, Dec 15: the lower level in the case moved into the panel; the stop over the CB's
    # ceiling as thick as it can be)
    top_tilt_in: float = 6.0  # degrees: the top panel goes in tilted, its tongue first; the holes for its tunnels and plunger
    # take the turn (its M pin clears the case's top at 3.5)
    rear_panel: float = 1.5  # the CB's rear panel: its plate's thickness, in a recess in the rear face, its inner face just
    # behind the USB-C's room. Under the CB's ceiling, but where the USB-C and the slider are (its inside recess), it goes
    # on in to the board's room: the wall behind the board (user, Dec 15: 2.0 thick, no case wall in front of it; the
    # rear face 0.4 nearer the board, the panel with a recess inside)
    rear_low: float = 1.7  # its bottom over the case's underside (the case under it 1.6: the underside's edge is chamfered 1.0)
    rgb_window: float = 3.0  # the RGB LED's window: a rounded square (user, Dec 10), its tunnel as big
    rgb_cap: float = 0.8  # the RGB window's translucent cap: its thickness
    overmold: tuple[float, float, float] | None = None  # a recess round the USB-C opening for the plug's overmold: (width, height, depth). None: no recess
    # (user, Dec 15: it doesn't print well; the rear face nearer the board instead, WALLS.rear)
    rear_tongue: tuple[float, float, float] = (2.5, 1.2, 5.0)  # the rear panel's tongue at its left end: how far into the case, thick, high. The
    # filler going on left (its inner face the CB room's rear wall), in the middle of the panel's height (user, Dec 16:
    # was 3.0 x 0.85 under the board's level; taller, thicker, flat with the inside face as the top panel's), `tongue_slot` round it
    top_tongue: tuple[float, float] = (2.0, 1.0)  # the top panel's tongue at its left end: how far under the case, thick (user, Dec 15: taller)
    tongue_slot: float = 0.1  # round both tongues in their slots (user, Dec 15: less room; the rear one had 0.15 to 0.25)
    tongue_sag: float = 0.2  # more over both tongues: their slots' ceilings are overhangs in the case (printed on its bottom) and can
    # sag a layer (user, Dec 16)
    pry: tuple[float, float, float] = (5.0, 1.5, 0.6)  # the notches to lift the panels by (user, Dec 15: back, for a small flathead or tweezers;
    # Dec 16: bigger, 5 x 1.5; at the top panel's right end in the middle of its depth, at the rear panel's right end in
    # the middle of its height, only through the plate: the snap's socket block is behind it): along the panel's edge,
    # into the case from it, past the panel's inner face (the top panel's)
    peg: tuple[float, float, float] = (4.0, 0.1, 11.0)  # a peg on each panel near its tongue (user, Dec 20: the rear panel slid out along X
    # as it bulged; a feature that stops it sliding holds it taut): its square's side (user, Dec 21: about 4, was 2:
    # small features print round), the gap round it in its hole, how far right of the panel's left end its middle is. The rear panel's points forward into the case wall
    # behind the CB (y 16.15..18.05), the top panel's down into its pocket's floor
    top_peg: tuple[float, float] = (0.5, 0.4)  # the top panel's: how long, the case left under it (user, Dec 21: a floor under it again,
    # thin is fine: 2 layers over the CB's room)
    rear_peg: tuple[float, float, float] = (0.6, 1.2, 0.0)  # the rear panel's, a wedge (user, Dec 21): how long on the tongue's side (it passes
    # the case there while the panel slides left turned `rear_turn_in`), on the other side (what holds: a tall, sharp wall),
    # and how much that wall leans, with its hole's (0.15 on Dec 21 for the arc the peg swings in on; user, the same day: square, even if it
    # rubs going in)
    top_wall: float = 1.5  # the top panel this much shorter at its rear (user, Dec 20: 1 to 1.5): a wall 1.15 thick stands
    # between its pocket and the rear panel's recess, up from the CB's ceiling to the top
    slider_guide: float = 0.15  # over the slider's body, under the rear panel's filler (user, Dec 20: no top guide for the slider)
    rear_turn_in: float = 5.5  # degrees: the rear panel's right end out while its left end goes in (its M pin out of the socket;
    # Dec 21: 4 till then, more for the longer peg)
    handle: tuple[float, float, float, float] = (4.0, 1.0, 0.5, 0.8)  # the switch slider's round handle (user, Dec 10): its diameter, how far it stands
    # out of the rear face, the chamfer round its slot, its end rounded
    slider_cover: float = 1.0  # the slider's body covers its slot this far at both ends of its travel: no look inside
    slider: tuple[float, float] = (0.15, 1.0)  # its body behind the board's edge (user, Dec 10: 0.1 to 0.2; Dec 11: its fork too), its
    # corners rounded (its channel's aren't: a ceiling bridges better square)
    slider_body: float = 1.6  # its body's thickness along Y (user, Dec 23, 2026: 1.05 too thin, 1.4 or more), into the case in front of it
    slider_ceiling: float = 0.3  # over the slider's fork, under the case (user, Dec 11: 0.2 to 0.3; a bridge sags, it mustn't lock).
    # Over its body the channel goes up to the CB's ceiling (user, Dec 16: one overhang; the wall over the fork holds it)
    switch_travel: float = 3.0  # the slide switch's knob slides 3 mm along +X, towards USB-C (user, Dec 9)

    # --- The top panel's logo and place
    logo_panel: float = 22.0  # mm wide (less if it doesn't fit: `panel_round` from the panel's left end and from the windows' hole,
    # `logo_edge` from its front and rear): grooved into the CB's top panel left of its windows (user, Dec 11: a small one
    # above the keyboard, stealth too: the panel prints on its top face; Dec 13: a little bigger). 0: none
    logo_edge: float = 1.5
    top_land: float = 1.5  # the case the lip in front of the CB's top panel stands on: from the rear strip's room to the panel's
    # pocket (user, Dec 13: the lip between the keyboard's opening and the pocket stood on 0.1 of case)

    @property
    def battery_at(self) -> Pos:
        """Where the battery's own frame sits in K."""
        return Pos(*self.battery_place)

    @cached_property
    def biggest(self) -> Battery:
        """The biggest cell (README: 85 x 35 x 6.5): the battery's hole fits it, with `envelope_wall` round it."""
        return Battery("the biggest cell (README: 85 x 35 x 6.5)", 85.0, 35.0, 6.5, headroom=self.headroom)
