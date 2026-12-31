"""ThinkPad T420 keyboard (also T410, T510, T520, W510, W520, X220: same mezzanine family, sizes TO CHECK).

The numbers are the Fusion prototype's model of it (reference/rethink/T420.step, which the user measured),
put into the keyboard frame K (keyboard.py): x from the plate's left edge here, moved to the middle below.
TO CHECK on the real keyboard with the fit gauge.

    plate       287.7 wide; its front part 2.3 thick (rim and tabs), 5 tabs on the front edge (8 wide,
                1.3 deep, 45-degree corners) that slide under the case's lip
                Its front corners rounded seen from above, the keys' and the opening's too (CORNER)
    rear strip  the plate's last 28 mm: underside 2.1 higher, rim 3.6 high, a tab on the rear edge
    keys        up to 7.1, 1 mm in from the plate's edges, to 3 mm from the rear edge
    top bar     the buttons' bar behind the keys, on the left: it overhangs the rear edge by 0.75 over a slot
                (2 high) that the case's tongue goes into
    underneath  the pointing stick (30.7 x 32.2, 3 deep), the connector (the adapter board plugs in from below),
                two posts (4.5): an M2 x 5 from below into each, 3 deep (the prototype: 2, with a 3 mm boss)
    extras      the prototype's: 0.2 over the case's tongue in the slot (the gaps give 0.05), 1.5 round
                the pointing stick's shield (its legs), Ø7 round the posts (in case they're a bit off)
    room        open over the rim and the keys (the case covers the tabs, the rear strip and, HIDE deep, the plate's front
                edge between the tabs); the
                keyboard's cables underneath (CABLES_*, SLOPE, BRACKET_*: measured by the user, Dec 17, with
                margins): under the plate round the pointing stick and the connector, up the step to the rear strip
                at a slope (stairs), the bracket at their end under the rear strip
    drains      DRAINS: where the plate's rim is cut away at its front edge (the case's drain slots)
    way in      the rear first, tilted, the top bar's slot onto the case's tongue and the rear strip under the
                rear lip, as deep as it goes (BACK); dropped flat; slid BACK forward, the tabs under the
                front lip; screwed from below. The way out backwards: back, then the front up (PIVOT,
                TILT): swept. The rest is in its own plane, clear of the lips
                (test_keyboard.py: test_t420_goes_in_along_its_plane). The Way in cell shows it.

Cells: Setup → The keyboard → Preview → Compare → Check → Fit gauge → Way in. All but the first two run only
when you run THIS file.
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
from rethink_case.keyboard import Keyboard, KeyboardSpec, Post, Prism, box, filleted  # noqa: E402
from rethink_case.moves import Slide, Turn  # noqa: E402
from rethink_case.parts.screws import M2X5  # noqa: E402

# %% The keyboard
WIDTH = 287.7  # the plate, left edge to right edge
SIDE_FIT = 0.15  # the outlines drawn this much narrower at the left and right edges: with KEYBOARD.side round them the pocket is
# as wide as the plate, as the prototype's (user, Dec 23, 2026: 0.3 more room side to side was too much, the prototype fitted better)
BACK = 1.3  # the way in: pushed back this far, dropped, slid forward (user, Dec 23, 2026: 1.5 left 0.8 between the lips and the
# keyboard's edge: more than it needs). As deep as the tabs: less, and they don't come out from under the lips
TAB_ROOM = 0.35  # more room in front of the tabs, under the lip: 0.5 in all, as the prototype's (Dec 23, 2026: the plate's edge stops
# the keyboard, not a tab)
OPEN = 7.1 + 15  # the room over the keys reaches up to here: nothing of the case over them


def _x(points):  # x from the left edge -> x from the middle
    return tuple((min(max(x, SIDE_FIT), WIDTH - SIDE_FIT) - WIDTH / 2, y) for x, y in points)


def _box(name, x0, y0, x1, y1, z0, z1):  # x from the left edge
    return box(name, x0 - WIDTH / 2, y0, x1 - WIDTH / 2, y1, z0, z1)


PLATE = _x((  # the plate's outline (its front part), with the front tabs; y from the rear edge
    (0, -124.6), (0, -26.3), (287.7, -26.3), (287.7, -131.6),
    (266.2, -131.6), (264.9, -132.9), (259.5, -132.9), (258.2, -131.6),  # tab
    (233.5, -131.6), (233.5, -124.6),
    (195.0, -124.6), (193.7, -125.9), (188.3, -125.9), (187.0, -124.6),  # tab
    (167.0, -124.6), (167.0, -145.0),
    (133.5, -145.0), (132.2, -146.3), (126.8, -146.3), (125.5, -145.0),  # tab
    (92.0, -145.0), (92.0, -124.6),
    (77.0, -124.6), (75.7, -125.9), (70.3, -125.9), (69.0, -124.6),  # tab
    (27.0, -124.6), (25.7, -125.9), (20.3, -125.9), (19.0, -124.6),  # tab
))  # fmt: skip
REAR = _x((  # the rear strip, with the rear tab (1.6 deep)
    (0, -28.0), (287.7, -28.0), (287.7, 0), (167.7, 0), (166.1, 1.6), (16.6, 1.6), (15.0, 0), (0, 0),
))  # fmt: skip
KEYS = _x((  # the keys, 1 mm in from the edges, 3 mm from the rear edge
    (1, -3), (286.7, -3), (286.7, -130.6), (234.5, -130.6), (234.5, -123.6), (167, -123.6), (167, -145),
    (92, -145), (92, -123.6), (1, -123.6),
))  # fmt: skip
HIDE = 0.8  # the case's second lip (user, Dec 23, 2026): this far over the plate's front edge, which shows about 1.2 wide in front of the
# keys (1.0 here: 0.2 is left to the keys). Not at the stick buttons (they reach the plate's edge). Less than BACK: the plate
# drops in behind it and slides under. The tabs reach 1.3 further forward: a notch over each (NOTCH), else BACK would have to be 2.1,
# with as much more gap behind the top bar
_LIP = HIDE + KEYBOARD.side  # its edge as a room's outline (which grows by the gap)
OPEN_OVER_KEYS = _x((  # the plate's outline without its tabs, from the keys' rear (the top bar's rear on the left); its front edge at
    # the lip's
    (0, -3), (18, -3), (18, 0), (164.7, 0), (164.7, -3), (287.7, -3), (287.7, -131.6 + _LIP), (233.5, -131.6 + _LIP),
    (233.5, -124.6 + _LIP), (167, -124.6 + _LIP), (167, -145), (92, -145), (92, -124.6 + _LIP), (0, -124.6 + _LIP),
))  # fmt: skip
# The keyboard's cables underneath (user, Dec 10: from the pointing stick and the connector to the keyboard's rear; one
# FPC thick under the plate; at an angle up the step from the plate to the rear strip; a bracket 1.5 thick at their
# end, under the rear strip). Measured by the user, Dec 17 (a photo of the underside; x from the plate's left edge, y
# from its rear edge, as above). Rough, and they differ between keyboards: the rooms MARGIN bigger all round than
# measured (user, Dec 17); the thicknesses already have their margin (user, Dec 18).
MARGIN = 1.0  # round the measured outlines
DEPTH_MARGIN = 0.0  # under the measured thicknesses (user, Dec 18: none, the measured ones have it; Dec 17: 0.3)
CABLE = 0.5  # the cables' thickness, everywhere ("at most")
CABLES_UNDER_PLATE = (  # their outline under the plate (the prototype's, round the pointing stick and the connector: it
    (107.5, -117.8), (175.7, -117.8), (175.7, -24.8), (107.5, -24.8),  # covers the measured cables with room)
)  # fmt: skip
CABLES_DEPTH = CABLE + DEPTH_MARGIN  # the room under the plate and under the rear strip
CABLES_X = (118.0, 170.5)  # between the step and the bracket: from 14 in from its body's left end to 34 past its right
SLOPE = (-26.3, -15.9)  # y: up the step at a slope, from CABLE under the plate at the plate's rear edge to CABLE
# under the rear strip at the bracket's front (the user's side view; its length read from it, not measured)
STEPS = 4  # the slope's room as stairs, each step under the slope's lowest point over it (moved MARGIN back)
BRACKET_X = (99.0, 141.5)  # the bracket's ends, its ears included (42.5 wide; 25 from the rear tab's end, 167.7)
BRACKET_EAR = (5.0, 10.5)  # each ear (a screw's): wide, deep from the rear edge
BRACKET_BODY = 7.0  # the body between the ears: this much deeper; the cables leave it at its front
BRACKET_REAR = 1.6  # the rear edge it was measured from: the rear tab's (not grown: the plate ends there)
BRACKET_DEPTH = 1.1  # its thickness, under the rear strip (user, Dec 18: about 1 to 1.1; Dec 10: 1.5)


def _bracket():
    """The bracket's outline, MARGIN bigger (not past the rear edge): ears at both ends, the body deeper."""
    (x0, x1), (w, d), m, r = BRACKET_X, BRACKET_EAR, MARGIN, BRACKET_REAR
    ears, body = r - d - m, r - d - BRACKET_BODY - m
    return ((x0 - m, r), (x1 + m, r), (x1 + m, ears), (x1 - w + m, ears), (x1 - w + m, body), (x0 + w - m, body),
            (x0 + w - m, ears), (x0 - m, ears))  # fmt: skip


