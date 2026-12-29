"""Legs (user, Dec 16, sketch "Legs"; Dec 17: plan H): what the case stands on, shared by every keyboard.

    Strip       silicone (cast; TPU gave no grip, user Dec 17), front and rear (the case flat, 0°). A bar under
                the case with a tab at each end: the tabs go into rooms over a lip of the case (they hold the ends
                down), hooks along the slot's mouth squeeze it (it has no cutouts for them). Put in by bending:
                bowed, both tabs in, pressed flat. Its mold: Strip.mold() (its face on the cavity's floor).
    FoldingLeg  PETG with a silicone cap, at the rear corners: folded it lies in a pocket in the underside (flush);
                open it stands `past` degrees past square to the underside (the foot behind the hinge), on a stop:
                the case's weight presses it onto the stop, not shut. Its hinge: a straight peg on each of two
                spring arms (the slots beside them) in holes in the pocket's walls; it goes in at an angle, one peg
                first, and the arms share the other's bend (each slot takes half a peg). The click: the middle's round end (the shoe) hangs on a thin wall
                across x and gives along the leg; a ridge on its tip rides an arc about the axis in the pocket's
                rear-top corner (as wide as the pocket: its overhangs are lines from wall to wall) and drops into a notch in the rear face (closed) or the ceiling (open: `notch_past` beyond, so
                it pushes the leg onto its stop and nothing rocks). A scoop in
                front of the pocket for a finger to open it. The cap is cast onto a tenon at the foot, all round it
                (its mold: FoldingLeg.mold()).
    Legs        where a case's strips and folding legs go (H2): the front strips behind its front face, the rear
                strips and the legs where it gives them, in K. The case cuts their negatives (Case.legs_negatives)
                and places the parts (Case.strips, Case.folding_legs).
    coupon()    a block of case with one pocket and one strip's slot, both as tight as in the case: a test print.
    STRIP, FOLDING_LEG  the ones every case uses (user, Dec 21: other keyboards hopefully the same): exported from here.

Cells: Setup → The strip → The folding leg → The legs in a case, the coupon → Preview → Molds → Export. The last three run
only when you run THIS file.

Why the pegs are straight and the leg goes in pinched (Dec 17, the coupon printed): the first pegs (1.0 in, the
end chamfered 0.5) and the lead-in under each hole (0.5) did the camming together, 0.5 of each peg straight: a wobble
that bent an arm 0.5 put the chamfer on the hole's edge, and pulled the leg out (user: "the leg just removes pegs from
the hole and falls out"). A straight peg (1.3 in) can't be cammed in by a lead-in: the lead-in would reach into the
hole and cam it out the same way. So the lead-in stayed small, a ledge between it and the hole, and the hand did the
rest. Pulled down, a peg meets a whole round hole: no force along x, it stays. Since the leg goes in at an angle (third
coupon, Dec 17) there's no lead-in at all (`lead` 0; user, Dec 19, the third coupon printed: not needed).

Why each slot takes only half a peg (user, Dec 17, the second coupon: still too easy in and out, at an angle most):
pulled along x, the far peg bottoms in its hole, its arm bends into its slot and the near peg slides out: one arm's
stiffness was all that held it (slots 1.6 for pegs 1.3). Going in at an angle (as Logitech's legs do), the first peg
goes into its hole without bending; the leg then shifts towards it, bending that arm in, and the other arm bends the
rest: half a peg each. With slots that take only that, a pull along x frees no peg until both arms bend, and the arms
can be thicker for the same strain.

Why the cap is cast on (Dec 17): the TPU pad on beam interlocking peeled off (too little to interlock), and silicone
bonds to nothing. Cast onto a tenon it has to be held by shape alone.

How the tenon holds it (user, Dec 21, the first caps cast: good, but a cap's short edges lift easily, more force would
tear it). Three things, each against one way off:
    head     the tenon's end wider than its neck (a hammer's head, in the layers' plane: its strongest way): the cap's
             short sides are 2.2 thick behind its ears, not a 1.0 skin
    slot     one hole through it, back to the bottom of the tuck: the cap's two faces are joined through it
    tuck     a groove round the tenon's root, under a lip of the leg's own skin: the cap's rim is buried in it, no edge
             to get under
The foot is `foot_out` thicker than the rest (into the pocket) for it, and longer.

One slot, not two windows (Dec 21, the second look; user: the old cap tore where the silicone went through, the windows
2.2 x 1.7 each may too; the PETG beside them 1.4 and 1.6 wide, 2.5 is better for wave overhangs). What holds is the
silicone's section in the hole: 7.5 mm² in the two windows; 16.5 with both 3.75 long (back to the tuck's bottom, as the
user asked), the walls as thin as before; 14.3 in one slot with 2.5 of PETG on each side. One slot has no thin wall in its
middle, half as many edges for a tear to start at, and fills easier.

The mold (user, Dec 21, after the chimney mold, never printed): it opens towards the leg's outer face (the underside's,
folded): the leg lies in it upside down from how it prints, that face level with the mold's flat top. The silicone is poured
into the slot and round the tenon from above, the air leaves upwards, and a blade drawn over the top cuts the excess off
before it sets, as with the strips' mold. The scraped face is the one that matters least. So the cap is flush with the leg
there, and its edges there are sharp (a round would hang over the cavity); all its others are rounded, the tip's too.

The sole is cut to lie flat on the desk when the leg is open, all of it on the desk (the first cap stood on a rounded edge).

Why the click is where it is (Dec 17): the hinge's axis is half the leg's thickness over the underside, so the
leg's sides and faces away from the axis are outside the case when it's open; the round end stays in the case at
every angle. A bump there pushes along the leg: the shoe must give that way (a wall across x, user Dec 17), which
also prints flat (the wall stands on the bed, bends in the layers' plane). A first try (Dec 17) put a small ridge
on the pegs' ends: too small (user).

Frames: each is built in its own frame on the case's underside, U: origin on the underside, x and y along K's X
and Y (y to the rear), z up into the case. A strip's origin: its slot's middle, the strip along x. A leg's: under
its hinge's axis (x: the pocket's middle); the axis along x, a leg folded points to -y (the hinge at its rear end).
The case places them (H2); the coupon here.
"""

