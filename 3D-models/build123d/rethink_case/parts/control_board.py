"""Framework Control Board (CB), from Framework's STEP file (sources.py downloads it).

Board frame (see board.py), as it lies in the case:
    Z  up: the side with the 4 status LEDs, the button, the battery connector and both FFC sockets
    Y  towards the case's rear: the edge with USB-C, the RGB LED and the slide switch
    X  so that, seen from above, the battery connector is on the left and USB-C on the right
       (as in the sketch of Dec 4, 2026)
Underneath: USB-C (reaching 4.3 below the board's top face), the shield, the RGB LED, the slide switch.

Datums (Z points the way the plug, finger or light goes):
    usb_c         +y  the receptacle's front, 1 mm past the board's edge
    slide_switch  +y  the knob's end (the knob only: 1.3 wide, 1.1 past the edge). It slides along X
    rgb_led       +y  side-emitting: its lens looks to the rear (the recess in the model)
    led_1..led_4  +z  status LEDs, from the left
    button        +z  the tact switch, pressed from above
    battery       +z  the battery connector, plugged from above (TO CONFIRM: Framework's model of it
                      is symmetric, the direction is read from the old to-do "more room above it")
    ffc_34, ffc_6 -y  the FFC sockets: the cables come from the front (the lock bar is at their back)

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
from rethink_case.parts.board import Board, BoardSpec  # noqa: E402

# %% The board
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
        "battery": ("GWF-125186", "+z"),
        "ffc_34": ("FP243A-034", "-y"),
        "ffc_6": ("FP243A-006", "-y"),
    },
)

SWITCH_TRAVEL = 2.9  # mm along X, TO MEASURE: assumes the two positions lie symmetric about the switch's middle


@lru_cache
def control_board() -> Board:
    """The CB in its board frame. Read once per process (the STEP file itself is cached on disk)."""
    return Board(CONTROL_BOARD, sources.control_board())


# %% Preview: the board, its keepout (see-through) and the datums
if __name__ == "__main__":
    from ocp_vscode import show

    cb = control_board()
    room = cb.keepout()
    show(cb.shape(), room, *cb.datums.values(), names=["control board", "keepout", *cb.datums], alphas=[1, 0.3] + [1] * len(cb.datums))

# %% Check: every component inside the keepout, the regions it was made of
if __name__ == "__main__":
    for region in cb.regions():
        print(f"{region.side:6} {region.height:4.2f} high: {', '.join(region.labels)}")
    outside = [c.label for c in cb.components if c.shape.solids() and (c.shape - room).volume > 1e-6]
    print("outside the keepout:", outside or "none")