def _slope(strip: float) -> tuple[Prism, ...]:
    """The cables' room up the step: STEPS boxes from the plate's rear edge to the bracket's front (MARGIN more
    each way), up to the rear strip's underside `strip`. The cables' underside rises from CABLE under the plate to
    CABLE under the rear strip; moved MARGIN back and DEPTH_MARGIN down, each box's floor is its lowest point."""
    (y0, y1), (x0, x1), m = SLOPE, CABLES_X, MARGIN
    low, high = -CABLES_DEPTH, strip - CABLES_DEPTH
    a, b = y0 - m, y1 + m
    step = (b - a) / STEPS

    def floor(y):  # the slope's underside, MARGIN back
        return low + (high - low) * min(max((y - (y0 + m)) / (y1 - y0), 0.0), 1.0)

    return tuple(_box(f"cables up the step {k + 1}", x0 - m, a + k * step, x1 + m, a + (k + 1) * step, floor(a + k * step), strip) for k in range(STEPS))


DRAINS = (  # the drain slots in the laptop (user, Dec 17): the plate's rim is cut away at its front edge there, the
    (43.0, 57.0, -124.6),  # water runs forward over the edge, then down. x0, x1 from the left edge, the plate's front
    (243.7, 255.7, -131.6),  # edge there. The case drains them: features/channels.py, drains()
)  # fmt: skip
PLATE_CORNER = 0.5  # the pocket's corners round the plate, as the prototype's (Dec 23, 2026: with 1.0 a plate's corner sharper than
# that met the pocket's round first and stopped the slide)
INNER = 2.5  # the case's corner that stands out into the keyboard's outline left of the arrows, seen from above: the plate's own inside
# corner there is rounder than 1.0 and stopped its slide (user, Dec 23, 2026: one of the causes for certain, 2 or more between the right
# Ctrl and the left arrow; without the envelope it stopped too). The two beside the stick buttons stay CORNER: the plate's are sharp
# there (user)
ARROWS = 233.5 - WIDTH / 2  # its x (the plate's; the keys' 1.0 further right)
CORNER = 1.0  # the corners of the plate's front part seen from above (user, Dec 18: the keyboard has them, about 1;
# not modeled before): the case's walls round them get this radius. The model's own radii are the room's gap
# (KEYBOARD.side) smaller at a convex corner, bigger at a reflex one (_front_corners): more plate than the real one
# either way, so its room is no tighter


