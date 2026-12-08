"""ReThink adapter board (AB), from our KiCad export (circuit/ReThink_adapter/ReThink_adapter.step).

Board frame (see board.py) = KiCad's axes: every component is on the top side (2.1 high at most),
    Y  towards the case's rear: the edge with the two sockets for the Control Board's cables
    X  as in KiCad: the FFC1 sockets are on the left edge
The bottom is flat: the board lies on the floor.

Datums (Z points the way the cable comes from; names as in docs/pinouts):
    cb_34, cb_6        +y  FH34SRJ-34S / -6S: the Control Board's 34- and 6-pin cables
    mezzanine          +z  Molex 543630489: classic 7-row keyboards, plugged from above
    ffc1_matrix        -x  XF3M-3015: classic 6-row keyboards, 30-pin
    ffc1_pointer       -x  XF3M-0815: their 8-pin pointing stick cable
    ffc2_matrix_36     -y  FH34SRJ-40S: modern 6-row, 36-pin cable (T470, T480)
    ffc2_matrix_40     -y  FH52-40S: modern 6-row, 40-pin cable (E480, E580, L14, L15)
    ffc2_pointer       -y  XF3M-1415: their 12-pin pointing stick and backlight cable (with the FFC guide)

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
ADAPTER_BOARD = BoardSpec(
    name="ReThink adapter board",
    board_label="ReThink_adapter_PCB",
    x_dir=(1, 0, 0),
    z_dir=(0, 0, 1),
    datums={
        "cb_34": ("FH34SRJ-34S", "+y"),
        "cb_6": ("FH34SRJ-6S", "+y"),
        "mezzanine": ("543630489", "+z"),
        "ffc1_matrix": ("XF3M_1_3015", "-x"),
        "ffc1_pointer": ("XF3M_1_0815", "-x"),
        "ffc2_matrix_36": ("FH34SRJ-40S", "-y"),
        "ffc2_matrix_40": ("FH52-40S", "-y"),
        "ffc2_pointer": ("XF3M_1_1415", "-y"),
    },
)


@lru_cache
def adapter_board() -> Board:
    """The AB in its board frame. Read once per process (the STEP file itself is cached on disk)."""
    return Board(ADAPTER_BOARD, sources.adapter_board())


# %% Preview: the board, its keepout (see-through) and the datums
if __name__ == "__main__":
    from ocp_vscode import show

    ab = adapter_board()
    room = ab.keepout()
    show(ab.shape(), room, *ab.datums.values(), names=["adapter board", "keepout", *ab.datums], alphas=[1, 0.3] + [1] * len(ab.datums))

# %% Check: every component inside the keepout, the regions it was made of
if __name__ == "__main__":
    for region in ab.regions():
        print(f"{region.side:6} {region.height:4.2f} high: {', '.join(region.labels)}")
    outside = [c.label for c in ab.components if c.shape.solids() and (c.shape - room).volume > 1e-6]
    print("outside the keepout:", outside or "none")
