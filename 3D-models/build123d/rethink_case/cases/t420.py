"""The T420 case, skeleton v0 (M3): the keyboard (keyboards/t420.py) and the parts under it, laid out as in the
Fusion prototype (user, Dec 9: "prototype layout is good and optimal").

Layout, in the keyboard frame K (keyboard.py), from the prototype's assembly (ReThink_T420.step):
    control board  under the rear strip on the right, its rear edge 12 behind the plate's: x 39.95..134.95,
                   its top face at -1.5. Way out: forward 15 (its USB-C out from the rear wall, the rear end
                   in front of the rear lip), then up. The prototype's: down at 15 forward, back 15
    battery        Framework's, under the rear strip on the left: x -56.75..21.65, y -15.6..5.6, its bottom
                   at -5.75, the cable end (+X) towards the control board. Way out: forward 8 (its rear end
                   from under the rear lip), then up. The prototype's bar fills the room in front of it
    adapter board  plugged into the keyboard's connector from below: its top face on the mezzanine datum, its
                   socket's middle under the connector. Its front part is under the palm rest. Way out: back
                   20, then up. The prototype's AB bar (82 x 20) fills the 20 behind it
Walls: the prototype's (Walls' defaults): 294 x 170, 13.75 high at kb_angle 0.
Angles: kb_angle 0 (the prototype's: flat) and 6 to try (typical keyboards: 0 to about 10). Both stay parameters.

Not yet (M5): the bars, the FFC tunnel from the adapter board to the control board, the battery cable's way,
the plugs' openings in the rear wall, the top panel over the control board, legs or feet.

Cells: Setup → The case → Preview → Stack-up → Check → Angles → Export. All but the first two run only when
you run THIS file.
"""

# %% Setup
import sys
from functools import lru_cache
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Pos  # noqa: E402

from rethink_case.case import Bay, Case, CaseSpec, Walls  # noqa: E402
from rethink_case.frames import Frames  # noqa: E402
from rethink_case.keyboards.t420 import t420  # noqa: E402
from rethink_case.moves import Slide  # noqa: E402
from rethink_case.parts.adapter_board import adapter_board  # noqa: E402
from rethink_case.parts.battery import framework_battery  # noqa: E402
from rethink_case.parts.control_board import control_board  # noqa: E402

# %% The case
KB_ANGLE = 0.0  # degrees, the rear up: the prototype's (flat)
ANGLES = (0.0, 6.0)  # the ones M3 builds and checks
LIFT = 12.0  # the last move of every way out: up past the case's top

CONTROL_BOARD_AT = Pos(87.45, -1.75, -1.5)  # the board frame's origin: the middle of the board, on its top face
BATTERY_AT = Pos(-17.55, -5.0, -5.75)  # the battery frame's origin: the middle of its bottom face


def adapter_board_at(kb, ab) -> Pos:
    """The adapter board's top face on the keyboard's mezzanine datum, its socket's middle under the connector
    (both frames' X along K's X: no turn)."""
    m, a = kb.datums["mezzanine"].position, ab.datums["mezzanine"].position
    return Pos(m.X - a.X, m.Y - a.Y, m.Z)


@lru_cache
def t420_case(kb_angle: float = KB_ANGLE, print_angle: float = 0.0, walls: Walls = Walls()) -> Case:
    kb, ab = t420(), adapter_board()
    bays = (
        Bay("control board", control_board(), CONTROL_BOARD_AT, (Slide((0, -15, 0)), Slide((0, 0, LIFT)))),
        Bay("battery", framework_battery(), BATTERY_AT, (Slide((0, -8, 0)), Slide((0, 0, LIFT)))),
        Bay("adapter board", ab, adapter_board_at(kb, ab), (Slide((0, 20, 0)), Slide((0, 0, LIFT)))),
    )
    return Case(CaseSpec("ThinkPad T420 case", kb, bays, walls, Frames(kb_angle, print_angle)))