# %% Setup
import math
import sys
from dataclasses import dataclass
from pathlib import Path

LIB = Path(__file__).resolve().parents[1]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

from build123d import Align, Axis, Box, Compound, Cone, Cylinder, Location, Part, Plane, Polyline, Pos, RectangleRounded, Rot, extrude, fillet, make_face  # noqa: E402

BELOW = 1.0  # a negative goes this far under the underside: it opens the underside cleanly
_MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def _box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part:
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=_MIN)


def _rounded_box(hx: float, hy: float, r: float, z0: float, z1: float) -> Part:
    """A box -hx..hx, -hy..hy, z0..z1, its upright edges rounded r (0: sharp)."""
    if r <= 0:
        return _box(-hx, hx, -hy, hy, z0, z1)
    return Pos(0, 0, z0) * extrude(RectangleRounded(2 * hx, 2 * hy, r), amount=z1 - z0)


def _rod(axis: str, radius: float, a0: float, a1: float, at: tuple[float, float, float] = (0, 0, 0)) -> Part:
    """A cylinder along K's axis "x", "y" or "z" from a0 to a1 (along it), through `at` (the other two)."""
    turn = {"x": Rot(0, 90, 0), "y": Rot(-90, 0, 0), "z": Rot()}[axis]
    mid = [*at]
    mid["xyz".index(axis)] = (a0 + a1) / 2
    return Pos(*mid) * turn * Cylinder(radius, a1 - a0)


# %% The strip
@dataclass(frozen=True)
class Strip:
    """A TPU strip and its slot (see the module docstring). Its section is the user's (Dec 16): under the USB-C's
    room 3.3 of case = a lip `inside` + the tabs' room `tab_h` + `over` + a ceiling `ceiling`."""

    length: float = 40.0  # under the case, along x (the slot's mouth)
    width: float = 6.0
    inside: float = 1.4  # in the mouth: the lip's thickness (the user: the 2.9 split about in half)
    out: float = 1.0  # under the underside
    tab: float = 3.0  # each tab past the mouth's end
    tab_h: float = 1.4  # a tab's thickness
    over: float = 0.1  # the tabs' room over them (the user: 0.1)
    ceiling: float = 0.4  # at least this much case over the tabs' room (the user: 2 layers; checked in the case)
    end_gap: float = 0.2  # the tabs' room longer than the tabs, each end
    side_gap: float = 0.0  # the tabs' room wider than the strip, each side (user, Dec 17: no step, the strip has none: 0)
    mouth_gap: float = 0.1  # the mouth longer than the strip, each end
    hook: float = 0.3  # a hook's reach into the TPU, each side
    hook_h: float = 0.9  # its height from the underside: a lead-in up to it, then a flat top (the barb)
    hook_w: float = 2.0  # along x
    hook_pitch: float = 15.0  # about this far apart along the strip
    corner: float = 1.0  # its corners and its tabs', seen from below, rounded (user, Dec 21: small fillets); the mouth's too

    @property
    def room_top(self) -> float:
        """The tabs' room's ceiling over the underside."""
        return self.inside + self.tab_h + self.over

    @property
    def needs(self) -> float:
        """The case's thickness the strip needs (its room and the ceiling over it)."""
        return self.room_top + self.ceiling

    def hooks_x(self) -> list[float]:
        n = max(1, round(self.length / self.hook_pitch))
        return [-self.length / 2 + (i + 0.5) * self.length / n for i in range(n)]

    def part(self) -> Part:
        """The strip in U, in its slot."""
        half = self.length / 2
        body = _rounded_box(half, self.width / 2, self.corner, -self.out, self.inside)
        return body + _rounded_box(half + self.tab, self.width / 2, self.corner, self.inside, self.inside + self.tab_h)

    def hooks(self) -> Part:
        """The hooks (case left standing in the mouth), in U."""
        found = []
        w = self.width / 2
        for side in (1, -1):
            section = make_face(Polyline((side * w, 0), (side * (w - self.hook), self.hook_h), (side * w, self.hook_h), close=True))
            plane = Plane((0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))  # its x = U's y, its y = U's z
            prism = extrude(plane * section, amount=self.hook_w / 2, both=True)
            found += [Pos(x, 0, 0) * prism for x in self.hooks_x()]
        return Part(Part.fuse(*found).wrapped) if len(found) > 1 else found[0]

    def negative(self) -> Part:
        """What the case loses, in U: the mouth (less the hooks) and the tabs' room."""
        half = self.length / 2 + self.mouth_gap
        mouth = _rounded_box(half, self.width / 2, self.corner, -BELOW, self.inside)
        room_half = self.length / 2 + self.tab + self.end_gap
        w = self.width / 2 + self.side_gap
        room = _box(-room_half, room_half, -w, w, self.inside, self.room_top)
        return (mouth - self.hooks()) + room

    def printed(self) -> Part:
        """As it prints: the tabs down (the long plate on the bed, nothing hangs), on the bed, centered."""
        part = Rot(180, 0, 0) * self.part()
        bb = part.bounding_box()
        return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part

    def mold(self, n: int = 5, floor: float = 1.2, side: float = 3.0, apart: float = 3.0) -> Part:
        """An open mold for n strips, as it prints (on the bed, open up). Each cavity is the strip as it lies in the
        case: its face on the desk on the cavity's floor (a top surface of the print: iron it, the face copies it), the
        tabs up at the brim: no undercut, it pours and comes out straight; the poured top is the tabs' back, in the
        case (user, Dec 17: the first mold, tabs down under shelves, the worst way round)."""
        cavity = Pos(0, 0, -(self.inside + self.tab_h)) * self.part()  # the tabs' back at z 0, its face down
        depth = self.out + self.inside + self.tab_h
        pitch = self.width + apart
        half_x = self.length / 2 + self.tab + side
        half_y = (n - 1) * pitch / 2 + self.width / 2 + side
        block = _box(-half_x, half_x, -half_y, half_y, -depth - floor, 0)
        for i in range(n):
            block -= Pos(0, (i - (n - 1) / 2) * pitch, 0) * cavity
        return Pos(0, 0, depth + floor) * block


