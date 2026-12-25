"""The E580 case, a proposal (Dec 25, 2026): the E480's (cases/e480_case.py: the same boards, bars, hooks and rooms, left of the
numpad) round a stand-in keyboard, the E480's with a numpad (keyboards/e580_keyboard.py: TO MEASURE), in two pieces.

    main piece     everything: the electronics, the bars and panels, the left folding leg, five of the eight strips
    numpad piece   nothing in it but the right folding leg, three strips and the ledge under the keyboard
    the seam       (SEAM, split.py) at x 111, right of all the electronics, under the numpad's left keys, through nothing: two long L
                   SnapShroom dowels where the faces show (rear strip, palm rest), nine chevron teeth between them and one in front, a
                   bow tie on each of the nine under the keyboard that carry the pull, a shelf under the teeth that hides them from
                   below, a shadow line all round that no light passes (user, Dec 25). The keyboard's own plate lies across it

Why one seam, not one at each side (user, Dec 25: "a middle section and side pieces"): the keyboard's cable leaves 39.5 from its left edge,
so the adapter board, its cover and its cables' room are in the left 85: a seam there would go through them, and the numpad side has
nothing in it. One joint is stiffer and shows less, and both pieces fit the printer. SEAMS takes more than one if the real keyboard needs it.

Cells: Setup → The case → Preview → Pieces → The joint → Check → Export. All but the first two run only when you run THIS file.
"""

# %% Setup
import sys
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from rethink_case.case import Case  # noqa: E402
from rethink_case.cases import e480_case as small  # noqa: E402
from rethink_case.keyboards.e580_keyboard import HOOK_HOLES, SHIFT, WIDTH, e580  # noqa: E402
from rethink_case.legs import FOLDING_LEG, STRIP, Legs  # noqa: E402
from rethink_case.split import LEAN, Seam, Split, Tooth, chevron  # noqa: E402

# %% The case
_L, _R = SHIFT, -SHIFT  # the E480's x + _L on the left, its right end's + _R
LEGS = Legs(STRIP, FOLDING_LEG, front=(-119.0 + _L, _L, 70.0, 119.0 + _R), rear=((-119.0 + _L, 14.0), (119.0 + _R, 14.0), (-140.85 + _L, -65.0, 90.0), (140.85 + _R, -65.0, 90.0)),
            folding=((-137.2 + _L, small.LEG_AXIS), (137.2 + _R, small.LEG_AXIS)))  # the E480's at both ends; a front strip more on the
# main piece, left of the joint (its dowel's socket from x 100): it stands by itself while it's put together  # fmt: skip
MODEL = small.Model("ThinkPad E580 case (stand-in)", e580, WIDTH, HOOK_HOLES, LEGS, replace(small.LOGO_BOTTOM, x=small.LOGO_BOTTOM.x + _L), _L)
SEAM = Seam(
    x=111.0,  # the main piece 296.8 wide with its teeth: inside what both nozzles reach (300), with the PLA under the supports
    dowels=(("dowel", 13.5, -2.4), ("dowel", -128.4, -2.53)),  # y, z: the front one 1.29 under the palm rest (user, Dec 25: 1.2 at least), a layer
    # over the notch for the lip, its walls clear of the slot for the plate's front edge (y -122.75)
    # nine under the keyboard, the rear one's end 5 from the rear dowel (its key clear of the lip over the plate), the front one's
    # 2 from the front dowel's socket; one in front of that dowel: the palm rest's edge level
    teeth=(*chevron(-119.8, 0.2, middle=14.0, n=9), Tooth(1, -145.0, -138.0, (-LEAN, -LEAN), top=None, key=False)),
    no_lip=((-133.2, -122.8, 1),),  # over the front dowel's socket: the palm rest is too low there; the lip under it closes the line
)
SEAMS = (SEAM,)
COUPON = (-39.45, 23.0)  # y: the rear dowel, three teeth with their keys, the shadow line round the rear: the joint to print first
PIECES = ("main", "numpad")


@lru_cache
def e580_case() -> Case:
    """The case in one piece: too long for the printer (363.5)."""
    return Case(small.case_spec(MODEL))


@lru_cache
def e580_split() -> Split:
    return Split(e580_case(), SEAMS)


