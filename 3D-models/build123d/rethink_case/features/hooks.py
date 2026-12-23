"""Hooks under the keyboard (the E480's, Dec 21, 2026): in the laptop, bent metal hooks go into holes in the keyboard's
underside and hold it down once it's slid forward. Ours: printed flat (their profile on the bed, as thick as the hole is
wide), held in the case by a snap fit (Hook, below).

The holes, measured roughly (user, Dec 21): an opening 1.3 to 1.6 wide (x), 5.0 to 5.4 long (y), and past its rear end
(+Y) a pocket 1.8 deep over the keyboard's bottom sheet; 1.2 to 3 deep from the underside in all; the sheet's thickness
couldn't be measured.

HookSample: one L-shaped hook on a handle, to try in a hole. Its profile, in the print's XY (u: K's Y, +u the way the
arm points, the keyboard's rear; v: K's Z, v = 0 the keyboard's underside, where the handle's top rests):
    stem    u -stem..0, from the handle up to the arm's top
    arm     u 0..reach, v floor..floor + arm: over the keyboard's bottom sheet, `floor` thick at most: a slot `floor` high
            under it, open to the rear (Dec 22: the first samples had no slot, plain blocks)
    handle  u -stem - HANDLE_FRONT .. +HANDLE_REAR, v -HANDLE_DEPTH..0: a block to hold it by and to measure from, its
            marking engraved on top ("12 5": 1.2 thick, floor 0.5)
Printed `thick` high (the hook's x), its profile on the bed. The samples: SAMPLES (thickness x floor), the arm 0.8 thick
(two lines), reaching 1.8 (user, Dec 22: as deep as the pocket, about); stem and arm 4.2 long, the opening 5.0 at least.
TALL (user, Dec 22: more room there than 1.7, maybe): the same arm 2.0 to 2.8 over the keyboard's underside at its top, on a
plate of their own. The lowest one that goes in and slides back gives the sheet's thickness (its floor), the highest one
the room over the sheet (its floor and arm).

Found with them (user, Dec 23, 2026): 1.0 thick goes in and slides easily, 1.2 jams; the arm's underside 0.9 to 1.2 over the
keyboard's underside holds it (0.7 squeezes the soft sheet, 1.4 leaves a gap). The ten holes' places: HOOK_HOLES in
keyboards/e480_keyboard.py.

Hook: the real one, a part of its own (hooks(): a BarSpec each, all alike): the sample's stem and arm on a foot in a pocket of the
case, the foot's top level with the case under the plate, a SnapShroom M pin under it. Printed lying on its side: the hook's
profile and the pin's axis in the layers, a flat along the pin (as SnapShroom's double pin), so the hook isn't over the
pin's middle. The socket's arms bend along Y, not onto that flat. `clear`: how the hook sits in the hole's opening along y, the
same room at every place it could touch: in front of it with the keyboard pushed back, behind it where the keyboard ends, and
at the arm's tip as the keyboard drops over it.

Cells: Setup → The samples → The hook → Preview → Export. The last two run only when you run THIS file.
"""

# %% Setup
import sys
from dataclasses import dataclass
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Align, Compound, Face, Part, Pos, Text, Wire, extrude  # noqa: E402

from rethink_case.case import BAR_GAP, BarSpec  # noqa: E402
from rethink_case.clearance import KEYBOARD  # noqa: E402
from rethink_case.keyboard import box  # noqa: E402

# %% The samples
HANDLE_FRONT = 8.0  # the handle in front of the stem's front face (-u)
HANDLE_REAR = 8.0  # behind the arm's root (+u): 16 + stem long in all
HANDLE_DEPTH = 10.0  # under the keyboard's underside
MARK = (3.5, 0.4)  # the marking: font size, groove depth


@dataclass(frozen=True)
class HookSample:
    thick: float  # x: the hole's width is 1.3 to 1.6
    floor: float  # the arm's underside over the keyboard's underside: the bottom sheet's thickness at most
    arm: float = 0.8  # the arm's thickness (two 0.4 lines)
    reach: float = 1.8  # the pocket's depth, about (user, Dec 22)
    stem: float = 2.4  # along y: stem and arm 4.2, the opening 5.0 at least

    @property
    def mark(self) -> str:
        return f"{round(self.thick * 10)} {round(self.floor * 10)}"

    def profile(self) -> Face:
        """Its outline in the print's XY (see the module docstring)."""
        s, f, a, r = self.stem, self.floor, self.arm, self.reach
        pts = ((-s - HANDLE_FRONT, -HANDLE_DEPTH), (HANDLE_REAR, -HANDLE_DEPTH), (HANDLE_REAR, 0), (0, 0), (0, f), (r, f), (r, f + a),
               (-s, f + a), (-s, 0), (-s - HANDLE_FRONT, 0))  # fmt: skip
        return Face(Wire.make_polygon([(u, v, 0) for u, v in pts], close=True))

    def printed(self) -> Part:
        """As it prints: the profile on the bed, `thick` high, its marking grooved into the handle's top."""
        body = extrude(self.profile(), amount=self.thick)
        u = (HANDLE_REAR - self.stem - HANDLE_FRONT) / 2
        text = Pos(u, -HANDLE_DEPTH / 2, self.thick) * Text(self.mark, MARK[0], align=(Align.CENTER, Align.CENTER))
        return Part((body - extrude(text, amount=-MARK[1])).clean().wrapped)