def _front_corners(points, r: float = CORNER) -> tuple[float, ...]:
    """The radius at each point of an outline (for filleted()) so that its room, KEYBOARD.side bigger, has r at each
    corner of the front edge (y < -100) between two straight edges, neither a tab's (2 r long at least); at the reflex
    ones (the case's corners there stand out: rounder never stops the keyboard) INNER beside the arrows, else CORNER. 0 elsewhere:
    the tabs, the rear (under the case's lips)."""
    pts, side = list(points), KEYBOARD.side
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    radii = []
    for a, v, b in zip(pts[-1:] + pts[:-1], pts, pts[1:] + pts[:1]):
        straight = all((p[0] == v[0] or p[1] == v[1]) and abs(p[0] - v[0]) + abs(p[1] - v[1]) >= 2 * r for p in (a, b))
        turn = (v[0] - a[0]) * (b[1] - v[1]) - (v[1] - a[1]) * (b[0] - v[0])
        inner = INNER if abs(v[0] - ARROWS) < 1.5 else CORNER
        radii.append((r - side if turn * area > 0 else inner + side) if v[1] < -100.0 and straight else 0.0)
    return tuple(radii)


TABS = tuple(tuple(PLATE[i : i + 4]) for i in range(len(PLATE) - 3) if PLATE[i][1] == PLATE[i + 3][1] and abs(PLATE[i + 1][1] - PLATE[i][1] + 1.3) < 1e-6 and PLATE[i + 1][1] == PLATE[i + 2][1])


