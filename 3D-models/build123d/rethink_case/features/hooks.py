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

Hook: the real one, a part of its own (hooks(): a BarSpec each, all alike): the sample's stem and arm on a foot in a pocket of
the case, the foot's top level with the case under the plate, a SnapShroom M pin on the foot's side, along X (user, Dec 23, 2026:
the hooks are there against lifting, so the pin goes in sideways, beta 0: lifted, it bears on the case over it, across the
pin; till then it stood under the foot and a lift pulled it straight out). In: down into the pocket `slide` left of its place
(-X), then to the right till it clicks. The pocket stays open that far beside it, under the keyboard. The pin's middle in y is
the arm's: a lift doesn't turn the foot about the pin. Out: a screwdriver in the notch between the foot and the case on the
pin's side, all along the foot's top and down to just over the pin (`notch`; user, Dec 24, 2026: till then 2.6 long at the rear
end, 1.5 deep). Printed lying on its left side: the hook's profile in the layers, the pin standing up, whole (no flat). The
socket's arms bend along Y. `clear`: how the hook sits in the hole's opening along y, the same room at every place it could
touch: in front of it with the keyboard pushed back, behind it where the keyboard ends, and at the arm's tip as the keyboard
drops over it.

BarHook: the same hook held by a bar (user, Dec 23, 2026: the holes over the battery's and the control board's bars), no snap
fit. Its foot (`bar_foot`) lies inside the bar, a lip of the bar (`lip`) over it: the bar holds it down, the case holds it in
the bar. bar_hook() the part, bar_room() its room in the bar:
    from the front   a T-shaped slot open at the bar's front edge: the hook slides in before the bar goes in, the case's
                     wall in front of the bar keeps it there. The bar's underside stays closed under it (it can't come
                     down on the FFC cables under the bar: user)
    from below       a pocket in the bar's underside, a slit for stem and arm; the case under it keeps it up (bar_rest())
Printed lying on its other side (+X), its foot to the left (-X) of the stem: all three alike, not the same as Hook.

Cells: Setup → The samples → The hook → The hook in a bar → Preview → Export. The last two run only when you run THIS file.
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
from rethink_case.keyboard import Prism, box  # noqa: E402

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
    foot: tuple[float, float, float] = (2.4, 8.0, 6.85)  # x: thin, the pin close to the stem (user, Dec 24: a little thicker for the
    # longer notch, 2.0 till then); y; z: its underside at -6.9, 9 layers of case under it (the E480's; 6.45 and 11 till Dec 24:
    # the pin 0.4 lower for the deeper notch)
    pin_up: float = 2.4  # the pin's axis over the foot's underside (the socket's mouth, Ø4.42, a layer over the pocket's floor: at 2.2 it
    # cut 0.01 into it, a sliver): about 1.9 of case over its socket's room
    slide: float = 3.8  # in from the side: the pin is 3.5 long
    notch: tuple[float, float] = (0.8, 2.2)  # x, z: in the foot's face with the pin, its whole width in y (user, Dec 24): 1.6 of foot
    # beside it (1.0 till then); the pin's root starts 0.14 under it
    snap: str = "M"


HOOK = Hook()


def hooks(places: dict[int, tuple[float, float]], opening: float, hook: Hook = HOOK) -> tuple[BarSpec, ...]:
    """A hook in each hole (its number: x of its middle, y of its opening's front end, in K), `opening` long."""
    from snapshroom import SnapSocket, mate_location

    arms, right, up = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
    place, beta = mate_location((0, 0, 0), insert=right, print_up=up, arm_dir=arms)
    off = (place * SnapSocket(hook.snap, beta).block()).bounding_box().center()  # BarSpec.snaps: the socket's block's middle
    (fx, fy, fz), (nx, nz), top = hook.foot, hook.notch, -KEYBOARD.floor
    out = []
    for n, (x, y) in places.items():
        side, rear = x - hook.thick / 2, y + opening - hook.clear  # the face on the bed; the stem's rear, the arm's root
        face, py, z = side + fx, rear + hook.reach / 2, hook.floor + hook.arm  # the face with the pin
        y0, y1 = py - fy / 2, py + fy / 2
        out.append(BarSpec(
            "keyboard",
            name=f"keyboard: hook {n}",
            blocks=(box("foot", side, y0, face, y1, top - fz, top), box("stem", side, rear - hook.stem, side + hook.thick, rear, top - 0.1, z),
                    box("arm", side, rear - 0.1, side + hook.thick, rear + hook.reach, hook.floor, z)),
            cuts=(box("notch for a screwdriver", face - nx, y0 - 1.0, face + 1.0, y1 + 1.0, top - nz, top + 0.1),),
            pocket=(box("its pocket", side - hook.slide - BAR_GAP, y0 - BAR_GAP, face, y1 + BAR_GAP, top - fz, top + 0.1),),  # none at the pin's face
            snaps=((face, py + off.Y, top - fz + hook.pin_up + off.Z),),
            snap=hook.snap,
            arms=arms,
            socket="case",
            insert=right,
            lifts=False,  # it comes out to the left, then up
            print_up=right,
        ))  # fmt: skip
    return tuple(out)