SAMPLES = tuple(HookSample(t, f) for t in (1.0, 1.2) for f in (0.3, 0.5, 0.7, 0.9))
TALL = tuple(HookSample(t, f) for t in (1.0, 1.2) for f in (1.2, 1.4, 1.6, 1.8, 2.0))  # 2.0, 2.2, 2.4, 2.6, 2.8 high
GAP = 4.0  # between the samples on the plate


def sample_plate(samples=SAMPLES) -> Compound:
    """The samples side by side as they print (a row along x, each one's handle on the bed)."""
    out, x = [], 0.0
    for s in samples:
        part = s.printed()
        b = part.bounding_box()
        part = Pos(x - b.min.X, 0, 0) * part
        part.label = f"hook sample {s.mark}"
        out.append(part)
        x += b.size.X + GAP
    return Compound(children=out)


# %% The hook
@dataclass(frozen=True)
class Hook:
    thick: float = 1.0  # x (user, Dec 23: 1.2 jams)
    floor: float = 1.0  # the arm's underside over the keyboard's (user, Dec 23: 0.9 to 1.2)
    arm: float = 0.8
    reach: float = 1.8  # the samples'
    stem: float = 2.2  # along y: the samples' 2.4, 0.2 less for `clear`
    clear: float = 0.5  # the stem's rear in front of the opening's rear end, the keyboard in its place
    foot: tuple[float, float, float] = (4.0, 8.0, 2.0)  # x, y, z
    snap: str = "M"


HOOK = Hook()


def hooks(places: dict[int, tuple[float, float]], opening: float, hook: Hook = HOOK) -> tuple[BarSpec, ...]:
    """A hook in each hole (its number: x of its middle, y of its opening's front end, in K), `opening` long."""
    from snapshroom import SnapPin, SnapSocket, lying_bed, mate_location

    bed = -lying_bed(SnapPin(hook.snap).p)  # the pin's axis over the bed as it prints
    arms, down, up = (0.0, 1.0, 0.0), (0.0, 0.0, -1.0), (0.0, 0.0, 1.0)
    place, beta = mate_location((0, 0, 0), insert=down, print_up=up, arm_dir=arms)
    off = (place * SnapSocket(hook.snap, beta).block()).bounding_box().center()  # BarSpec.snaps: the socket's block's middle
    (fx, fy, fz), top = hook.foot, -KEYBOARD.floor
    out = []
    for n, (x, y) in places.items():
        side, rear = x - hook.thick / 2, y + opening - hook.clear  # the face on the bed; the stem's rear, the arm's root
        px, py, z = side + bed, rear + hook.clear, hook.floor + hook.arm
        foot = box("foot", side, py - fy / 2, side + fx, py + fy / 2, top - fz, top)
        out.append(BarSpec(
            "keyboard",
            name=f"keyboard: hook {n}",
            blocks=(foot, box("stem", side, rear - hook.stem, side + hook.thick, rear, top - 0.1, z),
                    box("arm", side, rear - 0.1, side + hook.thick, rear + hook.reach, hook.floor, z)),
            cuts=(box("the pin's flat", side - 5.0, py - 5.0, side, py + 5.0, top - fz - 10.0, top - fz + 0.1),),
            pocket=(box("its pocket", side - BAR_GAP, py - fy / 2 - BAR_GAP, side + fx + BAR_GAP, py + fy / 2 + BAR_GAP, top - fz, top + 0.1),),
            pry=(box("notch", side + 0.5, py + fy / 2, side + fx - 0.5, py + fy / 2 + 1.5, top - fz - 0.6, top + 0.1),),
            snaps=((px + off.X, py + off.Y, top - fz),),
            snap=hook.snap,
            arms=arms,
            socket="case",
            print_up=(1.0, 0.0, 0.0),
        ))  # fmt: skip
    return tuple(out)


# %% Preview
# Preview: the samples as they print
if __name__ == "__main__":
    from ocp_vscode import show

    plate, tall = sample_plate(), sample_plate(TALL)
    show(plate, Pos(0, 25, 0) * tall, names=["hook samples", "tall hook samples"])
    for s in SAMPLES + TALL:
        print(f"{s.mark}: thick {s.thick}, floor {s.floor}, arm {s.arm}, reach {s.reach}, stem {s.stem}; hook {s.stem + s.reach:.1f} long, {s.floor + s.arm:.1f} high")

# %% Export
# Export into 3D-models/tests/E480 (STEP and 3MF): print flat as they lie
if __name__ == "__main__":
    from cad_tools import export

    from rethink_case import TESTS

    print(export(plate, TESTS / "E480" / "E480_hook_samples", formats=("step", "3mf")))
    print(export(tall, TESTS / "E480" / "E480_hook_samples_tall", formats=("step", "3mf")))