def _tab_trims() -> tuple[Prism, ...]:
    """Over the front tabs, in front of the plate's room: pushed back BACK, the tabs swing 0.2 forward again as the front goes up,
    0.06 past that wall (the rear gap gives 0.15 more). It stays straight there, as the E480's (Dec 23, 2026)."""
    z0, side = 2.3 + KEYBOARD.ceiling, KEYBOARD.side
    return tuple(box(f"over front tab {k}", min(a[0], d[0]) - 0.4, b[1] - 1.0, max(a[0], d[0]) + 0.4, a[1] - side, z0, OPEN) for k, (a, b, _, d) in enumerate(TABS, 1))


NOTCH = 4.75  # half the width of the lip's notch over a front tab (the tab 8 wide at its root)


def _notches() -> tuple[Prism, ...]:
    """The front lip open over the tabs, back to the plate's edge: pushed back BACK, they are still in front of the lip's edge."""
    r = 0.5 - KEYBOARD.side
    found = []
    for k, (a, _, _, d) in enumerate(TABS, 1):
        if a[1] > -140.0:  # not at the pointing stick buttons': no lip there
            x, w, y = (a[0] + d[0]) / 2, NOTCH - KEYBOARD.side, a[1]
            found.append(filleted(f"tab {k}: over it", ((x - w, y), (x + w, y), (x + w, y + HIDE + 1.0), (x - w, y + HIDE + 1.0)), 2.3, OPEN, (r, r, 0.0, 0.0)))
    return tuple(found)


LIP_RISE = 0.65  # the front lip's underside rises this much to its edge, 0.95 out (34 degrees): it prints without supports. Level, it
# hung in the air along nearly the whole front, and what sags there stops the plate


def _under_lip() -> tuple[Prism, float]:
    """The room under the front lip (KeyboardSpec.slants): the plate's front outline over its room, the lip's edge's at the top. Their
    corners have the same radii: the slope runs on round them (user, Dec 23, 2026: it broke off beside each round)."""
    front = _x(((0, -110), (0, -124.6), (92, -124.6), (92, -145), (167, -145), (167, -124.6), (233.5, -124.6), (233.5, -131.6), (287.7, -131.6), (287.7, -110)))
    z = 2.3 + KEYBOARD.ceiling
    return filleted("under the front lip", front, z, z + LIP_RISE, _front_corners(front, PLATE_CORNER)), _LIP


