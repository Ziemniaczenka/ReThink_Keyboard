"""ThinkPad E480 keyboard (also E490, L480?: 40-pin FH52 matrix cable + 12-pin pointer/backlight, sizes TO CHECK).

Measured by the user, Dec 21, 2026 (reference/ReThink_E480.txt, photos of the top and the underside), put into the
keyboard frame K (keyboard.py): x from the plate's left edge here, moved to the middle below; y from its rear edge.

    plate       287.5 wide (79.5 left part, 100 TrackPoint buttons, 54, 54 arrows), 3.0 thick, flat underneath (no
                rear strip): its front edge at 115 from the rear on the left and in the middle, 122 under the arrows.
                Its corners rounded 2 seen from above, but not at the TrackPoint buttons' island (CORNER)
    keys        1.5 over the plate (to 4.5: the case's top round it is as high), 3.3 from the rear edge (the case's
                rear lip over it), KEYS_IN from the other edges
    front       a ledge (0.6 out, 0.6 thick, its top 1.3 under the plate's top) along the left part, the middle and the
                arrows, not on the island, 2 short of both ends; at the arrows' left end it runs out into the plate's
                round (user, Dec 22: "gradually fillets with the main fillet, maybe 2.6": R2.6, ending where the
                plate's R2 ends); 5 tabs (8 wide, 1.8 out, 1.0 thick, its top 1.3
                under the plate's top, the front corners chamfered 1): both slide under the case's front lip
    sides       an L-shaped notch in each side at 66 from the rear (y -66, both sides: 49 over the left front corner,
                56 over the arrows'): 0.9 in, open at the bottom, 3.5 wide (+Y) up to 1.3, 5.6 wide from 1.3 to 2.2.
                The case has a hook in each: what of the notch stays free where the keyboard sits and SLIDE back,
                less the gaps (_hooks(); added after the pocket). It drops in through the 3.5 opening, then SLIDE takes
                its arm over the plate's step: 1.65 of it with the 1.8 slide (stem 1.4 x 0.75, arm 0.55 thick, 3.2
                long). Small: it only keeps the sides from lifting
    island      the TrackPoint buttons' plate, 17 deep under the plate's front edge, x 79.5..179.5: 1.0 thinner (its
                underside at 1.0); round each of its 2 screws (82 apart, 9 in from its sides, 7.5 from its front) a
                recess Ø5.6 0.6 deep (its underside at 1.6). The screws (M2, captive) come down from the top through
                the buttons into a heat-set insert flush with the top of the case's boss in each recess. The island is
                thin and springy: it rides up 0.55 over the bosses on the way in and drops over them (the user,
                Dec 21): its underside is a flex block (room where it sits only, not swept). Flat under its screws it
                reaches further forward: ISLAND_PLAY more room in front of it
    underneath  the TrackPoint (two steps, 1.0 deep, the cables over it in that): 32 wide from 60 to 86 from the
                rear, 45 wide from 86 to the island (user, Dec 22: 86 is right), both with their right edge 142 from the plate's right edge;
                the cables (0.5, MARGIN round them): a strip 102..116 from the right edge (4..110 from the rear),
                across from 82 from the right edge to the TrackPoint (89..104), and to the left of the TrackPoint from
                13 from the left edge (77 from the rear to the front edge: a bounding box). Their tails go to the
                adapter board, which lies on the case's floor under the keyboard: the case's (cases/e480_case.py)
    way in      the rear first, tilted, under the case's rear lip, pushed back as far as it goes; dropped flat; slid
                SLIDE forward: the tabs and the ledge under the front lip, the side notches over the case's hooks,
                the island's recesses over the bosses; screwed from above. The way out: back SLIDE, then the front up
                (TILT) about PIVOT, just behind the plate's rear edge and over the keys. Then out in its own plane.
    corners     the front ones and the one beside the arrows are true rounds, swept (user, Dec 22: a fillet, not a
                chamfer). The rear ones are swept sharp: the case is square there, and with them rounded solidsweep
                0.2.0 finds no solid for the turn; the body has its rounds (notches)
    not here    the rear edge's 3 holes (12.5 wide, 1.2 high, 2.3 deep, centred 20 and 65 from the left, 20 from the
                right): a tongue would stay only 0.35 in them (2.3 less the slide and the gap)
    hook holes  ten in the underside (HOOK_HOLES; user, Dec 23, from the printed samples and a photo): each an opening 5.0
                long at least, and behind its rear end (+Y) a pocket over the bottom sheet. Cut from the body only; which
                of them get a hook: the case's (features/hooks.py)

Cells: Setup → The keyboard → Preview → Check → Fit gauge → Way in. All but the first two run only when you run THIS
file.
"""