# %% The hook in a bar
@dataclass(frozen=True)
class BarHook(Hook):
    bar_foot: tuple[float, float, float, float] = (4.0, 6.35, 3.0, 1.2)  # x; y in front of the arm's root, y behind it; z
    lip: float = 1.2  # the bar over the foot (6 layers): what the keyboard pulls on
    play: float = 0.05  # over the foot
    side: float = 0.15  # beside the stem in its slit

    def at(self, place: tuple[float, float], opening: float) -> tuple[float, float, float, float]:
        """x of its right face (on the bed), y of the arm's root, z of the foot's underside and top, for a hole at `place`."""
        top = -KEYBOARD.floor - self.lip - self.play
        return place[0] + self.thick / 2, place[1] + opening - self.clear, top - self.bar_foot[3], top

    def front(self, place: tuple[float, float], opening: float) -> float:
        """y of its foot's front end."""
        return self.at(place, opening)[1] - self.bar_foot[1]


BAR_HOOK = BarHook()


def bar_hook(n: int, bay: str, place: tuple[float, float], opening: float, hook: BarHook = BAR_HOOK) -> BarSpec:
    """The hook for hole n, held by the bar of `bay`."""
    x, rear, z0, z1 = hook.at(place, opening)
    w, ahead, behind, _ = hook.bar_foot
    top = hook.floor + hook.arm
    foot = box("foot", x - w, rear - ahead, x, rear + behind, z0, z1)
    return BarSpec(
        bay,
        name=f"keyboard: bar hook {n}",
        blocks=(foot, box("stem", x - hook.thick, rear - hook.stem, x, rear, z1 - 0.1, top), box("arm", x - hook.thick, rear - 0.1, x, rear + hook.reach, hook.floor, top)),
        pocket=(foot,),  # inside the bar's own: nothing more
        print_up=(-1.0, 0.0, 0.0),
    )


def bar_room(place: tuple[float, float], opening: float, front: float | None = None, hook: BarHook = BAR_HOOK) -> tuple:
    """What the bar loses for the hook: `front` (y): from the bar's front edge there; None: from below."""
    x, rear, z0, z1 = hook.at(place, opening)
    (w, ahead, behind, _), g, s, up = hook.bar_foot, BAR_GAP, hook.side, z1 + hook.play
    if front is not None:
        y0, slit0, slit1, low = front - 1.0, front - 1.0, rear + g, z0 - 0.15  # its ceiling as the bar prints: a bridge
    else:
        y0, slit0, slit1, low = rear - ahead - g, rear - hook.stem - g, rear + hook.reach + g, z0 - 10.0
    return (box("the hook's foot", x - w - g, y0, x + s, rear + behind + g, low, up), box("the hook's stem", x - hook.thick - s, slit0, x + s, slit1, up - 0.1, 1.0))


def bar_rest(place: tuple[float, float], opening: float, floor: float, right: float, hook: BarHook = BAR_HOOK) -> Prism:
    """The case under a hook that went into its bar from below: up from the bar's pocket's floor (`floor`) to the foot, not
    past x `right` (another room starts there)."""
    x, rear, z0, _ = hook.at(place, opening)
    w, ahead, behind, _ = hook.bar_foot
    return box("rest under the hook", x - w + BAR_GAP, rear - ahead + BAR_GAP, min(x - BAR_GAP, right), rear + behind - BAR_GAP, floor - 0.1, z0 - 0.05)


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