# %% The folding leg
@dataclass(frozen=True)
class FoldingLeg:
    """A folding leg and its pocket (see the module docstring). The leg's own frame L: the axis = L's x axis, the
    leg along -y, its thickness along z (-thick/2 .. thick/2; +z: its inner face, into the pocket when folded); L's
    y > 0 is its round end beyond the axis. Folded = L moved up by thick/2 (flush with the underside); open = L
    turned (90 + past)° about x first.

    Its parts along x: an arm, a slot, the middle, a slot, an arm. The arms carry the pegs (the hinge). The middle's
    round end is the shoe of the click (user, Dec 17): a ridge on its tip (L's +y, at z 0), the shoe hung on a thin
    wall across x (two slots from the sides, one each side of it), so it gives along y; the wall stands on the bed
    as the leg prints and bends in the layers' plane. In the case the pocket's rear-top corner is an arc about the
    axis over the ridge's width: the ridge rides on it (pressed `ride` in) and drops into a notch at closed (the
    pocket's rear face: the ridge points to the rear) and at open (its ceiling: the ridge points up).

    The foot: a tenon (see the module docstring: its head, slot, the tuck round its root), the silicone cap cast on
    it. The cap has the foot's outline less `cap_inset` at the sides and the inner face (that step is where the mold
    seals), flush with the leg's outer face, its sole cut to lie on the desk when open. Values: the T420's, printed and cast Dec 17..21, each with its reason."""

    span: float = 172.0  # the hinge's axis behind the front strips' middle line, along Y (the case's: Legs)
    tilt: float = 5.0  # degrees the open legs tilt the case (user, Dec 17: 3 to 6 is right; 5: the arms need the length)
    strip_out: float = 1.0  # the front strips under the underside (Strip.out): the desk is there at the front
    width: float = 13.3  # along x, without the pegs. The 17.75 from the CB's room to the side face less the pocket's walls
    # (user, Dec 17: all of it)
    thick: float = 5.0  # folded: flush with the underside, the axis half of it over it: 0.9 of wall under the holes
    past: float = 15.0  # open: degrees past square to the underside (user, Dec 21: "fold out more"; it was 7). On the desk
    # it leans past + tilt from plumb (the case leans back too): 20°, was 12: the weight pushes it onto its stop
    foot_out: float = 0.5  # the foot this much thicker, into the pocket (user, Dec 21: more room for the silicone)
    foot_back: float = 3.0  # that far behind the shoulder too, then 45° down
    cap: float = 1.4  # silicone under the tenon (at the sole, square to it)
    cap_wall: float = 1.0  # over the tenon's inner face and round its head
    cap_inset: float = 0.3  # (0.15 till Dec 23, 2026: too small a step, the leg was pushed past it) the cap's outline inside the leg's, at the sides and the inner face: the step the mold seals on
    cap_out: float = 1.2  # the cap over the tenon's outer face (user, Dec 17, second coupon: silicone won't stick to PETG,
    # the tenon all round in it): the tenon prints that far over the bed, on supports (printed(): the enforcer)
    cap_edge: float = 1.0  # its edges rounded, the tip's too (user, Dec 21; 0.5 and only along the leg before), but those of the
    # outer face: the mold is open there
    tenon: float = 4.2  # the tenon's length at its middle (its end parallel to the sole)
    neck: tuple[float, float] = (1.8, 1.1)  # behind its head: long, narrower than the head on each side
    slot_hole: tuple[float, float, float] = (2.5, 2.95, 0.0)  # the hole through it, from the tuck's bottom on: the PETG left on each side
    # (wide enough for wave overhangs), its far end this far past the shoulder, its corners' rounds (user, Dec 21: none; 1.0 before)
    tuck: tuple[float, float] = (0.8, 0.8)  # the groove round its root: deep (into the leg), the leg's skin over it (user, Dec 21:
    # 0.75 to 0.8, was 0.6; 0.8: 4 layers, 2 lines). Between skin and neck 0.35 of silicone at the inner face, 0.4 at the outer
    arm: float = 1.9  # a hinge arm's thickness along x. User, Dec 17: 1.5 too bendy; 2.0 till Dec 21 (longer pegs bend it more)
    slot: float = 1.1  # the slot inside each arm: half a peg and 0.1 (user, Dec 17: it goes in at an angle, one peg first, the
    # arms share the other's length; pulled along x, no peg comes out on one arm's bend)
    arm_end: float = 2.2  # the round end over the axis but for the ridge's width: its radius (Dec 23, 2026: 0.4 under the click's corner,
    # which goes over the arms too now; thick / 2 at the ridge)
    arm_edge: float = 0.4  # the arms' outer edges on the bed chamfered (Dec 23, 2026: the first layer spreads there; open, that edge is
    # between the pocket's walls and bent the arms in)
    arm_len: float = 11.1  # the slots from the axis towards the foot: bent `slot`, 2.5 % of strain (user, Dec 21: 0.4 to 0.8 shorter,
    # 1.5 of leg left between them and the tuck, was 1.1; 0.8 would be 2.7 %)
    peg: float = 3.0  # the pegs' diameter (user, Dec 17: 2.5 to 3)
    peg_in: float = 2.0  # a peg's end this far into the wall (user, Dec 21: slightly longer; 1.6 before)
    chamfer: float = 0.0  # a peg's end chamfered this much (user, Dec 21: none; 0.2 before)
    peg_flat: float = 0.6  # a peg's bottom as it prints cut flat this much (user, Dec 17: room for the wave overhang; since Dec 28, 2026 a support)
    spring: float = 1.0  # the click's wall across x, thick along y (user, Dec 17: H1's 1.0 the best)
    spring_slot: float = 0.8  # the slots each side of it (more than the ride)
    spring_web: float = 1.0  # where the wall joins the middle (one end) and the shoe (the other)
    ridge: float = 0.6  # the click's ridge: its radius (a rod along x on the shoe's tip)
    ridge_out: float = 0.45  # how far it stands out of the round end
    ridge_w: float = 5.0  # its length along x
    ride: float = 0.35  # how far the arc presses it in between the notches
    seat: float = 0.05  # in a notch it is still pressed in this much (no play)
    notch_past: float = 4.0  # degrees: the open notch this far past the open angle: the ridge sits on its near flank and
    # pushes the leg onto its stop (user, Dec 19, the third coupon: the open leg rocked; 0: centred)
    gap: float = 0.05  # the leg to the pocket's walls, each side
    gap_end: float = 0.3  # in front of the leg's farthest point (the foot's corner as it swings)
    gap_top: float = 0.4  # over the folded foot
    hole_top: float | tuple[float | None, float | None] | None = None  # the holes' teardrop roof cut flat this far over the axis (None: its
    # full point, 1.41 radii): where a room lies over a hole (the T420's right leg under the CB's room, Dec 22 to 23, 2026). A pair: the
    # hole towards the case's middle, the outer one (user, Dec 23, 2026: the full teardrop was better)
    hole_end: float = 0.15  # the hole's bottom past the peg's end (0.05 till Dec 23, 2026: more room for the open leg's arms)
    hole_gap: float = 0.05  # a hole's radius over the peg's (user, Dec 17: Ø3.2 too large)
    finger: tuple[float, float] = (10.0, 3.0)  # a scoop in front of the folded leg to open it (user, Dec 17): width, depth (45°)
    finger_round: float = 1.0  # the case's two edges where the scoop's sides meet the pocket's front, rounded (user, Dec 19)

    @property
    def axis_z(self) -> float:
        return self.thick / 2

    @property
    def open_angle(self) -> float:
        return 90.0 + self.past

    @property
    def lean(self) -> float:
        """Degrees the open leg leans past plumb on the desk; the sole is that far off square to the leg."""
        return self.past + self.tilt

    @property
    def middle_length(self) -> float:
        """From the axis to the sole along the leg's middle (z 0): open, the sole lies on the desk, `strip_out` under the
        underside at the front strips and falling away at `tilt` towards the rear."""
        p, t = math.radians(self.past), math.tan(math.radians(self.tilt))
        return (self.strip_out + self.axis_z + self.span * t) / (math.cos(p) - math.sin(p) * t)

    @property
    def reach(self) -> float:
        """Open: the sole's middle this far under the underside."""
        return self.middle_length * math.cos(math.radians(self.past)) - self.axis_z

    @property
    def length(self) -> float:
        """From the axis to its farthest end along it: the sole's edge at the outer face."""
        return self.middle_length + self.thick / 2 * math.tan(math.radians(self.lean))

    def _sole(self, up: float = 0.0) -> Plane:
        """The sole's plane (`up`: that far inside it), its z out of the leg, in L."""
        b = math.radians(self.lean)
        n = (0.0, -math.cos(b), math.sin(b))
        return Plane((0.0, -self.middle_length - up * n[1], -up * n[2]), x_dir=(1, 0, 0), z_dir=n)

    @property
    def foot_top(self) -> float:
        """The foot's inner face (L's z)."""
        return self.thick / 2 + self.foot_out

    @property
    def shoulder(self) -> float:
        """The tenon's root (L's y): the PETG's full outline ends there."""
        return -self.middle_length + self.cap / math.cos(math.radians(self.lean)) + self.tenon

    @property
    def wall(self) -> float:
        """The pocket's side walls' x (each side)."""
        return self.width / 2 + self.gap

    @property
    def depth(self) -> float:
        """The pocket's depth over the underside."""
        return self.thick + self.foot_out + self.gap_top

    @property
    def middle(self) -> float:
        """The middle's half width (between the slots)."""
        return self.width / 2 - self.arm - self.slot

    @property
    def ridge_r(self) -> float:
        """The ridge's top: its distance from the axis."""
        return self.thick / 2 + self.ridge_out

    @property
    def track_r(self) -> float:
        """The arc the ridge rides on: its distance from the axis."""
        return self.ridge_r - self.ride

    def pose(self, angle: float) -> Location:
        """L -> U, the leg turned `angle` degrees open (0 folded, open_angle open)."""
        return Pos(0, 0, self.axis_z) * Rot(angle, 0, 0)

    # --- the leg (in L)
    def _outline(self, y0: float, y1: float) -> Part:
        """The leg's body between y0 and y1 (y1 = 0: the round end over the axis added), its foot thicker."""
        h, w = self.thick / 2, self.width / 2
        body = _box(-w, w, y0, y1, -h, h)
        if self.foot_out > 0 and y0 <= self.shoulder + self.foot_back:
            a, o = self.shoulder + self.foot_back, self.foot_out
            section = make_face(Polyline((y0, h - 1.0), (y0, h + o), (a, h + o), (a + o, h), (a + o, h - 1.0), close=True))
            body += extrude(Plane.YZ.offset(-w) * section, amount=2 * w)
        return body + _rod("x", h, -w, w) if y1 >= 0 else body

    def _pegs(self) -> Part:
        x0, x1 = self.width / 2, self.wall + self.peg_in  # from the arm's face to the peg's end
        r, c = self.peg / 2, self.chamfer
        peg = _rod("x", r, x0 - 0.01, x1 - c)
        if c > 0:
            peg += Pos(x1 - c / 2, 0, 0) * Rot(0, 90, 0) * Cone(r, r - c, c)
        if self.peg_flat > 0:  # (user, Dec 17: more room for the wave overhang under it)
            peg -= _box(x0 - 1, x1 + 1, -r, r, -r - 1, -r + self.peg_flat)
        return peg + peg.mirror(Plane.YZ)

    @property
    def head(self) -> float:
        """The tenon's head's half width."""
        return self.width / 2 - self.cap_inset - self.cap_wall

    def _tenon(self) -> Part:
        """The PETG the cap is cast on, in L: the neck (from the tuck's bottom), the head, the slot; its end parallel to
        the sole, `cap` inside it."""
        z0, z1 = -self.thick / 2 + self.cap_out, self.foot_top - self.cap_inset - self.cap_wall
        (long, less), root, far = self.neck, self.shoulder + self.tuck[0] + 0.01, -self.length - 1.0
        tenon = _box(-self.head + less, self.head - less, far, root, z0, z1) + _box(-self.head, self.head, far, self.shoulder - long, z0, z1)
        beyond = self._sole(self.cap).location * Box(100, 100, 100, align=_MIN)  # out of the end's plane
        x0, x1, y0, y1, r = self.hole
        hole = Pos((x0 + x1) / 2, (y0 + y1) / 2, 0) * _rounded_box((x1 - x0) / 2, (y1 - y0) / 2, r, -self.thick, self.thick)
        return tenon - beyond - hole

    @property
    def hole(self) -> tuple[float, float, float, float, float]:
        """The slot through the tenon: x0, x1, y0, y1 (the tuck's bottom), its corners' radius, in L."""
        wall, far, r = self.slot_hole
        x = self.head - self.neck[1] - wall
        return -x, x, self.shoulder - far, self.shoulder + self.tuck[0], r

    def _tuck(self) -> Part:
        """The groove round the tenon's root, under the leg's skin (the tenon not taken away), in L."""
        deep, skin = self.tuck
        w = self.width / 2 - skin
        return _box(-w, w, self.shoulder - 0.01, self.shoulder + deep, -self.thick / 2 + skin, self.foot_top - skin)

    def _cap_outline(self, over: float = 0.0) -> Part:
        """The cap's outline (the mold's cavity), in L, from the shoulder to the sole: the foot's less `cap_inset`, flush at
        the outer face (`over`: that much past it, for the cavity), all other edges rounded but the shoulder's."""
        w = self.width / 2 - self.cap_inset
        solid = _box(-w, w, -self.length - 10.0, self.shoulder, -self.thick / 2 - over, self.foot_top - self.cap_inset)
        solid -= self._sole().location * Box(100, 100, 100, align=_MIN)
        inner = solid.faces().sort_by(Axis.Z)[-1]
        sole = solid.faces().sort_by(Axis.Y)[0]
        edges = [e for e in inner.edges() if e.center().Y < self.shoulder - 0.01]
        edges += [e for e in sole.edges() if abs(e.center().X) > w - 0.01]
        return Part(fillet(edges, self.cap_edge).wrapped)

    def _slots(self) -> Part:
        """The arms' slots and the click's two slots (the wall between them), all through the leg."""
        h, found = self.thick, []
        for side in (1, -1):
            xm = side * (self.width / 2 - self.arm - self.slot / 2)
            cut = _box(xm - self.slot / 2, xm + self.slot / 2, -self.arm_len, h, -h, h)
            cut += _rod("z", self.slot / 2, -h, h, (xm, -self.arm_len, 0))
            found.append(cut)
        m, s, t, web = self.middle, self.spring_slot, self.spring, self.spring_web
        # in front of the shoe, open to the left arm's slot: the shoe hangs on the wall's right end
        found.append(_box(-m - 0.5, m - web, -s, 0, -h, h))
        # in front of the wall, open to the right arm's slot: the wall hangs on the middle at its left end
        found.append(_box(-m + web, m + 0.5, -2 * s - t, -s - t, -h, h))
        return Part.fuse(*found)

    def _ridge(self) -> Part:
        return _rod("x", self.ridge, -self.ridge_w / 2, self.ridge_w / 2, (0, self.ridge_r - self.ridge, 0))

    def plain(self) -> Part:
        """The leg's PETG without its pegs and ridge (what must never meet the case)."""
        return (self._outline(self.shoulder, 0) - self._slots() - self._tuck() - self._arm_trims()) + self._tenon()

    def body(self) -> Part:
        """The leg's PETG, in L: the body less the slots, the ridge, the pegs, the tenon."""
        return self.plain() + self._ridge() + self._pegs()

    def _arm_trims(self) -> Part:
        """What the arms lose, in L: the round end but the ridge's width down to `arm_end`, their outer edges on the bed."""
        h, w, c, found = self.thick / 2, self.width / 2, self.arm_edge, []
        a = self.ridge_w / 2 + 0.25
        for s in (1, -1):
            x0, x1 = sorted((s * a, s * (w + 1.0)))
            found.append(_box(x0, x1, 0.0, h + 1.0, -h - 1.0, h + 1.0) - _rod("x", self.arm_end, x0 - 1.0, x1 + 1.0))
            edge = make_face(Polyline((s * (w + 0.01), -h - 0.01), (s * (w - c), -h - 0.01), (s * (w + 0.01), -h + c), close=True))
            found.append(Pos(0, 0.01, 0) * extrude(Plane.XZ * edge, amount=self.arm_len))
        return Part.fuse(*found)

    def cap_part(self) -> Part:
        """The silicone cap as cast on the tenon (in its slot and the tuck too), in L."""
        return (self._cap_outline() + self._tuck()) - self._tenon()

    def printed(self, cap: bool = False) -> dict[str, Part]:
        """As it prints: flat, its outer face (the underside's, folded) on the bed: "part" (PETG) and "supports" (the
        enforcers under the tenon, not into the tuck: that bridges, and under the pegs: user, Dec 28, 2026, no wave overhangs any more), or with `cap` the cap printed with it ("cap": TPU on
        the second filament, user Dec 17: until the silicone comes)."""
        lift = Pos(0, self.length / 2, self.thick / 2)
        if cap:
            return {"part": lift * self.body(), "cap": lift * self.cap_part()}
        z0 = -self.thick / 2 + self.cap_out
        under = _box(-self.head, self.head, -self.length, self.shoulder - 0.4, -self.thick / 2, z0 + 0.5)
        under -= self._sole(self.cap).location * Box(100, 100, 100, align=_MIN)
        r, x0, x1 = self.peg / 2, self.width / 2, self.wall + self.peg_in
        pegs = [_box(*sorted((s * x0, s * x1)), -r, r, -self.thick / 2, -r + self.peg_flat + 0.5) for s in (1, -1)]
        return {"part": lift * self.body(), "supports": lift * Part.fuse(under, *pegs)}

    MOLD_GAP = 0.1  # the bed the leg lies in, each side
    MOLD_PEG = 0.05  # the pegs' slots, each side along the leg: they set how far in it lies
    MOLD_LEAD = 0.8  # the edge the click's ridge comes in over, chamfered
    MOLD_REAR = 2.5  # the wall behind the ridge
    MOLD_PUSH = 6.0  # the hole under each leg to push it out by: its diameter
    MOLD_FLOOR = 1.2

    def in_mold(self) -> Location:
        """L -> the mold's frame (see mold()): the leg on its inner face, its outer face up, level with the mold's top (z 0),
        its foot to +y."""
        return Pos(0, 0, -self.thick / 2) * Rot(180, 0, 0)

    def mold(self, n: int = 2, side: float = 4.5) -> Part:
        """An open mold to cast the caps on n legs beside each other, as it's used and as it prints (open up, its top at
        z 0). Each leg lies in its bed, upside down from how it printed, pushed towards its foot until its shoulder meets
        the cavity's step (`cap_inset`): it seals there. Pressed straight down: its pegs go into slots, they alone set how far
        in it lies (user, Dec 23, 2026: the two ribs that held it wore off, and it could be pushed past the step), and the
        click's ridge snaps into a notch in the wall behind the round end, as in the case: it stays down. Pour into the
        slot and round the tenon, draw a blade over the top along x. Cured, push the leg out through the hole under it."""
        to = self.in_mold()
        pitch = 2 * (self.wall + self.peg_in) + 2.5  # the pegs of two legs beside each other, a wall between them
        g, w, h, y0 = self.MOLD_GAP, self.width / 2, self.thick / 2, self.shoulder
        a = y0 + self.foot_back + self.foot_out + 0.4  # the thicker foot ends there: 0.4 more, to push the leg along
        top = -h - 1.0  # past the mold's top
        bed = _box(-w - g, w + g, y0, a, top, self.foot_top + g) + _box(-w - g, w + g, a - 0.1, self.track_r, top, h)
        # the click: the wall behind the round end `ride` into the ridge's way, its top edge chamfered, a notch 0.05 deeper
        # than the ridge lies (it pulls the leg onto the floor)
        rw, lead = self.ridge_w / 2 + 0.3, self.MOLD_LEAD
        bed += _rod("x", self.ridge, -rw, rw, (0, self.ridge_r - self.seat - self.ridge, 0.05))
        edge = make_face(Polyline((self.track_r - 0.01, -h - 1.0), (self.track_r + lead + 1.0, -h - 1.0), (self.track_r - 0.01, -h + lead), close=True))
        bed += extrude(Plane.YZ.offset(-rw) * edge, amount=2 * rw)
        r = self.peg / 2
        bed += _box(-self.wall - self.peg_in - 0.3, self.wall + self.peg_in + 0.3, -r - self.MOLD_PEG, r + self.MOLD_PEG, top, r + 0.1)
        bed += _rod("z", self.MOLD_PUSH / 2, 0, 20, (0, y0 / 2 - 0.5, 0))  # between the spring's slots and the shoulder
        hollow = to * (self._cap_outline(over=1.0) + bed)
        hx = (n - 1) * pitch / 2 + w + side
        block = _box(-hx, hx, -self.track_r - lead - self.MOLD_REAR, self.length + side, -self.thick - self.foot_out - g - self.MOLD_FLOOR, 0)
        for i in range(n):
            block -= Pos((i - (n - 1) / 2) * pitch, 0, 0) * hollow
        return block

    def mold_printed(self, n: int = 2) -> Part:
        """The mold as it prints: open up, on the bed, centered."""
        mold = self.mold(n)
        bb = mold.bounding_box()
        return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * mold

    # --- the pocket (in U)
    def _stop_cut(self) -> Part:
        """What lies behind the stop: the plane the open leg's outer face lies on."""
        t = math.radians(self.open_angle)
        m = (0.0, math.sin(t), -math.cos(t))  # the outer face's normal, open
        a = (0.0, 0.0, self.axis_z)
        origin = tuple(a[i] + self.thick / 2 * m[i] for i in range(3))
        plane = Plane(origin, x_dir=(1, 0, 0), z_dir=m)
        return plane * Box(100, 100, 100, align=_MIN)

    def _holes(self, left: bool = False) -> Part:
        r = self.peg / 2 + self.hole_gap
        inner, outer = self.hole_top if isinstance(self.hole_top, tuple) else (self.hole_top,) * 2
        found = []
        for side, roof in ((1, inner if left else outer), (-1, outer if left else inner)):
            x0, x1 = self.wall - 0.01, self.wall + self.peg_in + self.hole_end  # the hole's bottom past the peg's end
            hole = _rod("x", r, x0, x1, (0, 0, self.axis_z))
            # a teardrop's roof (the case prints on its bottom: the hole's top hangs otherwise)
            hole += Pos(0, 0, self.axis_z) * Rot(45, 0, 0) * _box(x0, x1, 0, r, 0, r)
            if roof is not None:
                hole -= _box(x0 - 1, x1 + 1, -5, 5, self.axis_z + roof, self.axis_z + 5)
            found.append(hole if side > 0 else hole.mirror(Plane.YZ))
        return found[0] + found[1]

    @property
    def TRACK(self) -> tuple[float, float]:
        """The arc's ends: degrees about the axis from U's +y towards +z (the ridge: 0 closed, open_angle open). Not lower:
        open, the leg's outer face lies on the stop further out than the arc under about -11°. Past the open notch."""
        return (-8.0, self.open_angle + self.notch_past + 12.0)

    def _sector(self, r: float, x: float) -> Part:
        """The sector of TRACK about the axis, radius r, x from -x to x (U)."""
        a0, a1 = (math.radians(a) for a in self.TRACK)
        steps = [a0 + (a1 - a0) * i / 10 for i in range(11)]
        rr = r / math.cos((a1 - a0) / 20)  # the polygon's chords outside the arc
        points = [(0.0, self.axis_z)] + [(rr * math.cos(a), self.axis_z + rr * math.sin(a)) for a in steps]
        wedge = extrude(Plane.YZ.offset(-x) * make_face(Polyline(*points, close=True)), amount=2 * x)  # YZ: its x = U's y
        return wedge & _rod("x", r, -x, x, (0, 0, self.axis_z))

    def _track(self) -> tuple[Part, Part]:
        """The click in the case: (what the case gains: the arc's corner, what it loses: inside the arc and the two
        notches), from wall to wall (user, Dec 23, 2026: only over the ridge's width it hung from the rear wall, and its
        layers curved round it: rough without wave overhangs. Now each layer's edge is a straight bridge across the pocket)."""
        x = self.wall
        corner = self._sector(10.0, x + 1.0) - self._sector(self.track_r, x + 1.0)
        # not where the open leg's body lies (the arms: its outer face on the stop, further out than the arc just under it)
        corner -= self.pose(self.open_angle) * _box(-x - 2, x + 2, -20.0, 0.0, -self.thick / 2, self.thick)
        # past square the arc dips to the folded leg's inner face: 0.1 over it there (Dec 21, open further than 100°)
        corner -= _box(-x - 1, x + 1, -20.0, 0.0, 0.0, self.thick + 0.1)
        inside = self._sector(self.track_r, x)
        centre = self.ridge_r - self.seat - self.ridge  # a notch: the ridge's rod, `seat` further in
        for angle in (0.0, self.open_angle + self.notch_past):  # the open one past the stop: the click pushes onto it
            inside += Pos(0, 0, self.axis_z) * Rot(angle, 0, 0) * _rod("x", self.ridge, -x, x, (0, centre, 0))
        return corner, inside

    def _finger(self) -> Part:
        """The scoop in front of the folded leg: `depth` deep at the pocket's front, 45° up to the underside; the case's
        edges where its sides meet the pocket's front rounded `finger_round`."""
        w, d = self.finger
        y = -self.front
        section = make_face(Polyline((y + 0.01, -BELOW), (y + 0.01, d), (y - d - BELOW, -BELOW), close=True))  # (U's y, z)
        r = min(self.finger_round, self.wall - w / 2 - 0.01)
        scoop = extrude(Plane.YZ.offset(-w / 2) * section, amount=w)
        if r <= 0:
            return scoop
        wide = extrude(Plane.YZ.offset(-w / 2 - r) * section, amount=w + 2 * r)
        for side in (1, -1):  # the corner's inside a quarter round: what the case loses there
            x = side * (w / 2 + r / 2)
            corner = _box(x - r / 2, x + r / 2, y - r, y + 0.01, -BELOW, d) - _rod("z", r, -BELOW - 1, d + 1, (side * (w / 2 + r), y - r, 0))
            scoop += corner & wide
        return scoop

    @property
    def front(self) -> float:
        """The pocket's front end from the axis: the foot's corner as it swings, `gap_end` more."""
        return math.hypot(self.length, self.thick / 2) + self.gap_end

    def negative(self, left: bool = False) -> Part:
        """What the case loses, in U: the pocket (everything the leg sweeps, the stop behind it), the click's arc and
        notches, the holes, the finger's scoop. `left`: the leg left of the case's middle (its holes' roofs: hole_top)."""
        pocket = _box(-self.wall, self.wall, -self.front, self.thick, -BELOW, self.depth) - self._stop_cut()
        corner, inside = self._track()
        return (pocket - corner) + inside + self._holes(left) + self._finger()

    def extent(self) -> tuple[float, float, float, float]:
        """The pocket's x0, x1, y0, y1 in U (holes and scoop included)."""
        bb = self.negative().bounding_box()
        return bb.min.X, bb.max.X, bb.min.Y, bb.max.Y