# %% Setup
import sys
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Axis  # noqa: E402

from rethink_case.clearance import KEYBOARD  # noqa: E402
from rethink_case.keyboard import Holed, Keyboard, KeyboardSpec, Prism, box, corner, filleted  # noqa: E402
from rethink_case.moves import Slide, Turn  # noqa: E402
from rethink_case.parts.screws import M2_INSERT_4  # noqa: E402

# %% The keyboard
# x from the plate's left edge, y from its rear edge (negative: forward), z from its underside
WIDTH = 287.5  # the plate: 79.5 + 100 + 54 + 54 (the user: 287 to 288 in all)
ISLAND_X = (79.5, 179.5)  # the TrackPoint buttons' island
ARROWS_X = 233.5  # the arrows' part of the plate starts here
FRONT = -115.0  # the plate's front edge: left part and middle
ISLAND_FRONT = -132.0
ISLAND_PLAY = 0.5  # more room in front of the island (user, Dec 28, 2026, the first full print: screwed down flat it reaches further forward
# and pushed the keyboard 0.5 back, a gap in front of the keys). The inserts stay where they are
ARROWS_FRONT = -122.0
PLATE = 3.0  # its thickness
KEYS = 4.5  # the keys' top: 1.5 over the plate; the case's top round it too (user, Dec 21)
OPEN = KEYS + 15  # the room over the keys reaches up to here: nothing of the case over them
KEYS_REAR = 3.3  # from the rear edge to the first row: the case's rear lip over it
KEYS_IN = 1.5  # the keys from the plate's sides and front edge, about (from the photo; the room is open over all of the plate)
CORNER = 2.0  # the plate's corners seen from above, but at the island
NOTCH = (-66.0, 0.9, ((1.3, 3.5), (2.2, 5.6)))  # the side notches: y of their front, depth (x), (top, width +Y) per step
LEDGE = (0.6, 0.6, 1.3, 2.0)  # the front ledge: out, thick, its top under the plate's top; short of both ends by
TAB = (8.0, 1.8, 1.0, 1.3, 1.0)  # the front tabs: wide, out, thick, its top under the plate's top, the corners' chamfer
TABS = (14.0, 59.0, WIDTH - 92.0, WIDTH - 60.0, WIDTH - 14.0)  # their middles, x from the left edge (user: 14, 59 from the
# left; 14, 60, 92 from the right; Dec 22: 60, it was 59)
ISLAND_UNDER = 1.0  # the island's underside
SCREWS = ((ISLAND_X[0] + 9.0, ISLAND_FRONT + 7.5), (ISLAND_X[1] - 9.0, ISLAND_FRONT + 7.5))  # 82 apart
RECESS = (5.6, 1.6)  # round each screw under the island: Ø, its underside (0.6 over the island's)
TRACKPOINT = ((32.0, -60.0, -86.0), (45.0, -86.0, FRONT))  # its steps: wide, from y, to y; right edge 142 from the right
TRACKPOINT_RIGHT = WIDTH - 142.0
TRACKPOINT_DEPTH = 1.0
CABLE = 0.5  # the cables under the plate (where they're over the TrackPoint, its 1.0 has them)
MARGIN = 1.0  # round the cables' measured outlines (as the T420's), not past the plate's edges
EDGE_BARE = 2.0  # the plate's front edge left of the island: bare metal and thin film (the photo), no room for cables under it: it rests
# on the case's ledge there (user, Dec 25, 2026; features/under_plate.py: cables_room()). The cables' room ends where the ledge does
CABLES = (  # x0, x1, y0, y1 as measured
    ("the strip down the middle", WIDTH - 116.0, WIDTH - 102.0, -110.0, -4.0),  # a sticker, under 0.1 thick, no cable (user, Dec 23):
    # the control board's bar goes up to the plate under it (features/bars.py); the case keeps its room
    ("across to the TrackPoint", TRACKPOINT_RIGHT, WIDTH - 82.0, -104.0, -89.0),
    ("to the left edge", 13.0, TRACKPOINT_RIGHT - TRACKPOINT[1][0] - MARGIN, FRONT + EDGE_BARE + MARGIN, -77.0),  # a bounding box (user); to the
    # TrackPoint's side, its margin not past it (user, Dec 23: a ledge 0.5 wide beside the adapter board's room, x -42.1, y -74.05)
)
# The hook holes: x, y in K of each opening's middle and its front end, numbered as on the user's photo (reference/e480/
# bottom_circles.jpg; seen from below, so its left is +X). Measured by the user (Dec 23); each is in a gap between two keys of
# its row, a multiple of a quarter key (KEY / 4) from the keyboard's middle, within 0.25 of what was measured: x is that
# multiple. y as measured (the photo: within 0.5), 1, 4 and 5 in one row
KEY = 19.05
HOOK_HOLES = {n: (q * KEY / 4, y) for n, (q, y) in {
    1: (24, -54.0), 2: (22, -22.0), 3: (19, -95.8), 4: (16, -54.0), 5: (12, -54.0), 6: (3, -79.4), 7: (-4, -41.4), 8: (-11, -73.0),
    9: (-18, -35.0), 10: (-21, -84.2)}.items()}  # fmt: skip
