"""The case's features, shared by every keyboard's case (split out of cases/t420_case.py, Dec 21, 2026). Each builder gets the
dimensions first (dims.py: Dims, `like this` below), the keyboard and the bays it needs, and gives BarSpecs or cuts in K:

    dims.py       every dimension with its reason
    bars.py       the boards' bars, the adapter board's place and way
    battery.py    the battery's hole, envelopes, bar
    cb_panels.py  the control board's top and rear panels, the switch slider
    channels.py   the cables' channels, the flat bay, the ceilings over the adapter board, the drain slots
    profile.py    the palm rest and the opening's rim
    common.py     what they share

Features (M5 sixth try; user Dec 10: rounded corners, the bars simpler, the battery's envelope a case):
    bars           a flat plate per board and for the battery (`bar` thick, printed on its top face, the pins up),
                   its corners rounded (nothing to catch on), an M pin at each end into a socket in the case, the
                   case open over it up to the keyboard. The boards' bars: the underside on the part's top,
                   trapezoid hooks over its edge (45° both sides), a rib along the edge (the part's thickness: it
                   can't slide out), a cutout under the top skin for the FFC cables (through the rib: the bar
                   bridges them). The CB's: one rectangle in front of the board, from the flat bay to past the
                   board's right end (it covers the FFC cables), its right hook wide (user, Dec 11); it lifts from
                   the empty way in front of it (the finger room) and a pit in front of its right end. The AB's:
                   behind the board on the shelf round post 1, a slot round the post (it moves on the keyboard's
                   way in: the case's hole there, user Dec 13), its pins in the middle between finger cutouts at its
                   ends: `finger_under` under the bar, their corners `finger_round`, clear of the bar's round corners (user, Dec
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
                   it, the ceiling between 0.5 over it (`hold`); it slides back under them. One per cell; it slides in with the cell. The slot where the
                   cell's cable leaves: Framework's (short; user, Dec 18) out of its rear side into a room behind
                   the cell for the turn, then through the right end in line with the PicoBlade; the 503450's
                   (5-6 cm) through the front, into the store under the battery bar. The 503450 (user, Dec 20:
                   measured, it didn't fit) `envelope_end_wall` further left than Framework's (its right wall 2.0), in the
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
                   the AB's front edge (`ab_lip`), open up to it (no thin flap under the plate)
    CB top panel   a rounded island in the case's top, as long as the rear panel: 4 windows over the status LEDs
                   (a tunnel each in one block; translucent caps), a button over the tact switch on 4 bridges at
                   45° from its round corners, hidden under its skin, 0.4 over the panel's underside (the case's
                   flat top under the panel stops it, a plunger presses the switch), an M snap at its right end, a
                   tongue under the case at its left, a peg near it down into the case (user, Dec 20: it stops
                   the panel sliding out along X). `top_wall` shorter at its rear: a wall between its pocket and the
                   rear panel's recess. It goes in tilted (the holes for its tunnels, plunger and peg take the turn)
    CB rear panel  a rounded island in the rear face: the USB-C opening (a recess round it for the plug's
                   overmold), the RGB LED's window (a translucent cap over a tunnel from the LED), the slider's
                   slot (chamfered) in a frame. A tongue at its left end under the recess's end (the CB higher
                   leaves no room for a snap there), an M snap at its right (beside the CB's room), a peg near the
                   tongue forward into the case (user, Dec 20: it slid out along X as it bulged). Its filler inside
                   as high as the plate (one ceiling over the recess), over the slider's body too (its top guide).
                   It goes in turned: the left end first, slid left, the right end pressed in
    switch slider  in a channel behind the CB (the case above and below, `slider_ceiling` over it, its corners square),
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
"""
