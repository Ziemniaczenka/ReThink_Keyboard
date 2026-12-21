"""The E480 case: so far its layout only, a proposal (Dec 21, 2026; the case itself comes once the fit gauge, the hooks
and the inserts are printed). In the keyboard frame K (keyboards/e480_keyboard.py: x from the middle, y from the plate's
rear edge, z from its underside).

    adapter board  under the keyboard on the left, its matrix and pointer sockets (-y) under where the keyboard's two
                   cables come down (40-pin 39.5 from the left edge, 12-pin 67; the AB's sockets are 26.5 apart), on its
                   floor, its parts 0.3 under the plate. AB_SOCKETS: how far forward its 40-pin socket's face is. The
                   cables reach y -49 stretched, about -62 without a fold (user, Dec 21): further forward they need a
                   fold. Its sockets for the CB's cables (+y) then face the rear
    FFC cables     the AB's two (34-pin, 6-pin, 150 long: user) to the CB, each with two 90° folds: back, right, back
                   into the CB's sockets from the front. The 6-pin turns first, under the 34-pin's turn: the CB's
                   sockets FOLDS further back than the AB's (each fold's band is as deep as its cable is wide). Their
                   length sets how far right the CB can go
    control board  as the T420's: its rear edge (USB-C, switch, RGB) to the case's rear, its LEDs and button under a
                   top panel in the case's top behind the keyboard: its top face TOP_PANEL and its room's height under
                   the case's top. Its room over the board is one box as high as the button (the T420's): the whole
                   board behind where the plate's rear edge goes back to (SLIDE), its sockets FOLDS behind the AB's or
                   further. As far right as the cables let it (FFC_SPARE left over)
    battery        behind the keyboard, left of the CB, in a hole for the biggest cell (85 x 35 x 6.5, 1 of envelope
                   round it) as the T420's: the hole's front behind where the plate goes back, its right end 4.8 short
                   of the CB's room (its cable to the PicoBlade), Framework's cell at the right end, 9 from the rear
    underside      flat (kb_angle 0): the lowest of the CB's USB-C pocket (0.8 floor), the battery hole (1.6), the AB's
                   floor

Cells: Setup → The layout → Preview. The last runs only when you run THIS file.
"""

# %% Setup
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Align, Box, Pos  # noqa: E402

from rethink_case.clearance import KEYBOARD, PARTS  # noqa: E402
from rethink_case.keyboards.e480_keyboard import KEYS, SLIDE, WIDTH, e480  # noqa: E402
from rethink_case.parts.adapter_board import adapter_board  # noqa: E402
from rethink_case.parts.battery import framework_battery  # noqa: E402
from rethink_case.parts.control_board import control_board  # noqa: E402

# %% The layout
MATRIX_X = 39.5  # the keyboard's 40-pin cable's middle, from the plate's left edge (user)
AB_SOCKETS = -72.0  # y of the AB's 40-pin socket's face: its CB sockets' bands (FOLDS) then under the keyboard. The
# keyboard's cables reach -62 without a fold: 10 more is a fold in them (TO CHECK on the keyboard)
FFC_WIDTH = {"34": 18.0, "6": 4.5}  # the CB's cables, wide (0.5 pitch): each fold's band as deep
FOLDS = FFC_WIDTH["34"] + FFC_WIDTH["6"]  # the CB's sockets this much further back than the AB's
INSERTED = 3.0  # each cable's end in its socket, about
FFC_LENGTH = 150.0  # the user's
FFC_SPARE = 5.0  # of each cable's length, left over
CASE_TOP = KEYS  # the case's top round the keyboard (user: as high as the keys)
TOP_PANEL = 2.0  # the CB's top panel (features/dims.py)
HOLE = (85.0 + 2.0, 35.0 + 2.0)  # the battery's hole: the biggest cell and its envelope
CABLE_GAP = 4.8  # from the hole's right end to the CB's room (the T420's: its cable's channel and a wall)
CELL_TOP = CASE_TOP - 1.8 - 0.35 - 0.2  # the cell's top: the battery bar (1.8) and its headroom under the case's top
REAR_WALL = 1.65  # behind the rearmost room (the T420's)
FLOORS = {"USB-C pocket": 0.8, "battery hole": 1.6, "adapter board": 1.5}  # under each