HOOK_HOLE = (1.45, 5.0, 1.8, 0.9, 2.2)  # wide (1.3 to 1.6), the opening's length (5.0 to 5.4), the pocket behind it, the bottom
# sheet's thickness (samples with 0.7 squeeze it, 0.9 slide in), the room's top (a sample 2.2 high still goes in)
SLIDE = 1.8  # the last move in: forward (user, Dec 22: about 1.8, the hooks under the keyboard will decide; 2.4 till then: the
# side hooks don't need all of their notch's 2.1 step)
TILT = 5.0  # degrees, the front up on the way out (as the T420's)
PIVOT = (SLIDE + KEYBOARD.side + 0.05, KEYS + 0.5)  # y, z of the turn's axis (along X), the keyboard pushed back: just
# behind the plate's rear edge (its room's), over the keys: the rear goes forward, not back into the case's wall; the
# plate under the rear lip rises at most 0.29 (the lip's underside sloped that much). solidsweep 0.2.0 finds no solid for
# an axis over the plate itself (the plate under the lip would go down)


def _x(points):  # x from the left edge -> x from the middle
    return tuple((x - WIDTH / 2, y) for x, y in points)


def _box(name, x0, y0, x1, y1, z0, z1):  # x from the left edge
    return box(name, x0 - WIDTH / 2, y0, x1 - WIDTH / 2, y1, z0, z1)


def _round(reflex: bool = False) -> float:
    """A front corner's radius in the model: its room's (KEYBOARD.side out) is then CORNER, the outer corners' and the
    inside one's alike (as the T420's: more plate than the real one either way)."""
    return CORNER + KEYBOARD.side if reflex else CORNER - KEYBOARD.side


def _plate() -> Prism:
    """The plate without the island: its front corners round, the rear ones sharp (_rear_corners(); see `corners` above)."""
    pts = [((0, 0), 0), ((WIDTH, 0), 0), ((WIDTH, ARROWS_FRONT), _round()), ((ARROWS_X, ARROWS_FRONT), _round()),
           ((ARROWS_X, FRONT), _round(reflex=True)), ((0, FRONT), _round())]  # fmt: skip
    return filleted("plate", _x([p for p, _ in pts]), 0.0, PLATE, tuple(r for _, r in pts))


def _rear_corners() -> tuple[Prism, ...]:
    """What the rounds take off the plate's rear corners: from the body only."""
    return tuple(corner(f"corner {k}", x - WIDTH / 2, 0.0, sx, -1, CORNER, -1.0, PLATE + 1.0) for k, (x, sx) in enumerate(((0.0, 1), (WIDTH, -1)), 1))


def _notches() -> tuple[Prism, ...]:
    """The side notches: two steps on each side."""
    y, d, steps = NOTCH
    out, z0 = [], 0.0
    for k, (top, w) in enumerate(steps, 1):
        out += [_box(f"left notch {k}", -1, y, d, y + w, z0, top), _box(f"right notch {k}", WIDTH - d, y, WIDTH + 1, y + w, z0, top)]
        z0 = top
    return tuple(out)


