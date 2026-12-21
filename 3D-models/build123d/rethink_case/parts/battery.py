"""Batteries: a pouch cell is a box. Framework's battery is measured from their STEP file.

Battery frame:
    origin  the middle of the bottom face (the face that lies on the floor or in a tray)
    Z       up, through the thickness
    X       along the length: the cable is at the +X end
    Y       across: the cable leaves near the +X end's -Y corner (user's sketch, Dec 9), on the +X end
            itself near its +Y corner, or on the +Y side near the +X end (`cable_out`)
Datum "cable": `cable_z` up, `cable_from_corner` in from the corner; its Z points the way the cable leaves.
    cable_out "front"  on the -Y side, near the +X end (the 503450; the Fusion prototype's): with +X towards the
                       Control Board and -Y the case's front, it leaves at the front corner next to the board
    cable_out "end"    on the +X end, near the +Y side (Framework's till Dec 18: it leaves at the rear corner
                       straight towards the board)
    cable_out "rear"   on the +Y side, near the +X end (Framework's: user, Dec 18): it leaves towards the case's
                       rear, then turns towards the board; its cable short

The keepout: the cell, `margin` all round (cells aren't made exact; `across` instead along Y: a snug fit at the
sides), `swell` on top (pouch cells grow over their life; about 10 % of the thickness is a common allowance), then
the PARTS gaps (clearance.py). A case can set all the room over the cell at once instead (`headroom`: margin, swell
and gap together). A pouch cell's folded seal can stick out at the corners of the end without the cable (`ears`:
the 503450's, user Dec 20): `corners()` gives their room, outside the keepout's box.

Cells: Setup → Batteries → Preview. The last one runs only when you run THIS file.
"""

# %% Setup
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Align, Box, Location, Part, Plane, Pos  # noqa: E402

from rethink_case import sources  # noqa: E402
from rethink_case.clearance import PARTS, Clearance  # noqa: E402

BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)


# %% Batteries
@dataclass(frozen=True)
class Battery:
    name: str
    length: float  # along X
    width: float  # along Y
    thickness: float  # along Z
    cable_from_corner: float = 2.0  # how far in from the corner the cable leaves (about: TO MEASURE)
    cable_out: str = "front"  # "front": the -Y side near the +X end; "end": the +X end near the +Y side; "rear": the +Y side near the +X end
    cable_z: float | None = None  # how high it leaves; None: half way up
    margin: float = 0.3  # room all round for a cell a little bigger than its nominal size
    swell: float = 0.6  # room above the cell for it to grow (user: fine for now)
    headroom: float | None = None  # all the room over the cell (margin, swell, gap): None, their sum
    across: float | None = None  # the margin along Y (the sides): None, margin
    ears: tuple[float, float] | None = None  # the folded seal's spikes at the -X end's corners: how far past the end,
    # how far along it from each corner (None: none)

    def body(self) -> Part:
        return Box(self.length, self.width, self.thickness, align=BOTTOM)

    def shape(self) -> Part:
        """The cell, as Board.shape(): for the viewer and for checks."""
        return self.body()

    def keepout(self, clearance: Clearance = PARTS, up=(0, 0, 1)) -> Part:
        """The room the cell needs: margin all round, swell on top, the gaps for the printer's `up`
        (in the battery frame; the default: lying flat in the printer). Its bottom is the floor."""
        g, m = clearance.gaps(up), self.margin
        a = m if self.across is None else self.across
        x0, x1 = -self.length / 2 - m - g.x0, self.length / 2 + m + g.x1
        y0, y1 = -self.width / 2 - a - g.y0, self.width / 2 + a + g.y1
        z0, z1 = -g.z0, self.thickness + (m + self.swell + g.z1 if self.headroom is None else self.headroom)
        return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=BOTTOM)

    def corners(self, clearance: Clearance = PARTS, up=(0, 0, 1)) -> list[Part]:
        """The room for the ears (the folded seal's spikes at the -X end's corners), as the keepout's: past its -X end
        by the ears' reach, along it from each side by their length and the margin, as high (in the battery frame)."""
        if not self.ears:
            return []
        k = self.keepout(clearance, up).bounding_box()
        reach, length = self.ears
        w = length + self.margin
        x0, x1 = k.min.X - reach, k.min.X + 0.1  # 0.1 into the keepout: one room
        return [Pos((x0 + x1) / 2, y, k.min.Z) * Box(x1 - x0, w, k.size.Z, align=BOTTOM) for y in (k.min.Y + w / 2, k.max.Y - w / 2)]

    @property
    def datums(self) -> dict[str, Location]:
        z, a = self.thickness / 2 if self.cable_z is None else self.cable_z, self.cable_from_corner
        if self.cable_out == "end":
            return {"cable": Plane((self.length / 2, self.width / 2 - a, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location}
        if self.cable_out == "rear":
            return {"cable": Plane((self.length / 2 - a, self.width / 2, z), x_dir=(-1, 0, 0), z_dir=(0, 1, 0)).location}
        return {"cable": Plane((self.length / 2 - a, -self.width / 2, z), x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location}


POUCH_503450 = Battery(  # measured (user, Dec 20): 51.2 x 34 x 5.1, 52.2 long over the spikes at the end opposite
    # the BMS (the pouch's folded corners); the cable leaves at the BMS end's front corner itself
    "503450 pouch cell (1000 mAh, the README's known good cell)", 51.2, 34.0, 5.1,
    cable_from_corner=0.0,
    across=0.05,  # snug at the sides: 0.2 each side with the gap (user, Dec 20)
    ears=(1.0, 3.0),  # 1.0 past the end (52.2 - 51.2); 3.0 along it: a guess, the fold's width
)


@lru_cache
def framework_battery() -> Battery:
    """Framework's battery: the size of the module in their STEP file (78.4 x 21.2 x 6.5). Its cable isn't in
    the file: from Framework's keyboard teardown video (user, Dec 17) about 15-20 long to the PicoBlade's plug; it
    leaves the cell's rear side near the end towards the board, then turns towards the board (user, Dec 18)."""
    module = max(sources.battery(), key=lambda i: i.shape.volume)  # the module itself, not its parts
    size = module.shape.bounding_box().size
    thickness, width, length = sorted((size.X, size.Y, size.Z))
    return Battery("Framework battery", round(length, 2), round(width, 2), round(thickness, 2), cable_out="rear")


# %% Preview: both batteries side by side, their keepouts (see-through) and cable datums
if __name__ == "__main__":
    from ocp_vscode import show

    rows = []
    for k, bat in enumerate((framework_battery(), POUCH_503450)):
        at = Pos(0, k * 45, 0)
        rows += [(at * bat.body(), bat.name, 1), (at * bat.keepout(), f"{bat.name}: keepout", 0.3), (at * bat.datums["cable"], f"{bat.name}: cable", 1)]
    objs, names, alphas = zip(*rows)
    show(*objs, names=list(names), alphas=list(alphas))
