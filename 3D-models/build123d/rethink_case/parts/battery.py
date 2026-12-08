"""Batteries: a pouch cell is a box. Framework's battery is measured from their STEP file.

Battery frame:
    origin  the middle of the bottom face (the face that lies on the floor or in a tray)
    Z       up, through the thickness
    X       along the length: the cable leaves at the +X end
Datum "cable": on the +X end, `cable_y` from the middle, half way up; its Z points along +X.

The keepout leaves `swell` above the cell: pouch cells grow over their life. About 10 % of the
thickness is a common allowance (0.6 for a 6.5 mm cell).
"""

from dataclasses import dataclass
from functools import lru_cache

from build123d import Align, Box, Location, Part, Plane, Pos

from rethink_case import sources

BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)


@dataclass(frozen=True)
class Battery:
    name: str
    length: float  # along X
    width: float  # along Y
    thickness: float  # along Z
    cable_y: float = 0.0  # where on the +X end the cable leaves, from the middle (TO CONFIRM per cell)
    swell: float = 0.6  # room above the cell for it to grow (mm)

    def body(self) -> Part:
        return Box(self.length, self.width, self.thickness, align=BOTTOM)

    def keepout(self, gap: float = 0.3) -> Part:
        """The cell grown by gap all round, and by swell on top."""
        return Pos(0, 0, -gap) * Box(self.length + 2 * gap, self.width + 2 * gap, self.thickness + self.swell + 2 * gap, align=BOTTOM)

    @property
    def datums(self) -> dict[str, Location]:
        return {"cable": Plane((self.length / 2, self.cable_y, self.thickness / 2), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location}


POUCH_503450 = Battery("503450 pouch cell (1000 mAh, the README's known good cell)", 50.0, 34.0, 5.0)


@lru_cache
def framework_battery() -> Battery:
    """Framework's battery: the size of the module in their STEP file (78.4 x 21.2 x 6.5).
    Where its cable leaves isn't in the file: cable_y = 0 until it's measured."""
    module = max(sources.battery(), key=lambda i: i.shape.volume)  # the module itself, not its parts
    size = module.shape.bounding_box().size
    thickness, width, length = sorted((size.X, size.Y, size.Z))
    return Battery("Framework battery", round(length, 2), round(width, 2), round(thickness, 2))