POSTS = ((165.7 - WIDTH / 2, -76.3), (135.0 - WIDTH / 2, -139.7))
SLOT = (3.6, 5.6)  # under the top bar's overhang, x 21..161.7: the case's tongue goes in here
PIVOT = (3.5, 7.5)  # y, z of the turn's axis (along X): above and behind the rear, the keyboard pushed back 1.5.
# (BACK now; the axis where it was.) The front goes up, the rear slides a little forward, out from under the lips. (solidsweep can't yet turn a
# prism about an axis that meets one of its faces in the middle: this axis meets none.)
TILT = 5.0  # degrees: the prototype's 0.3 over its 3 mm deep rear lip lets it tilt about 5.7 (TO CHECK)

T420 = KeyboardSpec(
    name="ThinkPad T420",
    blocks=(
        filleted("plate", PLATE, 0.0, 2.3, _front_corners(PLATE, PLATE_CORNER)),
        Prism("rear strip", REAR, 2.1, 3.6),
        filleted("keys", KEYS, 2.3, 7.1, _front_corners(KEYS)),  # the stick buttons reach the plate's front edge
        _box("top bar", 18, -3, 164.7, 0, 3.6, 7.1),
        _box("top bar: overhang", 18, 0, 164.7, 0.75, SLOT[1], 7.1),
        _box("top bar: slot's left end", 18, 0, 21, 0.75, *SLOT),
        _box("top bar: slot's right end", 161.7, 0, 164.7, 0.75, *SLOT),
        _box("pointing stick", 112.5, -107.8, 143.2, -75.6, -3.0, 0.0),
        _box("connector", 161.93, -105.17, 164.47, -92.42, -3.0, 0.0),
        *(Post(f"post {k}", x, y, 4.5, -3.0, 0.0) for k, (x, y) in enumerate(POSTS, 1)),
    ),
    lip_top=6.0,  # the prototype case's top around the keyboard
    extras=(  # the prototype's room that moves with it
        _box("play over the tongue", 21, 0, 161.7, 0.75, SLOT[1] - 0.15, SLOT[1]),  # 0.2 over it, not 0.05
        _box("pointing stick shield's legs", 111.0, -109.3, 144.7, -74.1, -3.0, 0.0),  # 1.5 round the shield
        *(Post(f"post {k}: room", x, y, 7.0, -3.0, 0.0) for k, (x, y) in enumerate(POSTS, 1)),  # if they're off
    ),
    room=(
        filleted("open over the keys", OPEN_OVER_KEYS, 2.3, OPEN, _front_corners(OPEN_OVER_KEYS, PLATE_CORNER)),  # with 1.0 the plate's
        # corners, dropping in behind the lip, cut into its round
        *_notches(),
        _box("open over the top bar", 18, 0, 164.7, 0.75, 7.1, OPEN),
        *(Prism(f"tab {k}: in front of it", tuple((x, y - TAB_ROOM) for x, y in tab), 0.0, 2.3) for k, tab in enumerate(TABS, 1)),
        Prism("cables under the plate", _x(CABLES_UNDER_PLATE), -CABLES_DEPTH, 0.0),
        *_slope(2.1),
        Prism("cables' bracket under the rear strip", _x(_bracket()), 2.1 - BRACKET_DEPTH - DEPTH_MARGIN, 2.1),
    ),
    connector="connector",
    screws=("post 1", "post 2"),
    screw=M2X5,
    engage=3.0,  # the user, Dec 9: tested 3 mm into the posts, trouble from about 3.5 (the prototype: 2)
    trims=_tab_trims(),
    slants=(_under_lip(),),
    removal=(Slide((0, BACK, 0)), Turn(Axis((0, *PIVOT), (-1, 0, 0)), TILT)),
    source="Fusion prototype's T420 model (measured by the user), Dec 2026: TO CHECK with the fit gauge",
)


@lru_cache
def t420() -> Keyboard:
    return Keyboard(T420)


