"""ThinkPad E580 keyboard, a STAND-IN until it's measured (Dec 25, 2026; user: "for now lets use e480 shape with added numpad"): the
E480's (keyboards/e480_keyboard.py) pulled longer by NUMPAD. Everything right of STRETCH (the last tab, the right edge with its
corners, side notch and hook) moves right; what reaches across it (the plate, the ledge, the keys) gets longer. So the part right
of the arrows' keys is the numpad's. In the keyboard frame K (x from the middle of this plate, so the E480's things are at SHIFT).

To measure (what the E580's own file needs; the E480's list: reference/ReThink_E480.txt):
    the plate      its width in all, its front edge under the numpad (user, Dec 25: right of the arrows it steps back, nearer the main part's
                   than the arrows'; here as far forward as theirs, so the seam gets more palm rest than this one has), its corners
    tabs, ledge    their places on the longer front edge (here none is added under the numpad)
    side notches   from the rear, both sides
    underneath     hook holes (more under the numpad?), the cables: where the 40-pin's leaves, from the left edge
    screws         the pointing stick buttons' (as the E480's?), any under the numpad

Cells: Setup → The keyboard → Preview.
"""

# %% Setup
import sys
from dataclasses import fields, is_dataclass, replace
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from rethink_case.keyboard import Holed, Keyboard  # noqa: E402
from rethink_case.keyboards import e480_keyboard as small  # noqa: E402

# %% The keyboard
NUMPAD = 70.0  # TO MEASURE. A guess: four keys a little narrower than the others' 19 and a gap; the laptop is 369 wide
SHIFT = -NUMPAD / 2  # K's x = 0 is this plate's middle: what is at x on the E480 is at x + SHIFT here
STRETCH = 265.0 - small.WIDTH / 2  # x on the E480: between its hook hole 1 (258 from the left) and its last tab (269.5)
WIDTH = small.WIDTH + NUMPAD


def _x(x: float) -> float:
    return round(x + SHIFT + (NUMPAD if x > STRETCH else 0.0), 6)


def _longer(block):
    """A block of the E480's here: each of its points moved as the module docstring says."""
    block = replace(block, points=tuple((_x(x), y) for x, y in block.points))
    return replace(block, holes=tuple((_x(x), y, d) for x, y, d in block.holes)) if isinstance(block, Holed) else block


def _spec():
    e480, found = small.E480, {}
    for f in fields(e480):
        value = getattr(e480, f.name)
        if isinstance(value, tuple) and value and all(is_dataclass(b) and hasattr(b, "points") for b in value):
            found[f.name] = tuple(_longer(b) for b in value)
    if left := [f.name for f in fields(e480) if f.name in ("blocks", "flex", "extras", "room", "notches", "fills", "trims") and f.name not in found]:
        raise ValueError(f"not moved: {left}")
    return replace(e480, name="ThinkPad E580 (stand-in)", inserts=tuple((_x(x), y, z) for x, y, z in e480.inserts),
                   source="the E480's, NUMPAD wider: TO MEASURE", **found)  # fmt: skip


E580 = _spec()
HOOK_HOLES = {n: (_x(x), y) for n, (x, y) in small.HOOK_HOLES.items()}


@lru_cache
def e580() -> Keyboard:
    return Keyboard(E580)


# %% Preview
# Preview: the keyboard and its pocket (see-through)
if __name__ == "__main__":
    from ocp_vscode import show

    kb = e580()
    show(kb.body(), kb.keepout(), names=["E580 (stand-in)", "pocket"], alphas=[1, 0.25])
    print(f"{WIDTH:.1f} wide, {NUMPAD:.1f} of it the numpad (TO MEASURE)")
