"""The E480 case (first build Dec 22, 2026; not printed): the keyboard (keyboards/e480_keyboard.py), flat underneath, and
everything under it. As the T420's where it can be (features/, features/dims.py); what a flat keyboard needs otherwise is
features/under_plate.py. In the keyboard frame K (x from the middle, y from the plate's rear edge, z from its underside).

    battery        as the T420's (user, Dec 22: under the keyboard, closer to what the T420 does): left of the control
                   board, the hole for the biggest cell as far back as the board's room, but under the plate: its envelope's
                   top BATTERY_UNDER under the plate. In: down, back under the case's rear
    control board  behind the battery's right end, its rear edge to the case's rear, as the T420's; its front part under the
                   plate: as high as its bar lets it (CB_TOP): the bar's top just under the keyboard's cables there. As far
                   right as its FFC cables reach (FFC_SPARE left over)
    adapter board  under the plate on the left, in front of the battery's way in; its 40-pin socket under the keyboard's
                   40-pin cable (39.5 from the left edge). In: straight down, AB_SLIDE forward under two lips at its corners; its rear
                   edge under the battery's bar. The keyboard's cables fold (user, Dec 22: they can): they reach y -62
                   without a fold, its sockets are at about -93.5. CABLES_OVER of room for the fold over its parts, and room
                   in front of its sockets, on under the palm rest (user, Dec 25: under_plate.cables_room())
    FFC cables     the AB's two (150 long) straight out of its sockets under the battery's bar, folded to the right there, the
                   6-pin in front of the 34-pin, then back under the control board's bar into its sockets (user, Dec 22;
                   ffc_paths()). In before that bar
    height         KEYS over the plate's underside; under it the battery sets it (the Stack-up cell)
    cover          over the adapter board (user, Dec 25): the thin keyboard rests on it; a snap fit at each end, feet on the
                   board's bare spots, open over its gold logo. The case works without it too
    hooks          nine of the ten holes in the keyboard's underside get a hook (user, Dec 23), parts of their own
                   (features/hooks.py): five snapped into the case (HOOKS), three held by a bar (BAR_HOOKS): 2 by the control
                   board's, 7 and 9 by the battery's; 10 by the cover (COVER_HOOK). 8 is over the board's gold logo

Cells: Setup → The layout → The case → Preview → Layout → Battery → Assembly → Stack-up → Check → Small features → Crops → Export.
All but the first three run only when you run THIS file.
"""

# %% Setup
import math
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Box, Location, Pos  # noqa: E402

from rethink_case.case import Bay, Case, CaseSpec, Walls  # noqa: E402
from rethink_case.clearance import BOARD, KEYBOARD  # noqa: E402
from rethink_case.features import under_plate  # noqa: E402
from rethink_case.features.bars import control_board_bar  # noqa: E402
from rethink_case.features.battery import battery_ahead, battery_envelope, battery_home, envelope_hold, envelope_top  # noqa: E402
from rethink_case.features.cb_panels import control_board_rear_panel, control_board_top_panel, rear_panel_left, switch_slider  # noqa: E402
from rethink_case.features.common import _ffc_way, _lip_front, _placed  # noqa: E402
from rethink_case.features.dims import Dims  # noqa: E402
from rethink_case.features.ffc import FOLD, FoldedCable  # noqa: E402
from rethink_case.features.hooks import BAR_HOOK, bar_hook, bar_rest, bar_room, hooks  # noqa: E402
from rethink_case.features.profile import front_profile  # noqa: E402
from rethink_case.frames import Frames  # noqa: E402
from rethink_case.keyboard import box  # noqa: E402
from rethink_case.keyboards.e480_keyboard import CABLE, CORNER, FRONT, HOOK_HOLE, HOOK_HOLES, WIDTH, e480  # noqa: E402
from rethink_case.legs import FOLDING_LEG, STRIP, Legs  # noqa: E402
from rethink_case.logo import Logo  # noqa: E402
from rethink_case.moves import Slide  # noqa: E402
from rethink_case.parts.adapter_board import adapter_board  # noqa: E402
from rethink_case.parts.battery import Battery, framework_battery  # noqa: E402
from rethink_case.parts.control_board import control_board  # noqa: E402

