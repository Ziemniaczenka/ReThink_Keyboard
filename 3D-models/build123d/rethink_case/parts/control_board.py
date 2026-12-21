"""Framework Control Board (CB), from Framework's STEP file (sources.py downloads it).

Board frame (see board.py), as it lies in the case:
    Z  up: the side with the 4 status LEDs, the button, the battery connector and both FFC sockets
    Y  towards the case's rear: the edge with USB-C, the RGB LED and the slide switch
    X  so that, seen from above, the battery connector is on the left and USB-C on the right
       (as in the sketch of Dec 4, 2026)
Underneath: USB-C (reaching 4.3 below the board's top face), the shield, the RGB LED, the slide switch.

Datums (Z points the way the plug, finger or light goes):
    usb_c         +y  the receptacle's front, 1 mm past the board's edge
    slide_switch  +y  the knob's end (1.3 wide, 1.2 past the edge), in the file's position. It slides
                      3 mm towards USB-C, along +X (user, Dec 9)
    rgb_led       +y  side-emitting: its lens looks to the rear (the recess in the model)
    led_1..led_4  +z  status LEDs, from the left
    button        +z  the tact switch, pressed from above
    battery       -x  the battery connector: the plug goes in from the side, from the battery (user, Dec 8)
    ffc_34, ffc_6 -y  the FFC sockets: the cables come from the front (the lock bar is at their back)

Framework's file has the big parts only. The small ones are hand-drawn extras, taken from the Fusion
prototype's clearance (its 1.55 levels, less its gap): the areas where the board has small parts.

Its keepout is one box per side (user, Dec 9: simpler geometry, the board slides 15 mm on its way in):
over the board up to the button's top, under it down to the shield's and the RGB LED's bottom. The battery
connector and the room to plug it in, the tallest, are a box of their own (Dec 11: the rest of the board can
go higher in the case, under the keyboard's rear strip). USB-C, the deepest, is a pocket of its own (user,
Dec 9): only it goes down to its bottom, and the case's floor under it is thinner (Walls.pocket_floor). The
board's ends rest on the case, outside the box under it.

Cells: Setup → The board → Preview → Check. The last two run only when you run THIS file.
"""

# %% Setup
import sys
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from rethink_case import sources  # noqa: E402
from rethink_case.parts.board import Board, BoardSpec, Extra  # noqa: E402

# %% The board
SWITCH_TRAVEL = 3.0  # mm, from the file's position towards USB-C (+X): measured by the user

# the areas with small parts (Framework's file doesn't have them), points in the board frame. Only their
# convex hull counts: the points that matter for it, from the prototype's polygons
SMALL_PARTS_TOP = ((-40.5, -10.25), (27.5, -13.75), (39.5, -13.75), (47.0, -7.25), (47.0, 7.75), (38.5, 10.75), (23.26, 10.75), (-27.5, 8.75), (-40.5, 8.75))
SMALL_PARTS_BOTTOM = ((-40.5, -5.25), (-23.5, -11.75), (-11.5, -11.75), (41.5, -5.25), (41.5, 11.75), (-35.5, 11.75), (-40.5, 5.75))
# room to plug the battery in: from the connector's face 9 mm towards the battery, a margin around it. The
# prototype's room also reached the board's front edge (the only way in there): a cable tunnel makes that unneeded
BATTERY_PLUG = ((-46.5, -2.35), (-37.5, -2.35), (-37.5, 7.65), (-46.5, 7.65))

CONTROL_BOARD = BoardSpec(
    name="Framework Control Board",
    board_label="DAISY_KB_PCBA_B_32",
    x_dir=(-1, 0, 0),  # Framework's file: Y is the board's normal, the LEDs on its -Y side
    z_dir=(0, -1, 0),
    datums={
        "usb_c": ("UB227DH", "+y"),
        "slide_switch": ("MSBR-2", "+y"),  # the switch's slider with its knob
        "rgb_led": ("4020RGB", "+y"),
        "led_{i}": ("DAISY_KB_TOP_LED", "+z"),
        "button": ("SKRPAK_TACT_SWITCH", "+z"),
        "battery": ("GWF-125186", "-x"),
        "ffc_34": ("FP243A-034", "-y"),
        "ffc_6": ("FP243A-006", "-y"),
    },
    extras=(
        Extra("small parts (top)", "top", SMALL_PARTS_TOP, 1.25),
        Extra("small parts (bottom)", "bottom", SMALL_PARTS_BOTTOM, 1.25),
        Extra("battery plug", "top", BATTERY_PLUG, 3.6, own=True),  # with the connector: one box of their own
    ),
    own=("GWF-125186",),  # the battery connector: 3.6 high, the rest of the top 2.5 (the button)
    moves={"MSBR-2": ((SWITCH_TRAVEL, 0, 0),)},
    pockets={"USB-C": "UB227DH"},
    boxes=True,  # the button (2.5) sets the top box's height, the deepest part but USB-C the bottom's
    rear_wall=True,  # no ledge over its rear edge (user, Dec 11: the case a wall behind it, not a slot)
    rear_lip=1.15,  # but lips that hold the rear edge down (user, Dec 18: something holds it at its rear, a lip in
    # the case; Dec 20, the crop printed: the band 3.0 deep all along made the board impossible to put in): 1.0 over
    # the board (its side gap 0.15), behind the parts on it
    rear_lip_ends=5.0,  # only at its two rear corners (user, Dec 20: "2 small ones at the corners", they barely hold
    # it from going up): x 39.8..44.8 and 130.1..135.1 in K
    headroom={"top": 0.2},  # the ceiling over it (the button's) 0.2 higher: 2.95 (user, Dec 15: the printed crop's
    # sagged a little onto the button at 2.75)
)


@lru_cache
def control_board() -> Board:
    """The CB in its board frame. Read once per process (the STEP file itself is cached on disk)."""
    return Board(CONTROL_BOARD, sources.control_board())


# %% Preview: the board, its keepout (see-through) and the datums
if __name__ == "__main__":
    from ocp_vscode import show

    SHOW_PROTOTYPE = False  # True: also the Fusion prototype's clearance (with its way in), for comparison

    cb = control_board()
    room = cb.keepout()
    rows = [(cb.shape(), "control board", 1), (room, "keepout", 0.3)] + [(loc, name, 1) for name, loc in cb.datums.items()]
    if SHOW_PROTOTYPE:
        items = sources.read_step(sources.FUSION_DIR / "ControlBoard_assembly.step")
        fusion = Board(CONTROL_BOARD, [i for i in items if i.path[0] == "ControlBoard"])  # for its frame
        for name in ("ControlBoard_clearance", "Controlboard_slider"):
            rows.append((fusion.from_file * next(i for i in items if i.path[0] == name).shape, f"prototype: {name}", 0.15))
    objs, names, alphas = zip(*rows)
    show(*objs, names=list(names), alphas=list(alphas))

# %% Check: every component inside the keepout, the regions it was made of
if __name__ == "__main__":
    for region in cb.regions():
        print(f"{region.side:6} {region.height:4.2f} high, {len(region.area.edges()):2} edges: {', '.join(region.labels)}")
    outside = [c.label for c in cb.components if c.shape.solids() and (c.shape - room).volume > 1e-6]
    print("outside the keepout:", outside or "none")