# %% The legs in a case, the coupon
STRIP = Strip()  # the ones every case uses; the values with their reasons: the classes' defaults
FOLDING_LEG = FoldingLeg()  # its span and tilt are the T420's: a case with another span leans a little differently
COUPON_HOLE_WALLS = (0.8, 0.9)  # the coupon's case past the holes: 0.9 to the side face, as at the T420's right rear corner


@dataclass(frozen=True)
class Legs:
    """Where a case's strips and folding legs go (H2, user Dec 18), each by its frame on the underside (U), given in
    K: a strip by its slot's middle (along X; a rear one can be turned: the E480's run along Y), a leg by its axis (x the pocket's middle; it folds forward). The front
    strips' y is the case's: `inset` behind its front face. The leg's length follows its `span` (its axis behind the front
    strips' line: the case's, checked by its test) and `tilt`."""

    strip: Strip
    leg: FoldingLeg
    front: tuple[float, ...]  # the front strips' middles along X
    rear: tuple[tuple[float, ...], ...] = ()  # the rear strips' middles (x, y) or (x, y, degrees turned from along X)
    folding: tuple[tuple[float, float], ...] = ()  # the folding legs' axes (x, y)
    inset: float = 5.0  # the front strips' middle line behind the front face: half a strip (3.0), the underside's
    # chamfer (1.0), 1.0 clear of it