# %% The layout
MATRIX_X = 39.5  # the keyboard's 40-pin cable's middle, from the plate's left edge (user)
CABLES_OVER = 0.5  # room over the AB's parts for the fold in the keyboard's cables (over that the cables' own 0.5)
CB_Y = 4.45  # the CB's middle: 0.2 further back than the T420's (the plate goes back to 1.95, the T420's strip to 1.75)
CB_TOP = -2.1  # its top face (user, Dec 22: 0.5 higher, more panel under the USB-C): its bar (0.1 over it, CB_BAR thick) 0.05
# under the room of the keyboard's middle strip (a sticker, it turned out: the bar goes up to the plate now)
CB_BAR = 1.4  # its bar's thickness (the others' 1.8): over the FFC cables its skin as before (0.8), beside them it stands on the floor
BATTERY_UNDER = 0.0  # the envelope's top this far under the plate's room (KEYBOARD.floor): level with the case and the bar (user, Dec 23;
# 0.05 till then). The battery moved, not the envelope's height: its 7.0 has the biggest cell's whole room with its swell
FFC_LENGTH = 150.0  # the user's
FFC_SPARE = 4.2  # of each cable's length, left over (5.0 till Dec 23: the AB moved 0.8 forward, the CB stays)
INSERTED = 3.0  # each cable's end in its socket, about
AB_GAP = 3.7  # 0.8 more for the battery's bar's thicker skirt (user, Dec 23): from the AB's rear edge to the battery's way in: its own slide in (under_plate.AB_SLIDE), and the CB's cables'
# runs side by side between that edge and the envelope


@dataclass(frozen=True, eq=False)
class Model:
    """What differs between the flat keyboards' cases built as the E480's (user, Dec 25: the E580's; cases/e580_case.py)."""

    name: str
    keyboard: object  # -> the Keyboard
    width: float  # its plate's
    holes: dict  # its hook holes (HOOK_HOLES)
    legs: Legs
    logo: Logo
    shift: float = 0.0  # the E480's x + shift: where the same thing is in this keyboard's K


@lru_cache
def layout(model: Model | None = None) -> dict:
    """Where each part goes (Locations in K): from the rear forward, the CB's x last (its cables' length)."""
    kb, ab, cb = model.keyboard() if model else e480(), adapter_board(), control_board()
    width = model.width if model else WIDTH
    battery = framework_battery()
    room = Pos(0, CB_Y, CB_TOP) * cb.keepout()
    # the battery: the hole's rear as far back as the T420's behind its CB; its height from the plate down
    cell = replace(battery, headroom=Dims((0, 0, 0)).headroom).keepout().bounding_box()
    big = Dims((0, 0, 0)).biggest.keepout().bounding_box()
    battery_z = -KEYBOARD.floor - BATTERY_UNDER - big.size.Z - cell.min.Z
    battery_y = CB_Y - 6.25  # as the T420's behind its CB: the hole's rear 0.0 from the CB's room's rear
    probe = Dims(battery_place=(0.0, battery_y, battery_z))
    home = battery_home(probe, kb, battery)
    way = home[1] - battery_ahead(kb, home)  # the hole's way's front
    b = ab.board.bounding_box()
    m40 = ab.datums["ffc2_matrix_40"].position
    ab_top = -KEYBOARD.floor - CABLE - CABLES_OVER - max(r.height for r in ab.regions() if r.side == "top")
    ab_at = Pos(MATRIX_X - width / 2 - m40.X, round(way - AB_GAP - b.max.Y, 2), ab_top)
    a, c = (ab_at * ab.datums["cb_34"]).position, cb.datums["ffc_34"].position  # the 34-pin's ends (c: in the CB's frame)
    folds = 2 * FOLD + 0.2  # two folds, and what the ramp takes
    reach = FFC_LENGTH - FFC_SPARE - 2 * INSERTED - folds - (CB_Y + c.Y - a.Y)  # along x
    cb_x = math.floor((a.X - c.X + reach) * 10) / 10
    hole_x1 = cb_x + room.bounding_box().min.X - 4.8  # its cable's channel and a wall (the T420's)
    battery_x = hole_x1 - 1.1 - cell.max.X  # the envelope (1.0), its gap
    return dict(kb=kb, ab=ab, cb=cb, ab_at=ab_at, cb_at=Pos(cb_x, CB_Y, CB_TOP), battery=(round(battery_x, 2), round(battery_y, 2), round(battery_z, 2)))


def ffc_paths() -> dict[str, FoldedCable]:
    """Each CB cable's path (features/ffc.py): straight out of the AB's socket, folded to the right under the battery's bar,
    folded back in front of the CB's bar, up under it into the CB's socket."""
    lay = layout()
    ab, cb, ab_at, cb_at = lay["ab"], lay["cb"], lay["ab_at"], lay["cb_at"]
    edge = (cb_at * cb.board).bounding_box().min.Y - 0.5  # in front of the CB's front edge: over the board from there on
    z = (ab_at * ab.datums["cb_34"]).position.Z  # both: one kind of socket (the 6-pin's model has its lid open: its datum higher)
    out = {}
    for k, front in under_plate.ffc_bands((ab_at * ab.board).bounding_box().max.Y + BOARD.side).items():
        a, c = (ab_at * ab.datums[f"cb_{k}"]).position, (cb_at * cb.datums[f"ffc_{k}"]).position
        out[k] = FoldedCable((a.X, a.Y, z), (c.X, c.Y, c.Z), under_plate.FFC_WIDTH[k], front, ((edge, c.Z - 0.1),), INSERTED)
    return out


