"""Legs (user, Dec 16, sketch "Legs"; Dec 17: plan H): what the case stands on, shared by every keyboard.

    Strip       TPU, front and rear (the case flat, 0°). A bar under the case with a tab at each end: the tabs go
                into rooms over a lip of the case (they hold the ends down), hooks along the slot's mouth squeeze
                the TPU (it has no cutouts for them). Put in by bending: bowed, both tabs in, pressed flat.
    FoldingLeg  PETG with a TPU pad, at the rear corners: folded it lies flush in a pocket in the underside; open
                it stands `past` degrees past square to the underside (the foot behind the hinge), on a stop: the
                case's weight presses it onto the stop, not shut. Its hinge: a peg on each of two spring arms (the
                slots beside them) in holes in the pocket's walls. The click: the middle's round end (the shoe)
                hangs on a thin wall across x and gives along the leg; a ridge on its tip rides an arc about the
                axis in the pocket's rear-top corner and drops into a notch in the rear face (closed) or the
                ceiling (open). A scoop in front of the pocket for a finger to open it.
    coupon()    a block of case with one pocket and one strip's slot, both as tight as in the case: a test print.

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

import math
from dataclasses import dataclass

from build123d import Align, Box, Cone, Cylinder, Location, Part, Plane, Polyline, Pos, Rot, extrude, make_face

BELOW = 1.0  # a negative goes this far under the underside: it opens the underside cleanly
_MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def _box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part:
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=_MIN)


def _rod(axis: str, radius: float, a0: float, a1: float, at: tuple[float, float, float] = (0, 0, 0)) -> Part:
    """A cylinder along K's axis "x", "y" or "z" from a0 to a1 (along it), through `at` (the other two)."""
    turn = {"x": Rot(0, 90, 0), "y": Rot(-90, 0, 0), "z": Rot()}[axis]
    mid = [*at]
    mid["xyz".index(axis)] = (a0 + a1) / 2
    return Pos(*mid) * turn * Cylinder(radius, a1 - a0)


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
        body = _box(-half, half, -self.width / 2, self.width / 2, -self.out, self.inside)
        plate = _box(-half - self.tab, half + self.tab, -self.width / 2, self.width / 2, self.inside, self.inside + self.tab_h)
        return body + plate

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
        mouth = _box(-half, half, -self.width / 2, self.width / 2, -BELOW, self.inside)
        room_half = self.length / 2 + self.tab + self.end_gap
        w = self.width / 2 + self.side_gap
        room = _box(-room_half, room_half, -w, w, self.inside, self.room_top)
        return (mouth - self.hooks()) + room

    def printed(self) -> Part:
        """As it prints: the tabs down (the long plate on the bed, nothing hangs), on the bed, centered."""
        part = Rot(180, 0, 0) * self.part()
        bb = part.bounding_box()
        return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part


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
    pocket's rear face: the ridge points to the rear) and at open (its ceiling: the ridge points up)."""

    width: float = 13.0  # along x, without the pegs
    thick: float = 5.0  # folded: flush with the underside, the axis half of it over it
    reach: float = 9.5  # open: its lowest point this far under the underside
    past: float = 5.0  # open: degrees past square to the underside
    pad: float = 1.0  # TPU on the foot's end (the end on the desk when open)
    arm: float = 1.2  # a hinge arm's thickness along x (it bends in to put the leg in)
    slot: float = 1.6  # the slot inside each arm, along x
    arm_len: float = 9.0  # the slots from the axis towards the foot
    peg: float = 3.0  # the pegs' diameter (user, Dec 17: 2.5 to 3)
    peg_in: float = 1.0  # a peg's end this far into the wall
    chamfer: float = 0.5  # round a peg's end: a lead-in going in, and the leg comes out when pulled hard
    spring: float = 0.8  # the click's wall across x, thick along y (2 lines)
    spring_slot: float = 0.8  # the slots each side of it (more than the ride)
    spring_web: float = 1.0  # where the wall joins the middle (one end) and the shoe (the other)
    ridge: float = 0.6  # the click's ridge: its radius (a rod along x on the shoe's tip)
    ridge_out: float = 0.45  # how far it stands out of the round end
    ridge_w: float = 5.0  # its length along x
    ride: float = 0.35  # how far the arc presses it in between the notches
    seat: float = 0.05  # in a notch it is still pressed in this much (no play)
    gap: float = 0.2  # the leg to the pocket's walls, each side
    gap_end: float = 0.3  # in front of the leg's farthest point (the foot's corner as it swings)
    gap_top: float = 0.4  # over the folded leg
    hole_gap: float = 0.1  # a hole's radius over the peg's, and its bottom past the peg's end
    lead: float = 0.5  # a lead-in at each peg's way up the wall: this deep at the underside, 45°, under the hole
    finger: tuple[float, float] = (10.0, 3.0)  # a scoop in front of the folded leg to open it (user, Dec 17): width, depth (45°)

    @property
    def axis_z(self) -> float:
        return self.thick / 2

    @property
    def open_angle(self) -> float:
        return 90.0 + self.past

    @property
    def length(self) -> float:
        """From the axis to the pad's end: open, its corner nearest the front is `reach` under the underside."""
        t = math.radians(self.open_angle)
        return (self.axis_z - self.thick / 2 * abs(math.cos(t)) + self.reach) / math.sin(t)

    @property
    def wall(self) -> float:
        """The pocket's side walls' x (each side)."""
        return self.width / 2 + self.gap

    @property
    def depth(self) -> float:
        """The pocket's depth over the underside."""
        return self.thick + self.gap_top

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
        """The leg's body between y0 and y1 (y1 = 0: the round end over the axis added)."""
        h = self.thick / 2
        body = _box(-self.width / 2, self.width / 2, y0, y1, -h, h)
        return body + _rod("x", h, -self.width / 2, self.width / 2) if y1 >= 0 else body

    def _pegs(self) -> Part:
        x0, x1 = self.width / 2, self.wall + self.peg_in  # from the arm's face to the peg's end
        r, c = self.peg / 2, self.chamfer
        peg = _rod("x", r, x0, x1 - c) + Pos(x1 - c / 2, 0, 0) * Rot(0, 90, 0) * Cone(r, r - c, c)
        return peg + peg.mirror(Plane.YZ)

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
        return self._outline(-self.length + self.pad, 0) - self._slots()

    def body(self) -> Part:
        """The leg's PETG, in L: the body less the slots, the ridge, the pegs."""
        return self.plain() + self._ridge() + self._pegs()

    def pad_part(self) -> Part:
        """The TPU pad on the foot's end, in L."""
        return self._outline(-self.length, -self.length + self.pad)

    def printed(self) -> dict[str, Part]:
        """As it prints, both bodies in their places: flat, its outer face (the underside's, folded) on the bed."""
        bodies = {"part": self.body(), "pad": self.pad_part()}
        lift = Pos(0, self.length / 2, self.thick / 2)
        return {k: lift * v for k, v in bodies.items()}

    # --- the pocket (in U)
    def _stop_cut(self) -> Part:
        """What lies behind the stop: the plane the open leg's outer face lies on."""
        t = math.radians(self.open_angle)
        m = (0.0, math.sin(t), -math.cos(t))  # the outer face's normal, open
        a = (0.0, 0.0, self.axis_z)
        origin = tuple(a[i] + self.thick / 2 * m[i] for i in range(3))
        plane = Plane(origin, x_dir=(1, 0, 0), z_dir=m)
        return plane * Box(100, 100, 100, align=_MIN)

    def _holes(self) -> Part:
        r = self.peg / 2 + self.hole_gap
        found = []
        for side in (1, -1):
            x0, x1 = self.wall - 0.01, self.wall + self.peg_in + self.hole_gap  # the hole's bottom past the peg's end
            hole = _rod("x", r, x0, x1, (0, 0, self.axis_z))
            # a teardrop's roof (the case prints on its bottom: the hole's top hangs otherwise)
            hole += Pos(0, 0, self.axis_z) * Rot(45, 0, 0) * _box(x0, x1, 0, r, 0, r)
            # the lead-in: at the underside `lead` into the wall, 45° up to nothing, as wide as the hole
            lead = make_face(Polyline((self.wall - 0.01, -BELOW), (self.wall + self.lead + BELOW, -BELOW), (self.wall, self.lead), (self.wall - 0.01, self.lead), close=True))
            hole += extrude(Plane.XZ.offset(-r) * lead, amount=2 * r)  # Plane.XZ: normal -y, its y = K z; from y r to -r
            found.append(hole if side > 0 else hole.mirror(Plane.YZ))
        return found[0] + found[1]

    TRACK = (-8.0, 100.0)  # the arc's ends: degrees about the axis from U's +y towards +z (the ridge: 0 closed, 95 open).
    # Not lower: open, the leg's outer face lies on the stop further out than the arc under about -11°

    def _sector(self, r: float, x: float) -> Part:
        """The sector of TRACK about the axis, radius r, x from -x to x (U)."""
        a0, a1 = (math.radians(a) for a in self.TRACK)
        steps = [a0 + (a1 - a0) * i / 8 for i in range(9)]
        rr = r / math.cos((a1 - a0) / 16)  # the polygon's chords outside the arc
        points = [(0.0, self.axis_z)] + [(rr * math.cos(a), self.axis_z + rr * math.sin(a)) for a in steps]
        wedge = extrude(Plane.YZ.offset(-x) * make_face(Polyline(*points, close=True)), amount=2 * x)  # YZ: its x = U's y
        return wedge & _rod("x", r, -x, x, (0, 0, self.axis_z))

    def _track(self) -> tuple[Part, Part]:
        """The click in the case: (what the case gains: the arc's corner, what it loses: inside the arc and the two
        notches), over the ridge's width and `gap` more each side."""
        x = self.ridge_w / 2 + self.gap
        corner = self._sector(10.0, x) - self._sector(self.track_r, x)
        inside = self._sector(self.track_r, x)
        centre = self.ridge_r - self.seat - self.ridge  # a notch: the ridge's rod, `seat` further in
        for angle in (0.0, self.open_angle):
            inside += Pos(0, 0, self.axis_z) * Rot(angle, 0, 0) * _rod("x", self.ridge, -x, x, (0, centre, 0))
        return corner, inside

    def _finger(self) -> Part:
        """The scoop in front of the folded leg: `depth` deep at the pocket's front, 45° up to the underside."""
        w, d = self.finger
        y = -self.front
        section = make_face(Polyline((y + 0.01, -BELOW), (y + 0.01, d), (y - d - BELOW, -BELOW), close=True))  # (U's y, z)
        return extrude(Plane.YZ.offset(-w / 2) * section, amount=w)

    @property
    def front(self) -> float:
        """The pocket's front end from the axis: the foot's corner as it swings, `gap_end` more."""
        return math.hypot(self.length, self.thick / 2) + self.gap_end

    def negative(self) -> Part:
        """What the case loses, in U: the pocket (everything the leg sweeps, the stop behind it), the click's arc and
        notches, the holes with their lead-ins, the finger's scoop."""
        pocket = _box(-self.wall, self.wall, -self.front, self.thick, -BELOW, self.depth) - self._stop_cut()
        corner, inside = self._track()
        return (pocket - corner) + inside + self._holes() + self._finger()

    def extent(self) -> tuple[float, float, float, float]:
        """The pocket's x0, x1, y0, y1 in U (holes and scoop included)."""
        bb = self.negative().bounding_box()
        return bb.min.X, bb.max.X, bb.min.Y, bb.max.Y


def coupon(strip: Strip, leg: FoldingLeg, wall: float = 3.0, leg_ceiling: float = 1.1) -> Part:
    """A block of case with one folding leg's pocket and one strip's slot, as tight as in the case: the strip's
    block strip.needs thick (its ceiling as at the rear), the leg's leg.depth + leg_ceiling (as beside the CB, T420:
    6.5). Printed on its underside (z up, as the case). In U: the leg's axis over the origin, the strip in front."""
    x0, x1, y0, y1 = leg.extent()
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