def prototype() -> dict:
    """The Fusion prototype, moved into K: its "keyboard" and "keepout" (T420.step) and its "case"
    (ReThink_T420.step, all its bodies). Only what's there: reference/rethink/ is gitignored."""
    from build123d import Compound, Pos, Rot

    from rethink_case import sources

    to_k = Pos(-WIDTH / 2, 0, 2.1) * Rot(X=90)  # Fusion exports Y up; x from the plate's left edge
    found = {}
    if (file := sources.FUSION_DIR / "T420.step").exists():
        found["keyboard"], found["keepout"] = (to_k * sources.read_step(file)[0].shape).solids()
    if (file := sources.FUSION_DIR / "ReThink_T420.step").exists():
        case = next(i.shape for i in sources.read_step(file) if i.path[-1] == "COMPOUND")
        found["case"] = Compound((to_k * case).solids())
    return found


# %% Preview: the keyboard, its pocket (see-through) and the datum where the adapter board plugs in
if __name__ == "__main__":
    from ocp_vscode import show

    kb = t420()
    body, pocket = kb.body(), kb.keepout()
    show(body, pocket, kb.datums["mezzanine"], names=["T420", "pocket", "mezzanine"], alphas=[1, 0.25, 1])

# %% Compare with the prototype, overlapping: what only ours has (red, orange), what only the prototype has (blue)
if __name__ == "__main__":
    from build123d import Align, Box, Compound, Pos

    from rethink_case.checks import differences
    from rethink_case.clearance import Clearance

    SHOW_CASE = True  # the prototype's case too (a ghost): its lips against our fit gauge (Fit gauge cell)
    WITH_GAPS = False  # False: our pocket without its gaps, so only the shapes differ (the prototype's keepout
    # has gaps here and there only); True: as the case gets it (then a thin skin of gaps is "only ours")

    proto = prototype()
    rows = [(body, "T420", "gray", 0.4)]
    if "keyboard" in proto:
        ours, theirs = differences(body, proto["keyboard"])
        rows += [(proto["keyboard"], "prototype: keyboard", "lightblue", 0.2)]
        rows += [(Compound(ours), "keyboard: only ours", "red", 1)] if ours else []
        rows += [(Compound(theirs), "keyboard: only the prototype's", "blue", 1)] if theirs else []
        # the prototype's keepout ends at the keys' top: ours is open above them, so compare up to there
        low = Pos(0, 0, -20) * Box(400, 400, 27.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
        compared = pocket if WITH_GAPS else kb.keepout(Clearance(0, 0, 0))
        ours, theirs = differences(compared & low, proto["keepout"])
        rows += [(Compound(ours), "pocket: only ours", "orange", 0.8)] if ours else []
        rows += [(Compound(theirs), "pocket: only the prototype's", "dodgerblue", 0.8)] if theirs else []
        for name, pieces in (("only ours", ours), ("only the prototype's", theirs)):
            print(f"pocket, {name}:")
            for s in pieces[:12]:
                b = s.bounding_box()
                print(f"  {s.volume:8.1f} mm3  x {b.min.X:7.2f}..{b.max.X:7.2f}  y {b.min.Y:7.2f}..{b.max.Y:7.2f}  z {b.min.Z:5.2f}..{b.max.Z:5.2f}")
    if SHOW_CASE and "case" in proto:
        rows += [(proto["case"], "prototype: case", "lightgray", 0.15)]
    objs, names, colors, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(colors), alphas=list(alphas))

# %% Check: size, the pocket, the printer
if __name__ == "__main__":
    from rethink_case.checks import H2D, fits, problems

    bb = body.bounding_box()
    print(f"keyboard {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, volume {body.volume:.0f}")
    print(f"pocket valid {pocket.is_valid}, problems {problems(pocket)}, {len(pocket.faces())} faces")
    print(f"the way out: in the pocket all the way: {(kb.placed() - pocket).volume < 1e-6}")