# %% The case
KB_ANGLE = 0.0
PRINTED_ON = "bottom"
CROPS = {  # x0, x1, y0, y1 in K: test prints of one place each (the case's whole height there)
    "island": (-73.0, 45.0, -152.0, -108.0),  # the TrackPoint buttons' island: the inserts, the lip beside it, the palm rest
    "adapter board": (-128.0, -38.0, -119.0, -12.0),  # its lips, its way in, the bar's left socket, the cables' room
    "control board": (-14.0, 120.0, -54.0, 23.0),  # its way in, both panels, the bars' right sockets, the FFC cables' turns
    "hooks": (50.0, 123.0, -61.0, -43.0),  # holes 1, 4 and 5 in one row: a strip to try under the keyboard
    "front right": (75.0, 148.0, -152.0, -100.0),  # the tabs' and the ledge's lip, the inside corner beside the arrows
}
DIMS = Dims(  # features/dims.py: what isn't here is as every case has it
    battery_place=layout()["battery"],
    cb_bar=CB_BAR,
    skirt=2.0,  # the battery's bar's wall beside the battery (user, Dec 23: 1.2 till then)
    rear_low=1.3,  # the T420's 1.7: the panel 0.4 further down (user, Dec 22), 1.2 of case under it, 0.2 at the chamfer
    cb_bar_depth=10.0,  # the T420's 13.45: the FFC cables' turns end in front of it (they lie on the battery's bar, higher
    # than this one's front could let them through)
)
LEG_TILT = FOLDING_LEG.tilt
LEG_AXIS = 6.0  # the T420's 12: the folding legs forward, the rear strips behind them (user, Dec 22)
LEGS = Legs(
    STRIP,
    FOLDING_LEG,
    front=(-119.0, 0.0, 119.0),
    # the first two along X again, as far back as the T420's, between the USB-C's room (1.7 of floor under it, a strip's slot is 2.9
    # deep) and the case's side; their inner ends under the CB. The last two along Y at the sides, as the T420's (user, Dec 25): their
    # outer edges in line with the folding legs' (x 143.85), halfway between front and rear
    rear=((-119.0, 14.0), (119.0, 14.0), (-140.85, -65.0, 90.0), (140.85, -65.0, 90.0)),
    folding=((-137.2, LEG_AXIS), (137.2, LEG_AXIS)),
)
HOOKS = (1, 3, 4, 5, 6)  # the holes (HOOK_HOLES) with a hook in the case
BAR_HOOKS = {2: "control board", 7: "battery", 9: "battery"}  # the holes with a hook held by a bar (user, Dec 23): 2 and 7 slide into
# their bar from its front (7 is over the CB's cables: closed under it), 9 from below (in front of it is the adapter
# board's room), the case under it
COVER_HOOK = (10, (-71.0, -64.0))  # hole 10: a hook held by the adapter board's cover (user, Dec 25), its foot's y; 8 is over the board's logo
AB_LOGO = (21.65, -7.63, 40.05, 2.68)  # the gold logo on the adapter board (its mask's openings in the KiCad file), from the board's middle
CB_BAR_RIGHT = (98.5, 115.2)  # the CB's bar's right end, forward to hook 2's foot: its left and right end. 4.5 longer than its pin needs, for
# the pit under that end
WALLS = Walls(front=18.05, rear=1.65, floor=1.65, edge=1.0, corners=(2.0, 1.0, 0.5))  # the T420's (its floor 1.6: the 0.05 the
# battery went up, so the case is 13.2 high as before, whole layers); the convex corners inside rounded
# where that comes out clean (corners.py; user, Dec 23). The front 0.5 less with the island's room 0.5 longer (Dec 28): the outside as before
PROFILE = dict(front_corner=CORNER, palm=1.2, front=-4.2, steep=80.0, ease=10.0, chamfer=1.0, round=0.5, edge=1.0)  # the T420's but: the palm
# rest 1.2 under the top (0.3 over the plate's top): 1.3 of lip over the tabs' room; the front edge as thick as the T420's
LOGO_BOTTOM = Logo(-1.1, -67.2, 121.0, up=(1.0, 1.0, 0.0), depth=0.2)  # the T420's


