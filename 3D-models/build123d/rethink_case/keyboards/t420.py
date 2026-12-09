"""ThinkPad T420 keyboard (also T410, T510, T520, W510, W520, X220: same mezzanine family, sizes TO CHECK).

The numbers are the Fusion prototype's model of it (reference/rethink/T420.step, which the user measured),
put into the keyboard frame K (keyboard.py): x from the plate's left edge here, moved to the middle below.
TO CHECK on the real keyboard with the fit gauge.

    plate       287.7 wide; its front part 2.3 thick (rim and tabs), 5 tabs on the front edge (8 wide,
                1.3 deep, 45-degree corners) that slide under the case's lip
    rear strip  the plate's last 28 mm: underside 2.1 higher, rim 3.6 high, a tab on the rear edge
    keys        up to 7.1, 1 mm in from the plate's edges; the top bar at the rear. Over the rim the case
                stays open (the prototype's pocket): a lip only over the tabs
    underneath  the TrackPoint (30.7 x 32.2, 3 deep), its cable, two posts (4.5) for M2 screws from below
    way out     back 1.5 mm (the tabs come out from under the lip), then up

Cells: Setup → The keyboard → Preview → Check → Fit gauge. The last three run only when you run THIS file.
"""

# %% Setup
import sys
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from rethink_case.keyboard import Keyboard, KeyboardSpec, Post, Prism, box  # noqa: E402
from rethink_case.moves import Slide  # noqa: E402

# %% The keyboard
WIDTH = 287.7  # the plate, left edge to right edge


def _x(points):  # x from the left edge -> x from the middle
    return tuple((x - WIDTH / 2, y) for x, y in points)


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
KEYS = _x((  # the keys, 1 mm in from the edges, and the top bar at the rear (x 18..164.7, to y 0.75)
    (1, -3), (18, -3), (18, 0.75), (164.7, 0.75), (164.7, -3), (286.7, -3), (286.7, -130.6), (234.5, -130.6),
    (234.5, -123.6), (167, -123.6), (167, -145), (92, -145), (92, -123.6), (1, -123.6),
))  # fmt: skip
RIM_ROOM = _x((  # over the plate's rim the case stays open, as in the prototype (no lip next to the keycaps):
    # the plate's outline without its tabs, from y -3 (the case covers the rear strip's last 3 mm), and the top bar
    (0, -3), (18, -3), (18, 0.75), (164.7, 0.75), (164.7, -3), (287.7, -3), (287.7, -131.6), (233.5, -131.6),
    (233.5, -124.6), (167, -124.6), (167, -145), (92, -145), (92, -124.6), (0, -124.6),
))  # fmt: skip
POSTS = ((165.7 - WIDTH / 2, -76.3), (135.0 - WIDTH / 2, -139.7))

T420 = KeyboardSpec(
    name="ThinkPad T420",
    blocks=(
        Prism("plate", PLATE, 0.0, 2.3),
        Prism("rear strip", REAR, 2.1, 3.6),
        Prism("keys", KEYS, 2.3, 7.1),
        box("TrackPoint", 112.5 - WIDTH / 2, -107.8, 143.2 - WIDTH / 2, -75.6, -3.0, 0.0),
        box("TrackPoint cable", 161.93 - WIDTH / 2, -105.17, 164.47 - WIDTH / 2, -92.42, -3.0, 0.0),
        *(Post(f"post {k}", x, y, 4.5, -3.0, 0.0) for k, (x, y) in enumerate(POSTS, 1)),
    ),
    plate_top=2.3,
    extras=(Prism("open over the rim", RIM_ROOM, 2.3, 7.1),),
    screws=POSTS,
    removal=(Slide((0, 1.5, 0)), Slide((0, 0, 15))),
    source="Fusion prototype's T420 model (measured by the user), Dec 2026: TO CHECK with the fit gauge",
)


@lru_cache
def t420() -> Keyboard:
    return Keyboard(T420)


# %% Preview: the keyboard, its pocket (see-through), and the prototype's model of it (ghost)
if __name__ == "__main__":
    from build123d import Pos, Rot
    from ocp_vscode import show

    from rethink_case import sources

    SHOW_PROTOTYPE = True  # the Fusion model, moved into K: should match the keyboard

    kb = t420()
    body, pocket = kb.body(), kb.keepout()
    rows = [(body, "T420", 1), (pocket, "pocket", 0.25)]
    if SHOW_PROTOTYPE and (sources.FUSION_DIR / "T420.step").exists():
        model = Pos(-WIDTH / 2, 0, 2.1) * Rot(X=90) * sources.read_step(sources.FUSION_DIR / "T420.step")[0].shape
        rows += [(model.solids()[0], "prototype: keyboard", 0.2), (model.solids()[1], "prototype: pocket", 0.1)]
    objs, names, alphas = zip(*rows)
    show(*objs, names=list(names), alphas=list(alphas))

# %% Check: size, how the pocket compares with the prototype's, and the printer
if __name__ == "__main__":
    from rethink_case.checks import H2D, fits, problems

    bb = body.bounding_box()
    print(f"keyboard {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, volume {body.volume:.0f}")
    print(f"pocket valid {pocket.is_valid}, problems {problems(pocket)}, {len(pocket.faces())} faces")
    if SHOW_PROTOTYPE and (sources.FUSION_DIR / "T420.step").exists():
        proto = model.solids()[0]
        print(f"prototype's keyboard volume {proto.volume:.0f}: differs by {(body - proto).volume:.0f} + {(proto - body).volume:.0f}")

# %% Fit gauge: export into 3D-models/ReThink_case (STEP and 3MF), print flat as it lies
if __name__ == "__main__":
    from cad_tools import export

    EXPORT = True  # True: export on every run (a file changes only when the geometry did)
    gauge = kb.fit_gauge()
    print(f"fit gauge: {gauge.bounding_box().size}, {gauge.volume / 1000:.1f} cm3, fits the {H2D.name}: {fits(gauge, Pos(), H2D)}")
    show(gauge, body, names=["fit gauge", "T420"], alphas=[1, 0.3])
    if EXPORT:
        export(gauge, LIB.parent / "ReThink_case" / "T420_fit_gauge", formats=("step", "3mf"))