# %% Fit gauge: export into 3D-models/tests/T420 (STEP and 3MF: test geometry), print flat as it lies
if __name__ == "__main__":
    from cad_tools import export

    from rethink_case import TESTS

    EXPORT = True  # True: export on every run (a file changes only when the geometry did)
    gauge = kb.fit_gauge()
    print(f"fit gauge: {gauge.bounding_box().size}, {gauge.volume / 1000:.1f} cm3, fits the {H2D.name}: {fits(gauge, Pos(), H2D)}")
    rows = [(gauge, "fit gauge", 1), (body, "T420", 0.3)]
    if SHOW_CASE and "case" in proto:
        rows += [(proto["case"], "prototype: case", 0.15)]
    objs, names, alphas = zip(*rows)
    rows += [(screw, f"screw {k}", 1) for k, screw in enumerate(kb.screws(), 1)]
    objs, names, alphas = zip(*rows)
    show(*objs, names=list(names), alphas=list(alphas))
    if EXPORT:
        export(gauge, TESTS / "T420" / "T420_fit_gauge", formats=("step", "3mf"))

# %% The way in: the keyboard at each stage over the fit gauge, and (ANIMATE) as a movie in the viewer
if __name__ == "__main__":
    import math

    from build123d import Compound, Part, Vector
    from ocp_vscode import Animation

    ANIMATE = True  # False: the stages only
    APPROACH = 30.0  # mm in its own plane: where it starts, tilted, before it's pushed in

    a = math.radians(TILT)
    out = Vector(0, -APPROACH * math.cos(a), APPROACH * math.sin(a))  # forward and up, in its own plane
    deepest = kb.placed()  # pushed back, the front up
    stages = [
        (Pos(out) * deepest, f"1: tilted {TILT:g}°, {APPROACH:g} mm out", "lightblue", 0.3),
        (deepest, "2: pushed in as deep as it goes: the slot onto the tongue, the rear strip under the lip", "deepskyblue", 0.4),
        (kb.placed(T420.removal[:1]), "3: dropped flat", "royalblue", 0.5),
        (body, f"4: slid {BACK:g} forward, the tabs under the front lip; screwed", "gray", 1),
    ]
    screws = kb.screws()
    rows = [(gauge, "fit gauge", "khaki", 1), *stages, *((s, f"screw {k}", "black", 1) for k, s in enumerate(screws, 1))]
    objs, names, colors, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(colors), alphas=list(alphas))

    if ANIMATE:
        axis = Vector(0, PIVOT[0] - BACK, PIVOT[1])  # the turn's axis, on the keyboard where it sits

        def place(theta, shift):
            """The viewer turns an object about its origin, then moves it: turned theta about the axis
            instead, then shifted, is the same turn and a move by shift + axis - turned(axis)."""
            r = math.radians(theta)
            turned = (axis.Y * math.cos(r) - axis.Z * math.sin(r), axis.Y * math.sin(r) + axis.Z * math.cos(r))
            return [0.0, shift.Y + axis.Y - turned[0], shift.Z + axis.Z - turned[1]]

        back = Vector(0, BACK, 0)
        keys = [  # time, angle (front up: negative about +X), shift
            (0.0, -TILT, back + out + Vector(0, 0, 25)),  # held over it
            (1.5, -TILT, back + out),  # lowered
            (3.0, -TILT, back),  # pushed in as deep as it goes
            *((3.0 + f, -TILT * (1 - f), back) for f in (0.25, 0.5, 0.75)),  # dropped: on the arc
            (4.0, 0.0, back),
            (5.0, 0.0, Vector()),  # slid forward
            (6.0, 0.0, Vector()),  # screwed
        ]
        parts = [Part(gauge.wrapped, label="fit gauge", color="khaki"), Part(body.wrapped, label="keyboard", color="royalblue")]
        parts += [Part(s.wrapped, label=f"screw {k}", color="black") for k, s in enumerate(screws, 1)]
        show(Compound(label="way in", children=parts))
        movie = Animation()
        path = {name: next(p for p in movie.paths if p.endswith("/" + name)) for name in ("keyboard", "screw 1", "screw 2")}
        times = [t for t, _, _ in keys]
        movie.add_track(path["keyboard"], "t", times, [place(theta, shift) for _, theta, shift in keys])
        movie.add_track(path["keyboard"], "rx", times, [theta for _, theta, _ in keys])
        for k in (1, 2):
            movie.add_track(path[f"screw {k}"], "tz", [0, 5, 6], [-12, -12, 0])
        movie.animate(speed=1)