def layout() -> dict:
    """Where each part goes (Locations in K) and what follows from it (printed by the Preview cell)."""
    kb, ab, cb = e480(), adapter_board(), control_board()
    m40 = ab.datums["ffc2_matrix_40"].position
    ab_top = -KEYBOARD.floor - PARTS.ceiling - ab.shape().bounding_box().max.Z  # its parts' room just under the plate
    ab_at = Pos(MATRIX_X - WIDTH / 2 - m40.X, AB_SOCKETS - m40.Y, ab_top)
    ab_cb = max((ab_at * ab.datums[k]).position.Y for k in ("cb_34", "cb_6"))
    behind = SLIDE + KEYBOARD.side  # where the plate's rear edge goes back to
    own = cb.keepout().bounding_box()
    cb_y = max(ab_cb + FOLDS - cb.datums["ffc_34"].position.Y, behind + 0.15 - own.min.Y)
    cb_top = CASE_TOP - TOP_PANEL - own.max.Z
    a, c = (ab_at * ab.datums["cb_34"]).position, cb.datums["ffc_34"].position  # the 34-pin's ends (c: in the CB's frame)
    cb_x = a.X - c.X + FFC_LENGTH - FFC_SPARE - 2 * INSERTED - (cb_y + c.Y - a.Y)  # as far right as it reaches
    cb_at = Pos(cb_x, cb_y, cb_top)
    cb_room = (cb_at * cb.keepout()).bounding_box()
    plug = next(r for r in cb.regions() if "GWF-125186" in " ".join(r.labels))  # the battery plug's own block
    plug_front = cb_at.position.Y + plug.area.bounding_box().min.Y
    hole_x1 = cb_room.min.X - CABLE_GAP
    hole_y0 = behind + 0.15
    hole = Pos(hole_x1 - HOLE[0] / 2, hole_y0 + HOLE[1] / 2, CELL_TOP - 6.5 - 1.0) * Box(*HOLE, 6.5 + 1.0 + 0.35, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bat = framework_battery()
    bb = bat.body().bounding_box()
    bat_at = Pos(hole_x1 - 1.0 - bb.size.X / 2, hole_y0 + HOLE[1] - 1.0 - 9.0 - bb.size.Y / 2, CELL_TOP - 6.5)
    rear = max(cb_room.max.Y, hole.bounding_box().max.Y) + REAR_WALL
    under = min(cb_room.min.Z - FLOORS["USB-C pocket"], hole.bounding_box().min.Z - FLOORS["battery hole"], (ab_at * ab.keepout()).bounding_box().min.Z - FLOORS["adapter board"])
    return dict(kb=kb, ab=ab, cb=cb, bat=bat, ab_at=ab_at, cb_at=cb_at, bat_at=bat_at, hole=hole, rear=rear, under=under,
                plug_front=plug_front, behind=behind, cb_room=cb_room)  # fmt: skip


def ffc_paths(lay: dict) -> dict[str, tuple[list, float]]:
    """Each CB cable's path, as flat bands (Box, centreline length): from the AB's socket back, right, back into the
    CB's. The 6-pin's band first (nearest the AB), the 34-pin's behind it."""
    ab, cb, ab_at, cb_at = lay["ab"], lay["cb"], lay["ab_at"], lay["cb_at"]
    out, y0 = {}, max((ab_at * ab.datums[f"cb_{k}"]).position.Y for k in ("34", "6"))
    band = {"6": y0, "34": y0 + FFC_WIDTH["6"]}
    for k in ("6", "34"):
        a, c, w = (ab_at * ab.datums[f"cb_{k}"]).position, (cb_at * cb.datums[f"ffc_{k}"]).position, FFC_WIDTH[k]
        z = (a.Z + c.Z) / 2
        b0, b1 = band[k], band[k] + w

        def flat(x0, x1, ya, yb, z=z):
            return Pos((x0 + x1) / 2, (ya + yb) / 2, z) * Box(abs(x1 - x0), abs(yb - ya), 0.3)

        pieces = [flat(a.X - w / 2, a.X + w / 2, a.Y, b1), flat(a.X - w / 2, c.X + w / 2, b0, b1), flat(c.X - w / 2, c.X + w / 2, b0, c.Y)]
        length = (c.Y - a.Y) + abs(c.X - a.X) + 2 * INSERTED
        out[k] = (pieces, length)
    return out


# %% Preview: the keyboard, the boards, the battery and its hole, the FFC cables; the numbers
if __name__ == "__main__":
    from build123d import Compound
    from ocp_vscode import show

    lay = layout()
    paths = ffc_paths(lay)
    ab_room = (lay["ab_at"] * lay["ab"].keepout()).bounding_box()
    print(f"AB: at {tuple(round(v, 2) for v in lay['ab_at'].position)}, its room x {ab_room.min.X:.1f}..{ab_room.max.X:.1f}, y {ab_room.min.Y:.1f}..{ab_room.max.Y:.1f}, z {ab_room.min.Z:.2f}..{ab_room.max.Z:.2f}")
    r = lay["cb_room"]
    print(f"CB: at {tuple(round(v, 2) for v in lay['cb_at'].position)}, its room x {r.min.X:.1f}..{r.max.X:.1f}, y {r.min.Y:.1f}..{r.max.Y:.1f}, z {r.min.Z:.2f}..{r.max.Z:.2f}")
    print(f"    {r.max.X:.1f}: {WIDTH / 2 - r.max.X:.1f} from the plate's right edge; its battery plug's room from y {lay['plug_front']:.1f} (the plate goes back to {lay['behind']:.2f})")
    h = lay["hole"].bounding_box()
    print(f"battery hole: x {h.min.X:.1f}..{h.max.X:.1f}, y {h.min.Y:.1f}..{h.max.Y:.1f}, z {h.min.Z:.2f}..{h.max.Z:.2f}")
    for k, (_, length) in paths.items():
        print(f"FFC {k}-pin: {length:.1f} of {FFC_LENGTH:g} ({FFC_LENGTH - length:.1f} to spare)")
    print(f"the case: its rear {lay['rear']:.1f} behind the plate's rear edge, its underside at z {lay['under']:.2f}: {CASE_TOP - lay['under']:.1f} thick")
    bat = lay["bat"]
    show(
        lay["kb"].body(), lay["ab_at"] * lay["ab"].shape(), lay["cb_at"] * lay["cb"].shape(), lay["bat_at"] * bat.body(), lay["hole"],
        Compound(paths["6"][0]), Compound(paths["34"][0]),
        names=["E480", "adapter board", "control board", "Framework battery", "battery hole (biggest cell)", "FFC 6-pin", "FFC 34-pin"],
        colors=["gray", "green", "darkgreen", "orange", "yellow", "blue", "dodgerblue"],
        alphas=[0.35, 1, 1, 1, 0.25, 1, 1],
    )  # fmt: skip

# %%