def coupon(strip: Strip, leg: FoldingLeg, wall: float = 3.0, leg_ceiling: float = 0.6, hole_walls: tuple[float, float] | None = None) -> Part:
    """A block of case with one folding leg's pocket and one strip's slot, as tight as in the case: the strip's
    block strip.needs thick (its ceiling as at the rear), the leg's leg.depth + leg_ceiling (as beside the CB, T420:
    6.5; user, Dec 21: 0.6 is enough). Printed on its underside (z up, as the case). In U: the leg's axis over the origin, the strip in front.
    `hole_walls`: the case past the holes' bottoms at -x and +x (as in the case: less than 0, the hole opens into a
    room), else `wall`."""
    x0, x1, y0, y1 = leg.extent()
    if hole_walls is not None:
        bottom = leg.wall + leg.peg_in + leg.hole_end
        x0, x1 = -bottom - hole_walls[0] + wall, bottom + hole_walls[1] - wall
    leg_block = _box(x0 - wall, x1 + wall, y0 - wall, y1 + wall, 0, leg.depth + leg_ceiling)
    at = coupon_strip_at(strip, leg, wall)
    half = strip.length / 2 + strip.tab + strip.end_gap + wall
    w = strip.width / 2 + strip.side_gap + wall
    strip_block = at * _box(-half, half, -w, w, 0, strip.needs)
    return (leg_block + strip_block) - leg.negative() - at * strip.negative()