# %% Preview
# Preview: the two pieces in their places, the dowels and keys, the keyboard (see-through), the legs open
if __name__ == "__main__":
    from ocp_vscode import show

    case, split = e580_case(), e580_split()
    rows = [(p, f"{n} piece", c, 1) for p, n, c in zip(split.pieces, PIECES, ("khaki", "steelblue"))]
    rows += [(p, n, "orange", 1) for n, p in split.loose().items()]
    rows += [(p, n, "sandybrown", 1) for n, p in case.bars.items()] + [(p, n, "dimgray", 1) for n, p in case.strips().items()]
    rows += [(leg, n, "sandybrown", 1) for n, (leg, _) in case.folding_legs(open=True).items()] + [(case.keyboard.body(), "keyboard (stand-in)", "black", 0.3)]
    show(*(r[0] for r in rows), names=[r[1] for r in rows], colors=[r[2] for r in rows], alphas=[r[3] for r in rows])

# %% Pieces
# Pieces: pulled 40 apart, the dowels and keys between them, lifted
if __name__ == "__main__":
    from build123d import Pos
    from ocp_vscode import show

    split = e580_split()
    main, numpad = split.pieces
    rows = [(main, "main piece", "khaki"), (Pos(80, 0, 0) * numpad, "numpad piece", "steelblue")]
    rows += [(Pos(40, 0, 12 if "key" in n else 0) * p, n, "orange") for n, p in split.loose().items()]
    show(*(r[0] for r in rows), names=[r[1] for r in rows], colors=[r[2] for r in rows])

# %% The joint
# The joint: the coupon as it prints, both sides, their supports, one of each loose part beside it
if __name__ == "__main__":
    from build123d import Pos
    from ocp_vscode import show

    split = e580_split()
    coupon, loose = split.coupon(SEAM, *COUPON), split.loose_printed()
    parts = [*coupon.values(), *(Pos(45 + 16 * k, 0, 0) * p for k, (p, _) in enumerate(loose.values()))]
    show(*parts, names=[*coupon, *loose], alphas=[0.4 if n == "supports" else 1 for n in (*coupon, *loose)])

# %% Check
# Check: each piece valid, one solid, inside the printer; the joint in solid case; the case as the E480's
if __name__ == "__main__":
    from rethink_case import bench

    print("split:", e580_split().problems() or "nothing wrong")
    for name, piece in zip(PIECES, e580_split().pieces):
        size = piece.bounding_box().size
        print(f"{name} piece: {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f}, {piece.volume / 1000:.0f} cm3")
    bench.check(e580_case())

# %% Export
# Export the joint's coupon, a dowel and a key into 3D-models/tests/E580. The pieces only when the keyboard is measured (EXPORT_PIECES)
if __name__ == "__main__":
    from build123d import Compound, Pos
    from cad_tools import export

    from rethink_case import RELEASE, TESTS
    from rethink_case.printing import slicer_parts

    EXPORT, EXPORT_PIECES = True, False  # the stand-in keyboard's: don't print them
    split = e580_split()
    if EXPORT:
        loose = split.loose_printed()
        parts = split.coupon(SEAM, *COUPON)
        parts |= {name: Pos(x, -18, 0) * loose["dowel"][0] for name, x in (("dowel", 46), ("dowel, spare", 60))}
        parts |= {name: Pos(x, y, 0) * loose["key"][0] for name, x, y in (("key 1", 46, 4), ("key 2", 62, 4), ("key 3", 46, 16), ("key, spare", 62, 16))}
        for name, part in parts.items():
            part.label = name
        types = slicer_parts(split.case)
        kinds = {name: types["supports" if name == "supports" else "case"] for name in parts}
        export(Compound(label="E580 joint coupon", children=list(parts.values())), TESTS / "E580" / "E580_joint_coupon_3", formats=("step", "3mf"), parts=kinds)
    if EXPORT_PIECES:
        for k, name in enumerate(PIECES):
            export(split.printed(k, f"E580 {name} piece"), RELEASE / "E580" / f"E580_{name}", formats=("step", "3mf"), parts=slicer_parts(split.case))
        for name, (part, n) in split.loose_printed().items():
            export(part, RELEASE / "E580" / f"E580_{name}_x{n}", formats=("step", "3mf"))