def _hook_holes() -> tuple[Prism, ...]:
    """The holes for hooks in the underside: each its opening, and the pocket over the sheet behind it."""
    w, long, deep, sheet, top = HOOK_HOLE
    out = []
    for n, (x, y) in HOOK_HOLES.items():
        out.append(box(f"hook hole {n}", x - w / 2, y, x + w / 2, y + long, -1.0, top))
        out.append(box(f"hook hole {n}: pocket", x - w / 2, y + long - 0.1, x + w / 2, y + long + deep, sheet, top))
    return tuple(out)


def _tab_trims() -> tuple[Prism, ...]:
    """Over the front tabs, in front of the plate's room: the tabs, pushed back, are just behind that wall, and as the front goes
    up they swing 0.06 past it (of the 0.15 of gap): the wall stays straight there (user, Dec 23)."""
    w, length, _, under, c = TAB
    z0, half = PLATE - under + KEYBOARD.ceiling, w / 2 - c + 0.2  # the tab's front between its chamfers: clear of the plate's round beside the arrows
    out = []
    for k, x in enumerate(TABS, 1):
        y = (ARROWS_FRONT if x > ARROWS_X else FRONT) - KEYBOARD.side
        out.append(_box(f"over front tab {k}", x - half, y - length, x + half, y, z0, OPEN))
    return tuple(out)


def _hooks() -> tuple[Prism, ...]:
    """The case's hooks in the side notches: what of each notch stays free where the keyboard sits and SLIDE back,
    less the gaps (KEYBOARD: side 0.15 to the plate, its ceiling's over the plate's step, its floor's under the notch's
    top), into the wall by 0.5: a stem from the ledge under the plate and an arm over the plate's step, no longer than
    what goes down through the notch's opening with the keyboard pushed back."""
    y, d, ((low, w_low), (top, w_top)) = NOTCH
    g = KEYBOARD
    y0 = y + SLIDE + g.side  # the free part's front, the keyboard pushed back
    y1 = y + min(w_top, SLIDE + w_low) - g.side  # the arm's end: the notch's, or the opening's pushed back
    out = []
    for side, (x0, x1) in (("left", (-0.5, d - g.side)), ("right", (WIDTH - d + g.side, WIDTH + 0.5))):
        out.append(_box(f"{side} hook: stem", x0, y0, x1, y + w_low - g.side, -g.floor - 0.5, top - g.floor))
        out.append(_box(f"{side} hook: arm", x0, y0, x1, y1, low + g.ceiling, top - g.floor))
    return tuple(out)


def _front() -> tuple[Prism, ...]:
    """The ledge and the tabs on the front edge (each from 0.5 inside the plate: one solid with it)."""
    out, thick, under, short = LEDGE
    top = PLATE - under
    ledges = ((short, ISLAND_X[0], FRONT), (ISLAND_X[1], ARROWS_X - CORNER, FRONT))  # not on the inside corner's round
    ledge = [_box(f"front ledge {k}", x0, y - out, x1, y + 0.5, top - thick, top) for k, (x0, x1, y) in enumerate(ledges, 1)]
    # the arrows': its left end runs out into the plate's round (user, Dec 22: about R2.6): both end at the same height.
    # 0.05 off the plate's side: leaving it at one point in one direction, the two rounds' gap starts at nothing, and the
    # 3MF's mesh isn't closed there
    x0, x1, y0, y1 = ARROWS_X + 0.05, WIDTH - short, ARROWS_FRONT - out, ARROWS_FRONT + CORNER + 1.0
    ledge.append(filleted("front ledge 3", _x(((x0, y0), (x1, y0), (x1, y1), (x0, y1))), top - thick, top, (_round() + out, 0.0, 0.0, 0.0)))
    w, length, thick, under, c = TAB
    tabs = []
    for k, x in enumerate(TABS, 1):
        y = ARROWS_FRONT if x > ARROWS_X else FRONT
        pts = ((x - w / 2, y + 0.5), (x - w / 2, y - length + c), (x - w / 2 + c, y - length), (x + w / 2 - c, y - length),
               (x + w / 2, y - length + c), (x + w / 2, y + 0.5))  # fmt: skip
        tabs.append(Prism(f"front tab {k}", _x(pts), PLATE - under - thick, PLATE - under))
    return (*ledge, *tabs)