def coupon_strip_at(strip: Strip, leg: FoldingLeg, wall: float = 3.0) -> Location:
    """The strip's place in the coupon (U): in front of the pocket, its block overlapping the leg's by 0.5."""
    _, _, y0, _ = leg.extent()
    return Pos(0, y0 - wall - (strip.width / 2 + strip.side_gap + wall) + 0.5, 0)


def silicone(what: dict[str, tuple[int, float]], spare: float = 0.3) -> float:
    """Prints how much silicone to mix for `what` (name -> (how many, mm³ each)), `spare` more for the cup and the brim.
    Returns it in ml."""
    total = 0.0
    for name, (n, each) in what.items():
        total += n * each / 1000
        print(f"  {name:20} {n} x {each / 1000:.2f} ml = {n * each / 1000:.2f} ml")
    print(f"  silicone needed: {total:.2f} ml; mix {total * (1 + spare):.1f} ml ({spare:.0%} spare)")
    return total * (1 + spare)


def _export(shape: Part | dict[str, Part], folder: Path, name: str) -> None:
    """STEP and 3MF into `folder`; a dict: one object, its parts typed for the slicer by their names."""
    from cad_tools import export
    from rethink_case.printing import SLICER_PARTS

    typed = isinstance(shape, dict)
    bodies = shape if typed else {name: shape}
    for label, body in bodies.items():
        body.label = label
    export(Compound(label=name, children=list(bodies.values())), folder / name, formats=("step", "3mf"), parts=SLICER_PARTS if typed else None)


