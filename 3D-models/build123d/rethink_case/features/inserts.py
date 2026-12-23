"""Heat-set inserts in the case (the E480's two under its TrackPoint buttons, Dec 21, 2026): a coupon to choose the
hole, before the inserts go into a gauge or a case.

The user's inserts: M2, D 3.5 over the knurls, d 3.0 the smooth guide, L 3 and 4 (parts/screws.py: M2_INSERT_3,
M2_INSERT_4). In the E480's case each sits in a boss Ø5.3 standing 0.6 over the case round it (the recess under the
island is Ø5.6, 0.6 deep), flush with the boss's top: the coupon has the same bosses.

coupon()  a block, one row per insert length, one column per hole diameter (HOLES): each hole in a boss as the case's,
          as deep as the insert (user, Dec 22: 3 and 4: it stops flush with the boss's top). Engraved: the diameters along the front, the length at each row's left
          ("3", "4"). Printed as it lies (the holes upright, as in the case printed on its bottom).

spacing_bar()  a bar with two such bosses SPACING apart, as the E480's screws (user, Dec 22): with the inserts in, held
          under the TrackPoint buttons' island, its top against the island's underside, both screws should start by hand
          and pull the island down flat. SPACING_INSERT: its inserts; its hole the coupon's best first.

What to look at: the guide goes into the hole by hand and stands upright; pressed in with the iron, the insert ends
flush and square, the boss doesn't split or bulge (it has 0.9 of wall round a 3.5 insert at the top), the plastic
pushed up round it; an M2 screw holds (by hand, some torque). Then `hole` in parts/screws.py (M2_INSERT_3, M2_INSERT_4).

Cells: Setup → The coupon → The spacing bar → Preview → Export. The last two run only when you run THIS file.
"""

# %% Setup
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from dataclasses import replace  # noqa: E402

from build123d import Align, Box, Cylinder, Part, Pos, Text, extrude  # noqa: E402

from rethink_case.parts.screws import M2_INSERT_3, M2_INSERT_4, HeatSetInsert  # noqa: E402

# %% The coupon
HOLES = (3.0, 3.1, 3.2, 3.3, 3.4)  # mm, as modeled
BOSS = (5.3, 0.6)  # the case's boss round each insert: Ø, how far it stands over the case round it
PITCH = (10.0, 11.0)  # between the holes: along x (the diameters), along y (the lengths)
FLOOR = 1.2  # under the deepest hole
LABELS = (7.0, 6.0)  # the band for the row labels at the left, for the column labels at the front
MARK = (3.0, 0.4)  # font size, groove depth
BOTTOM = (Align.MIN, Align.MIN, Align.MIN)


def coupon(inserts: tuple[HeatSetInsert, ...] = (M2_INSERT_3, M2_INSERT_4), holes=HOLES) -> Part:
    """The coupon (see the module docstring): its underside at z = 0, the bosses' tops at the block's top + BOSS[1]."""
    (d, stub), (px, py), (lx, ly) = BOSS, PITCH, LABELS
    height = max(i.depth for i in inserts) - stub + FLOOR  # the block under the bosses
    w, h = lx + len(holes) * px, ly + len(inserts) * py
    block = Box(w, h, height, align=BOTTOM)
    marks = []
    for row, insert in enumerate(inserts):
        y = ly + (row + 0.5) * py
        marks.append(Pos(lx / 2, y, height) * Text(f"{insert.length:g}", MARK[0], align=(Align.CENTER, Align.CENTER)))
        for col, hole in enumerate(holes):
            x = lx + (col + 0.5) * px
            block = block + Pos(x, y, height) * Cylinder(d / 2, stub, align=(Align.CENTER, Align.CENTER, Align.MIN))
            block = block - Pos(x, y, height + stub) * replace(insert, hole=hole).negative(above=1.0)
    for col, hole in enumerate(holes):
        marks.append(Pos(lx + (col + 0.5) * px, ly / 2, height) * Text(f"{hole:.1f}", MARK[0], align=(Align.CENTER, Align.CENTER)))
    for mark in marks:
        block = block - extrude(mark, amount=-MARK[1])
    return Part(block.clean().wrapped)


# %% The spacing bar
SPACING = 82.0  # between the E480's two screws (keyboards/e480_keyboard.py: SCREWS)
SPACING_INSERT = M2_INSERT_4  # both ends; the hole as in parts/screws.py: set it there once the coupon says which
BAR = (94.0, 12.0)  # long, deep: inside the island (100 x 17), its underside flat round the bosses


def spacing_bar(insert: HeatSetInsert = SPACING_INSERT, spacing: float = SPACING) -> Part:
    """The bar (see the module docstring): its underside at z = 0, its middle at the origin, the bosses BOSS[1] over it."""
    d, stub = BOSS
    height, up = insert.depth - stub + FLOOR, (Align.CENTER, Align.CENTER, Align.MIN)
    bar = Box(*BAR, height, align=up)
    for x in (-spacing / 2, spacing / 2):
        bar = bar + Pos(x, 0, height) * Cylinder(d / 2, stub, align=up) - Pos(x, 0, height + stub) * insert.negative(above=1.0)
    mark = Pos(0, 0, height) * Text(f"{spacing:g}  M2x{insert.length:g}  {insert.hole:g}", MARK[0], align=(Align.CENTER, Align.CENTER))
    return Part((bar - extrude(mark, amount=-MARK[1])).clean().wrapped)


# %% Preview
# Preview: the coupon and the spacing bar
if __name__ == "__main__":
    from ocp_vscode import show

    part = coupon()
    bb = part.bounding_box()
    print(f"insert coupon: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.2f}, {part.volume / 1000:.1f} cm3, valid {part.is_valid}")
    bar = spacing_bar()
    bb = bar.bounding_box()
    print(f"spacing bar: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.2f}, {bar.volume / 1000:.1f} cm3, valid {bar.is_valid}")
    show(part, Pos(part.bounding_box().center().X, -15, 0) * bar, names=["insert coupon", "spacing bar"])

# %% Export
# Export into 3D-models/tests/E480 (STEP and 3MF): print as it lies
if __name__ == "__main__":
    from cad_tools import export

    from rethink_case import TESTS

    print(export(part, TESTS / "E480" / "E480_insert_coupon", formats=("step", "3mf")))
    print(export(bar, TESTS / "E480" / "E480_insert_spacing_bar", formats=("step", "3mf")))