def _island_underside() -> Prism:
    """The island under its recesses: the flex block (see the module docstring)."""
    (x0, x1), d = ISLAND_X, RECESS[0]
    pts = _x(((x0, ISLAND_FRONT), (x1, ISLAND_FRONT), (x1, FRONT + 0.5), (x0, FRONT + 0.5)))
    return Holed("island: under the recesses", pts, ISLAND_UNDER, RECESS[1], tuple((x - WIDTH / 2, y, d) for x, y in SCREWS))


def _cables() -> tuple[Prism, ...]:
    """The cables' rooms, MARGIN bigger than measured but not past the plate's edges."""
    m = MARGIN
    return tuple(_box(f"cables: {name}", max(x0 - m, 0), max(y0 - m, FRONT), min(x1 + m, WIDTH), min(y1 + m, 0), -CABLE, 0.0) for name, x0, x1, y0, y1 in CABLES)


def _open_over_keys() -> Prism:
    """The plate's outline with the island and its play, from the keys' rear forward: nothing of the case over it."""
    (x0, x1), r = ISLAND_X, _round()
    pts = (((0, -KEYS_REAR), 0), ((WIDTH, -KEYS_REAR), 0), ((WIDTH, ARROWS_FRONT), r), ((ARROWS_X, ARROWS_FRONT), r), ((ARROWS_X, FRONT), _round(reflex=True)),
           ((x1, FRONT), 0), ((x1, ISLAND_FRONT - ISLAND_PLAY), 0), ((x0, ISLAND_FRONT - ISLAND_PLAY), 0), ((x0, FRONT), 0), ((0, FRONT), r))  # fmt: skip
    return filleted("open over the keys", _x([p for p, _ in pts]), PLATE, OPEN, tuple(r for _, r in pts))


KEY_OUTLINE = (  # the keys and the TrackPoint buttons
    (KEYS_IN, -KEYS_REAR), (WIDTH - KEYS_IN, -KEYS_REAR), (WIDTH - KEYS_IN, ARROWS_FRONT + KEYS_IN), (ARROWS_X + 1, ARROWS_FRONT + KEYS_IN),
    (ARROWS_X + 1, FRONT + KEYS_IN), (ISLAND_X[1] - 0.5, FRONT + KEYS_IN), (ISLAND_X[1] - 0.5, ISLAND_FRONT + 0.5),
    (ISLAND_X[0] + 0.5, ISLAND_FRONT + 0.5), (ISLAND_X[0] + 0.5, FRONT + KEYS_IN), (KEYS_IN, FRONT + KEYS_IN),
)  # fmt: skip
TP = TRACKPOINT_RIGHT

E480 = KeyboardSpec(
    name="ThinkPad E480",
    blocks=(
        _plate(),
        *_front(),
        _box("island", ISLAND_X[0], ISLAND_FRONT, ISLAND_X[1], FRONT + 0.5, RECESS[1], PLATE),
        Prism("keys", _x(KEY_OUTLINE), PLATE, KEYS),
        *(_box(f"TrackPoint {k}", TP - w, y1, TP, y0, -TRACKPOINT_DEPTH, 0.0) for k, (w, y0, y1) in enumerate(TRACKPOINT, 1)),
    ),
    flex=(_island_underside(),),
    lip_top=KEYS,
    extras=_cables(),
    room=(_open_over_keys(), _box("in front of the island", ISLAND_X[0], ISLAND_FRONT - ISLAND_PLAY, ISLAND_X[1], ISLAND_FRONT + 0.5, ISLAND_UNDER, PLATE)),
    inserts=tuple((x - WIDTH / 2, y, RECESS[1] - KEYBOARD.floor) for x, y in SCREWS),  # the bosses' tops: under the recesses
    insert=M2_INSERT_4,
    notches=(*_notches(), *_rear_corners(), *_hook_holes()),
    fills=_hooks(),
    trims=_tab_trims(),
    removal=(Slide((0, SLIDE, 0)), Turn(Axis((0, *PIVOT), (-1, 0, 0)), TILT)),
    source="measured by the user, Dec 21 and 22, 2026 (reference/ReThink_E480.txt): TO CHECK with the fit gauge",
)