MODEL = Model("ThinkPad E480 case", e480, WIDTH, HOOK_HOLES, LEGS, LOGO_BOTTOM)


@lru_cache
def e480_case(kb_angle: float = KB_ANGLE, on: str = PRINTED_ON, walls: Walls = WALLS) -> Case:
    """The case at kb_angle, printed on its `on` (Frames.printed_on: the gaps follow the print)."""
    return Case(case_spec(MODEL, kb_angle, on, walls))


def case_spec(model: Model, kb_angle: float = KB_ANGLE, on: str = PRINTED_ON, walls: Walls = WALLS) -> CaseSpec:
    """The case of a flat keyboard laid out as the E480's."""
    lay, holes = layout(model), model.holes
    dims = replace(DIMS, battery_place=lay["battery"])
    bar_right = tuple(x + model.shift for x in CB_BAR_RIGHT)
    kb, ab, cb, battery = lay["kb"], lay["ab"], lay["cb"], replace(framework_battery(), headroom=dims.headroom)
    up = tuple(Frames.printed_on(kb_angle, on).print_up)
    lip = _lip_front(kb)
    forward = math.ceil((lay["cb_at"] * cb.keepout()).bounding_box().max.Y - lip)  # its rear out from under the lip
    home = battery_home(dims, kb, battery)
    hx0, hy0, hx1, hy1, hz0, _ = home
    ahead = battery_ahead(kb, home)
    hole = box("battery hole", hx0, hy0 - ahead, hx1, hy1, hz0, envelope_top(dims, home) + dims.hold[1])
    lift = Slide((0, 0, dims.lift))
    cb_bay = Bay("control board", cb, lay["cb_at"], (Slide((0, -forward, 0)), lift))
    battery_bay = Bay("battery", battery, dims.battery_at, (Slide((0, -ahead, 0)), lift), hole)
    ab_bay = Bay("adapter board", ab, lay["ab_at"], (Slide((0, under_plate.AB_SLIDE, 0)), lift))
    board, room = _placed(cb_bay, cb.board), _placed(cb_bay, cb.keepout(pockets=False))
    battery_bar = under_plate.rear_bar(dims, kb, battery_bay, home, ab_bay)
    flat_bay = battery_bar.snaps[0][2]
    slab = cb_bay.keepout(up, pockets=False) & Box(400.0, 400.0, 0.1).moved(Location((0.0, 0.0, flat_bay - 0.2)))
    deep = (slab.bounding_box().min.X, slab.bounding_box().max.X)
    rear, bottom = room.max.Y + walls.rear, hz0 - walls.floor
    x0, x1 = rear_panel_left(dims, cb_bay) - dims.panel_longer, room.max.X + 8.25  # both panels: the T420's length past the CB
    z0, z1 = bottom + dims.rear_low, kb.spec.lip_top - dims.panel_edge
    panels = (
        control_board_top_panel(dims, kb, cb_bay, rear, x0, x1),
        control_board_rear_panel(dims, kb, cb_bay, rear, z0, z1, x0, x1),
        switch_slider(dims, kb, cb_bay, rear, (z0 + z1) / 2),
    )
    left = (room.min.X + dims.cb_pin_in_way, board.min.Y - BOARD.side - dims.pin_tab - 0.1)
    long = HOOK_HOLE[1]
    in_front = (bar_right[0], round(BAR_HOOK.front(holes[2], long) - 0.05, 4), *bar_right[1:])
    cb_bar = control_board_bar(dims, kb, cb_bay, left, flat_bay, deep, _ffc_way(cb_bay, "FP243A"), level=-KEYBOARD.floor, forward=in_front)
    cb_bar = replace(cb_bar, cuts=(*cb_bar.cuts, *bar_room(holes[2], long, in_front[1])))
    bar_front = next(b for b in battery_bar.blocks if b.name.startswith("rib")).points[0][1]  # the plate's front edge
    battery_bar = replace(battery_bar, cuts=(*battery_bar.cuts, *bar_room(holes[7], long, bar_front), *bar_room(holes[9], long)))
    rest = bar_rest(holes[9], long, flat_bay, hx0 - 0.15)
    n, foot = COVER_HOOK
    hook = under_plate.cover_hook(n, ab_bay, kb, holes[n], long, foot)
    cover = under_plate.board_cover(dims, kb, ab_bay, AB_LOGO, hook)
    bars = (cb_bar, under_plate.battery_envelope_bar(dims, kb, battery_bay, home), battery_bar, *panels, *hooks({n: holes[n] for n in HOOKS}, long),
            *(bar_hook(n, bay, holes[n], long) for n, bay in BAR_HOOKS.items()), cover, hook)
    cuts = under_plate.channels(dims, kb, cb_bay, ab_bay, battery_bay, battery_bar, up, FRONT - KEYBOARD.side, bottom) + envelope_hold(dims, kb, home, up)
    profile = front_profile(kb, 1.0, steps=((0.0, 0.5), (0.5, 0.0), CORNER), **PROFILE) if PROFILE else None
    flat = tuple(Frames.printed_on(0.0, on).print_up)
    rear_lips = box("the control board's rear lips", room.min.X, board.max.Y - 4.0, room.max.X, room.max.Y, bottom, kb.spec.lip_top)  # small: not rounded
    return CaseSpec(model.name, kb, (cb_bay, battery_bay, ab_bay), walls, Frames.printed_on(kb_angle, on), bars, cuts, model.legs, profile,
                    logo=model.logo, pin_up=flat, sharp=(rear_lips,), fills=(*under_plate.corner_lips(kb, ab_bay), rest))  # fmt: skip