# %% Preview: the case (see-through), the keyboard and the parts in it, the prototype's case as a ghost
if __name__ == "__main__":
    import time

    from ocp_vscode import show

    SHOW_ROOMS = False  # True: every room too (what the case is cut by)
    SHOW_PROTOTYPE = False  # True: the Fusion prototype's case, to compare (reference/, if you have it)

    start = time.time()
    case = t420_case()
    body = case.body
    print(f"built in {time.time() - start:.0f} s: {len(body.faces())} faces, {body.volume / 1000:.0f} cm3")
    colors = {"keyboard": "gray", "control board": "seagreen", "battery": "orange", "adapter board": "royalblue"}
    rows = [(body, "case", "khaki", 0.5)]
    rows += [(shape, name, colors.get(name, "black"), 1) for name, shape in case.parts().items()]
    if SHOW_ROOMS:
        rows += [(room, f"room: {name}", colors[name], 0.2) for name, room in case.rooms.items()]
        rows += [(layer.solid, f"layer: {layer.under} / {layer.over}", "red", 0.6) for layer in case.layers]
    if SHOW_PROTOTYPE:
        from rethink_case.keyboards.t420 import prototype

        if "case" in (proto := prototype()):
            rows += [(proto["case"], "prototype: case", "lightgray", 0.15)]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Stack-up: what's where in z, the bottom and what sets it
if __name__ == "__main__":
    x0, x1, y0, y1 = case.extent
    print(f"outline {x1 - x0:.2f} x {y1 - y0:.2f} (x {x0:.2f}..{x1:.2f}, y {y0:.2f}..{y1:.2f})")
    print(f"{'':52} {'lowest':>8} {'highest':>8}")
    for what, z0, z1 in case.stackup():
        print(f"{what:52} {z0:8.2f} {z1:8.2f}")
    print("height on the desk:", ", ".join(f"{k} {v:.2f}" for k, v in case.heights().items()))
    print("the underside needs (along the desk's up, the lowest sets it):")
    for what, z in sorted(case.lowest.items(), key=lambda kv: kv[1]):
        print(f"  {what:20} {z:8.2f}")

# %% Check: valid, the parts at rest, the ways out, thin places, standoffs, overhangs, the printer
if __name__ == "__main__":
    from rethink_case.checks import H2D, fits, overhangs, overlaps, problems

    print("problems:", problems(body) or "none", f"| {len(body.solids())} solid(s)")
    print("parts touching the case:", overlaps(case.parts(), {"case": body}) or "none")
    print("ways out through the top, outside the keyboard's opening:", case.cuts_top() or "none")
    for layer in case.layers:
        print(f"thin layer removed: {layer.thickness:.2f} between {layer.under} (under) and {layer.over}, {layer.area:.0f} mm2")
    print("rooms closer than 1 mm:", case.thin_walls() or "none")
    for post, rooms in case.standoffs().items():
        print(f"standoff under {post}: " + ("solid" if not rooms else f"cut by {', '.join(rooms)} (its boss goes onto that bar, M5)"))
    ok, size = fits(body, case.frames.kb_to_print, H2D)
    print(f"fits the {H2D.name}: {ok} ({size.X:.1f} x {size.Y:.1f} x {size.Z:.1f})")
    print(f"overhangs steeper than 45° (print_angle {case.frames.print_angle:g}), the biggest:")
    for o in overhangs(body, case.up)[:8]:
        c = o.center
        print(f"  {o.area:8.0f} mm2, worst {o.worst:4.0f}°, around ({c.X:7.1f}, {c.Y:7.1f}, {c.Z:5.1f})")

# %% Angles: the case at each of ANGLES, side by side as it stands on the desk
if __name__ == "__main__":
    rows = []
    for k, angle in enumerate(ANGLES):
        c = t420_case(angle)
        h = c.heights()
        print(f"kb_angle {angle:g}: front {h['front']:.1f}, rear {h['rear']:.1f} high, {c.body.volume / 1000:.0f} cm3, "
              f"bottom set by {c.set_by}, problems: {problems(c.body) or 'none'}")  # fmt: skip
        at = Pos(0, k * 200, 0) * c.frames.kb_to_desk
        rows += [(at * c.body, f"case at {angle:g}°", "khaki", 1), (at * c.keyboard.body(), f"keyboard at {angle:g}°", "gray", 1)]
    objs, names, cols, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(cols), alphas=list(alphas))

# %% Export into 3D-models/ReThink_case (STEP and 3MF), turned for printing and on the bed. Previews, not kept in git
if __name__ == "__main__":
    from cad_tools import export

    from rethink_case import EXPORTS
    from rethink_case.frames import on_bed

    EXPORT = True  # True: export on every run (a file changes only when the geometry did)
    if EXPORT:
        for angle in ANGLES:
            c = t420_case(angle)
            export(on_bed(c.body, c.frames.kb_to_print), EXPORTS / f"T420_case_skeleton_{angle:g}deg", formats=("step", "3mf"))