@lru_cache
def e480() -> Keyboard:
    return Keyboard(E480)


# %% Preview
# Preview: the keyboard, its pocket (see-through), the inserts
if __name__ == "__main__":
    from ocp_vscode import show

    kb = e480()
    body, pocket = kb.body(), kb.keepout()
    show(body, pocket, *kb.inserts(), names=["E480", "pocket", "insert 1", "insert 2"], alphas=[1, 0.25, 1, 1])

# %% Check
# Check: size, the pocket, what's left of the case in the side notches and under the island
if __name__ == "__main__":
    from dataclasses import replace

    from build123d import Align, Box, Pos

    from rethink_case.checks import problems

    bb = body.bounding_box()
    print(f"keyboard {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, volume {body.volume:.0f}")
    print(f"pocket valid {pocket.is_valid}, problems {problems(pocket)}, {len(pocket.faces())} faces")
    rigid = Keyboard(replace(E480, flex=()))  # the keyboard without its flex block
    print(f"the way out, all but the island's underside in the pocket all the way: {(rigid.placed() - pocket).volume < 1e-6}")
    y, d, steps = NOTCH
    for side, x in (("left", -WIDTH / 2), ("right", WIDTH / 2 - d)):
        notch = Pos(x, y, 0) * Box(d, steps[-1][1], steps[-1][0], align=(Align.MIN, Align.MIN, Align.MIN))
        hook = notch - pocket
        b = hook.bounding_box() if hook.volume > 1e-6 else None
        print(f"{side} side's hook: {hook.volume:.2f} mm3" + (f", y {b.min.Y:.2f}..{b.max.Y:.2f}, z {b.min.Z:.2f}..{b.max.Z:.2f}" if b else ""))

# %% Fit gauge
# Fit gauge: export into 3D-models/tests/E480 (STEP and 3MF), print flat as it lies; and its island alone (a quick print)
if __name__ == "__main__":
    from build123d import Align, Box, Pos
    from cad_tools import export

    from rethink_case import TESTS
    from rethink_case.checks import H2D, fits

    EXPORT = True  # True: export on every run (a file changes only when the geometry did)
    gauge = kb.fit_gauge()
    island = gauge & Pos((ISLAND_X[0] + ISLAND_X[1]) / 2 - WIDTH / 2, ISLAND_FRONT - 5, -20) * Box(ISLAND_X[1] - ISLAND_X[0] + 16, 30, 40, align=(Align.CENTER, Align.MIN, Align.MIN))
    print(f"fit gauge: {gauge.bounding_box().size}, {gauge.volume / 1000:.1f} cm3, fits the {H2D.name}: {fits(gauge, Pos(), H2D)}")
    print(f"its island: {island.bounding_box().size}, {island.volume / 1000:.1f} cm3")
    show(gauge, body, *kb.inserts(), names=["fit gauge", "E480", "insert 1", "insert 2"], alphas=[1, 0.3, 1, 1])
    if EXPORT:
        export(gauge, TESTS / "E480" / "E480_fit_gauge", formats=("step", "3mf"))
        export(island, TESTS / "E480" / "E480_fit_gauge_island", formats=("step", "3mf"))

# %% The way in
# The way in: the keyboard at each stage over the fit gauge
if __name__ == "__main__":
    import math

    from build123d import Vector

    APPROACH = 30.0  # mm in its own plane: where it starts, tilted, before it's pushed in
    a = math.radians(TILT)
    out = Vector(0, -APPROACH * math.cos(a), APPROACH * math.sin(a))  # forward and up, in its own plane
    deepest = kb.placed()  # pushed back, the front up
    stages = [
        (Pos(out) * deepest, f"1: tilted {TILT:g}°, {APPROACH:g} mm out", "lightblue", 0.3),
        (deepest, "2: pushed in as deep as it goes, the rear under the rear lip", "deepskyblue", 0.4),
        (kb.placed(E480.removal[:1]), "3: dropped flat: the island rides on the bosses", "royalblue", 0.5),
        (body, f"4: slid {SLIDE:g} forward, the tabs under the front lip, the notches over the hooks; screwed", "gray", 1),
    ]
    rows = [(gauge, "fit gauge", "khaki", 1), *stages]
    objs, names, colors, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(colors), alphas=list(alphas))