def envelope_for(cell: Battery):
    """The battery's envelope for another cell, in K: to print instead."""
    return battery_envelope(DIMS, e480(), cell, battery_home(DIMS, e480(), framework_battery()))


# %% Preview
# Preview: the case (see-through), the keyboard and the parts in it, the bars and panels, the legs
if __name__ == "__main__":
    from rethink_case import bench

    bench.preview(e480_case(), bars=True, legs_open=True, rooms=False, printing=False)
    for k, cable in ffc_paths().items():
        print(f"FFC {k}-pin: {cable.length:.1f} of {FFC_LENGTH:g} ({FFC_LENGTH - cable.length:.1f} to spare), its steepest ramp {cable.steepest:.0f}°")

# %% Layout
# Layout: the parts and the FFC cables under the keyboard, without the case
if __name__ == "__main__":
    from build123d import Compound
    from ocp_vscode import show

    c, paths = e480_case(), ffc_paths()
    rows = [(s, n) for n, s in c.parts().items()] + [(c.bars["battery: bar"], "battery: bar"), *((Compound(children=p.pieces()), f"FFC {k}-pin") for k, p in paths.items())]
    show(*(s for s, _ in rows), names=[n for _, n in rows], alphas=[0.3 if n == "keyboard" else 1 for _, n in rows])

# %% Battery
# Battery: both cells (Framework's, the 503450) in their envelopes, and the keyboard's room over them (red where they meet)
if __name__ == "__main__":
    from rethink_case import bench
    from rethink_case.parts.battery import POUCH_503450

    bench.cells_in_hole(e480_case(), DIMS, envelope_for, ((framework_battery(), "orange"), (POUCH_503450, "gold")))

# %% Assembly
# Assembly: every part goes in, step by step, as a movie in the viewer
if __name__ == "__main__":
    from rethink_case import bench

    bench.assembly_movie(DIMS, e480_case(), "E480").show(speed=1.0)

# %% Stack-up
# Stack-up: what's where in z, the bottom and what sets it
if __name__ == "__main__":
    from rethink_case import bench

    bench.stackup(e480_case())

# %% Check
# Check: valid, the parts at rest, the ways out, thin places, the bars, overhangs, the printer
if __name__ == "__main__":
    from rethink_case import bench

    bench.check(e480_case(), LEG_TILT)

# %% Small features
# Small features: the case's faces under 1 mm² or narrower than 0.3, with what makes them; in red over the case
if __name__ == "__main__":
    from rethink_case import bench

    bench.small_features(e480_case(), 0)

# %% Crops
# Crops: the CROPS of the case, turned for printing, side by side, each with the slicer's helpers in its place
if __name__ == "__main__":
    from rethink_case import bench

    crops = bench.crops(e480_case(), CROPS, "E480")

# %% Export
# Export (STEP and 3MF): the case, the bars and panels, the 503450's envelope into 3D-models/release/E480, the crops
# into 3D-models/tests/E480
if __name__ == "__main__":
    from rethink_case import RELEASE, TESTS, bench
    from rethink_case.parts.battery import POUCH_503450

    EXPORT = True  # a file changes only when the geometry did
    if EXPORT:
        bench.export_case({KB_ANGLE: e480_case()}, RELEASE / "E480", "E480", PRINTED_ON, {"E480_battery_envelope_for_503450": envelope_for(POUCH_503450)})
        bench.export_crops(e480_case(), CROPS, TESTS / "E480", "E480", KB_ANGLE, PRINTED_ON)