# %% Preview
# Preview: the coupon with the strip in its slot, the leg folded and open (see-through), its cap
if __name__ == "__main__":
    from rethink_case.bench import _show

    block, strip_at = coupon(STRIP, FOLDING_LEG, hole_walls=COUPON_HOLE_WALLS), coupon_strip_at(STRIP, FOLDING_LEG)
    body, cap = FOLDING_LEG.body(), FOLDING_LEG.cap_part()
    print(f"leg {FOLDING_LEG.length:.2f} from its axis, {FOLDING_LEG.reach:.2f} under the underside open; strip needs {STRIP.needs:.1f} of case")
    rows = [(block, "coupon", "khaki", 1), (strip_at * STRIP.part(), "strip", "dimgray", 1)]
    for angle, name, alpha in ((0, "folded", 1), (FOLDING_LEG.open_angle, "open", 0.35)):
        rows += [(FOLDING_LEG.pose(angle) * body, f"leg {name}", "steelblue", alpha), (FOLDING_LEG.pose(angle) * cap, f"cap {name}", "dimgray", alpha)]
    _show(rows)

# %% Molds
# Molds: how many each casts, the silicone they need (in the console); the legs' mold with a leg in it, the strips' beside it
LEGS_IN_MOLDS = (2, 6)  # one mold each (user, Dec 29, 2026: both): a case has 2
STRIPS_IN_MOLD = 7  # a case has 7 (the T420's, the E480's; the E580's 8)
if __name__ == "__main__":
    from rethink_case.bench import _show

    leg_mold, strip_mold = FOLDING_LEG.mold(LEGS_IN_MOLDS[-1]), STRIP.mold(STRIPS_IN_MOLD)
    body, cap = FOLDING_LEG.body(), FOLDING_LEG.cap_part()
    for legs in LEGS_IN_MOLDS:
        print(f"silicone for the strips' mold and the one for {legs} caps:")
        silicone({"folding legs' caps": (legs, cap.volume), "strips": (STRIPS_IN_MOLD, STRIP.part().volume)})
    first = Pos(leg_mold.bounding_box().min.X + 4.5 + FOLDING_LEG.width / 2, 0, 0) * FOLDING_LEG.in_mold()  # 4.5: mold(side)
    _show([
        (leg_mold, "legs' mold", "khaki", 1),
        (first * body, "leg in the mold", "steelblue", 1),
        (first * cap, "cap in the mold", "dimgray", 0.6),
        (Pos(0, -40, leg_mold.bounding_box().min.Z) * strip_mold, "strips' mold", "khaki", 1),
    ])  # fmt: skip

# %% Export
# Export (STEP and 3MF; a file changes only when the geometry did): the leg into 3D-models/release/universal, the molds into
# release/tools, the coupon and the TPU versions into tests/legs
if __name__ == "__main__":
    from rethink_case import RELEASE, TESTS

    EXPORT = True
    if EXPORT:
        _export(FOLDING_LEG.printed(), RELEASE / "universal", "folding_leg")  # with the support under its tenon
        for legs in LEGS_IN_MOLDS:
            _export(FOLDING_LEG.mold_printed(legs), RELEASE / "tools", f"folding_leg_cap_mold_x{legs}")
        _export(STRIP.mold(STRIPS_IN_MOLD), RELEASE / "tools", f"strip_mold_x{STRIPS_IN_MOLD}")
        _export(coupon(STRIP, FOLDING_LEG, hole_walls=COUPON_HOLE_WALLS), TESTS / "legs", "legs_coupon")
        # until the silicone comes (user, Dec 17): the leg with its cap in TPU on the second filament, the strip in TPU
        _export(FOLDING_LEG.printed(cap=True), TESTS / "legs", "folding_leg_tpu_cap")
        _export(STRIP.printed(), TESTS / "legs", "strip_tpu")
