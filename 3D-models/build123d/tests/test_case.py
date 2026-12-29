"""The case skeleton (M3): the T420 case, laid out as the Fusion prototype, flat and (slow: other angles are parked,
user Dec 13) tilted, printed on its bottom or its rear (M4); its summary and crops. Its features (M5): bars, panels,
channels, legs (H2); its profile (M7, second try)."""

import math
import re

import pytest
from build123d import Box, Cylinder, Location, Pos, Rot, Vector

from rethink_case.case import BAR_GAP, Bay
from rethink_case.cases.t420_case import CROPS, DIMS, KNOWN_SMALL, LEG_TILT, t420_case
from rethink_case.checks import H2D, fits, overlaps, problems
from rethink_case.moves import Slide, swept
from rethink_case.parts.battery import POUCH_503450


@pytest.fixture(scope="module")
def case():
    return t420_case(0.0)


TILT = 3.0  # kb_angle of the tilted case: other angles are parked (user, Dec 13), the code still takes one


@pytest.fixture(scope="module")
def tilted():
    return t420_case(TILT)


@pytest.fixture(scope="module")
def upright():
    """Printed standing on its rear face."""
    return t420_case(TILT, "rear")


def touches(shape, body) -> bool:
    common = shape & body
    return common is not None and common.volume > 1e-4


# --- the spec
def test_bay_sees_the_printers_up_in_its_own_frame():
    """A part turned a quarter about Z: K's +Y is its -X."""
    bay = Bay("battery", POUCH_503450, Location((0, 0, 0), (0, 0, 90)))
    assert bay.up((0, 1, 0)) == pytest.approx((1, 0, 0), abs=1e-9)
    assert Bay("battery", POUCH_503450, Pos(5, 5, 5)).up((0, 0, 1)) == pytest.approx((0, 0, 1))


# --- the T420 case, flat
def test_t420_case_is_valid(case):
    body = case.body
    assert body.is_valid and not problems(body)
    assert len(body.solids()) == 1


def test_t420_underside_edge_chamfered(case):
    """User, Dec 11: the underside's outer edge chamfered (it prints better than a fillet), walls.edge."""
    e, x0 = case.walls.edge, case.extent[0]
    z = case.bottom_z(x0 + 0.1, -60.0)
    assert e == pytest.approx(1.0)
    assert not case.body.is_inside(Vector(x0 + e / 2 - 0.1, -60.0, z + e / 2 - 0.1))  # cut off
    assert case.body.is_inside(Vector(x0 + e / 2 + 0.1, -60.0, z + e / 2 + 0.1))  # a straight cut: just past it, case


def test_t420_outline_is_the_prototypes(case):
    """Walls' defaults give the prototype's 293.7 wide around the same rooms; 6.6 deeper (176.2: the CB 6 further
    back, user Dec 10: its battery connector behind the keyboard's rear strip; the rear wall 0.6 thicker for the
    rear panel). 13.55 high: the floor 2.15 (user, Dec 10: thicker; the AB bar's sockets under it; Dec 18: 1.8 under the
    battery, 0.35 lower). The
    prototype's 13.75 was set by its screw heads (2 mm into the posts, now 3), then by the CB's USB-C and the AB's
    FFC guide (now pockets)."""
    assert case.extent == pytest.approx((-146.85, 146.85, -165.0, 20.8), abs=0.01)  # Dec 15: the rear face 0.4 nearer the CB;
    # Dec 18: the palm rest 10 longer
    assert case.heights() == pytest.approx({"front": 13.55, "rear": 13.55}, abs=0.01)


def test_t420_bottom_is_set_by_the_lowest_room(case):
    """1.6 of floor under the battery's hole (its bottom 0.05 lower than the prototype's; user, Dec 18); the screw heads, the
    CB's USB-C pocket and the AB's FFC guide pocket (0.8 of floor under each) need less."""
    assert case.set_by == "battery"
    assert case.bottom_z(0, 0) == pytest.approx(-7.55, abs=1e-3)
    assert case.lowest["adapter board: FFC guide"] == pytest.approx(-5.66 - case.walls.pocket_floor, abs=1e-3)
    assert case.lowest["control board: USB-C"] == pytest.approx(-5.905 + 1.5 - case.walls.pocket_floor, abs=1e-3)  # the CB 1.5 up
    assert case.lowest["battery"] == pytest.approx(-5.95 - case.walls.floor, abs=1e-3)  # Dec 18: 0.55 lower, floor 1.6
    bottom = case.bottom_z(0, 0)
    for bay in case.spec.bays:  # every room has its floor, every pocket its pocket floor
        assert bay.keepout(case.up, pockets=False).bounding_box().min.Z - bottom >= case.walls.floor - 1e-6, bay.name
        for name, pocket in bay.pockets(case.up).items():
            assert pocket.bounding_box().min.Z - bottom >= case.walls.pocket_floor - 1e-6, name
    assert case.rooms["keyboard"].bounding_box().min.Z - bottom >= case.walls.floor
    for k, place in enumerate(case.keyboard.screw_places(), 1):
        assert case.lowest[f"screw {k}"] > bottom  # they don't set it: the heads sink a little deeper (0.15)


def test_t420_usb_c_pocket(case):
    """Under the CB's USB-C on its way out the floor is 0.8; where it sits, over the rear right strip, it is open to the
    strip's slot (user, Dec 21: no floor needed there; it was 0.2). Under the rest of the CB 1.5 or more."""
    cb = next(b for b in case.spec.bays if b.name == "control board")
    pocket = cb.pockets(case.up)["USB-C"]
    p = pocket.bounding_box().center()
    for dy in (0.0, -15.0):  # where it sits, and where its way forward ends
        z = pocket.bounding_box().min.Z
        assert not case.body.is_inside(Vector(p.X, p.Y + dy, z + 0.1))  # the pocket, open
        assert case.body.is_inside(Vector(p.X, p.Y + dy, z - 0.4)) == (dy < 0)  # its floor


def test_t420_adapter_board_on_the_keyboards_connector(case):
    """The prototype's place: its top face on the mezzanine datum (-3.0), its socket under the connector."""
    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    board = (ab.at * ab.part.board).bounding_box()
    assert (board.min.X, board.max.X, board.min.Y, board.max.Y, board.max.Z) == pytest.approx((2.35, 84.35, -141.8, -89.8, -3.0), abs=0.01)
    socket = (ab.at * ab.part.datums["mezzanine"]).position
    datum = case.keyboard.datums["mezzanine"].position
    assert (socket.X, socket.Y) == pytest.approx((datum.X, datum.Y), abs=1e-6)


def at_rest(case) -> dict:
    """The keyboard, its screws, every bay's keepout (it holds every component: test_parts.py). The parts
    themselves (case.parts(): the Check cell) take 20 s: the boards are hundreds of solids. The screws without the layer
    they break through over their head's pocket (user, Dec 23, 2026: Screw.skin)."""

    def less_skin(screw):
        b = screw.bounding_box()
        return screw - Pos(b.center().X, b.center().Y, b.min.Z + 1.6 + 0.1) * Cylinder(1.01, 0.22)  # over its head, 1.6 high

    found = {"keyboard": case.keyboard.body()} | {f"screw {k}": less_skin(s) for k, s in enumerate(case.keyboard.screws(), 1)}
    return found | {bay.name: bay.keepout(case.up) for bay in case.spec.bays}


def test_t420_parts_at_rest_dont_touch_the_case(case):
    assert overlaps(at_rest(case), {"case": case.body}) == {}


def test_t420_every_way_out_is_free(case):
    """Each part's keepout at the end of every move is out of the case's material, and it ends above the top. Its
    whole room too (the keepout swept along the way): no snap pin stands in it."""
    ways = {bay.name: swept(bay.keepout(case.up), list(bay.removal[: bay.swept])) for bay in case.spec.bays}  # not the holes;
    # a tilted way's rest: test_t420_adapter_boards_way
    assert overlaps(ways, {"case": case.body}) == {}
    for bay in case.spec.bays:
        keepout = bay.keepout(case.up)
        for k in range(1, len(bay.removal) + 1):
            assert not touches(bay.placed(keepout, list(bay.removal[:k])), case.body), (bay.name, k)
        assert bay.placed(keepout).bounding_box().min.Z > case.top, bay.name


def test_t420_ways_out_stay_in_the_keyboards_opening(case):
    """No way out comes up through the top where it shows (the control board's rear end stays in front of the
    rear lip, so does the battery's)."""
    assert case.cuts_top() == {}


def test_t420_case_has_its_lips(case):
    """The rear lip over the rear strip, the tongue in the top bar's slot, the lip over the front tabs:
    the keyboard can't come straight up."""
    kb = case.keyboard
    up = Pos(0, 0, 3) * kb.body()
    assert touches(up, case.body)


def test_t420_battery_reaches_the_rear_strip(case):
    """0.05 lower than the prototype's (user, Dec 9: 0.5 higher; Dec 18: 0.35 lower, under the keyboard's cables'
    bracket; then 0.2 lower, a floor of 1.6): its cell and margin 1.1 under the rear strip (2.1), its room (7.0 high,
    DIMS.headroom) reaches 0.1 into the keyboard's bracket room there: no case left between them."""
    battery = next(b for b in case.spec.bays if b.name == "battery")
    cell = battery.shape().bounding_box()
    assert 2.1 - (cell.max.Z + battery.part.margin) == pytest.approx(1.1, abs=1e-3)
    room = battery.keepout().bounding_box()
    assert room.max.Z - room.min.Z == pytest.approx(7.0, abs=1e-3)  # 6.5 + 0.5 (user, Dec 18)
    assert (battery.keepout(case.up) & case.rooms["keyboard"]).volume > 0
    # under the keyboard the hole's top (the ledges' level, user Dec 18) 0.8 under the rear strip's room: that layer
    # is cut (and the cut under the keyboard opens it): no case between them
    assert all(layer.over == "keyboard" for layer in case.layers if layer.under == "battery")
    assert not case.body.is_inside(Vector(-20.0, -5.0, 2.0))
    assert case.thin_walls() == []


def test_t420_standoffs(case):
    """Both bosses are the case: the adapter board's way goes up over the one under post 1 (user, Dec 10)."""
    assert case.standoffs() == {"post 1": [], "post 2": []}


def test_t420_adapter_boards_way(case):
    """User, Dec 21: back until its rear edge is just in front of post 1's room, its rear edge up by DIMS.ab_tilt, on back
    in its own plane (DIMS.ab_out_back in all), up past the top. Its room (every gap in it) meets no case all along the
    tilted part of the way (from 6° on it touches the ceiling's rear edge: its gap there is used up), and nothing stands over its side edges behind its place."""
    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    back, turn, on, up = ab.removal
    assert back.vector == pytest.approx((0, 9.4, 0)) and on.vector[1] == pytest.approx(DIMS.ab_out_back - 9.4) and up.vector[2] > 10.0
    assert 5.0 <= turn.angle <= 10.0 and on.vector[2] / on.vector[1] == pytest.approx(math.tan(math.radians(turn.angle)))
    post = next(p for p in case.keyboard.posts if p.name == "post 1")
    keep = ab.keepout(case.up)
    assert ab.placed(keep, [back]).bounding_box().max.Y < post.y - 3.5  # in front of post 1's room (7 across)
    b = keep.bounding_box()
    near = case.body & Pos(b.center().X, -100.0, 0) * Box(b.size.X + 6, 100, 40)
    parts = keep.solids()
    for share in (0.0, 0.25, 0.5, 0.75, 1.0):
        place = Pos(*(Vector(*on.vector) * share)) * Pos(*turn.axis.position) * Rot(turn.angle, 0, 0) * Pos(*(-turn.axis.position)) * Pos(*back.vector)
        hit = [near & (place * s) for s in parts]
        assert sum(h.volume for h in hit if h) < 1e-3, share
    top = (ab.at * ab.part.board).bounding_box().max.Z
    board = (ab.at * ab.part.board).bounding_box()
    for x in (b.min.X + 0.5, b.max.X - 0.5):  # held in z at the very end of its slide only: two lips over its front edge (user, Dec 23, 2026)
        assert not any(case.body.is_inside(Vector(x, y, top + 0.8)) for y in (-139.5, -137.0, -120.5)), x
        assert case.body.is_inside(Vector(x, board.min.Y + 0.6, top + 1.1)), x  # over the lips' 45° underside


def test_t420_screw_holes_go_through(case):
    for post, place in zip(case.keyboard.posts, case.keyboard.screw_places()):
        p = place.position
        assert not case.body.is_inside(Vector(p.X, p.Y, p.Z - 0.5)), post.name  # the head's pocket
        assert not case.body.is_inside(Vector(p.X, p.Y, p.Z + 1.0)), post.name  # the shank's hole
        assert case.body.is_inside(Vector(p.X + 1.8, p.Y, p.Z + 1.0)), post.name  # the boss around it


# --- tilted (slow: other angles are parked, user Dec 13)
@pytest.mark.slow
def test_t420_tilted_case(tilted):
    """kb_angle 3: the underside parallel to the desk, the rear higher, everything still in and free."""
    body = tilted.body
    assert body.is_valid and not problems(body) and len(body.solids()) == 1
    h = tilted.heights()
    depth = tilted.extent[3] - tilted.extent[2]
    assert h["rear"] - h["front"] == pytest.approx(depth * math.sin(math.radians(TILT)), rel=0.02)
    assert overlaps(at_rest(tilted), {"case": body}) == {}
    assert tilted.cuts_top() == {}
    desk = tilted.frames.kb_to_desk * body
    assert desk.bounding_box().min.Z == pytest.approx(min(tilted.lowest.values()), abs=1e-3)
    pockets = {bay.name for bay in tilted.spec.bays if bay.pockets(tilted.up)}  # a thinner floor under those
    for name, room in tilted.rooms.items():  # the floor under every room, along the desk's up
        floor = tilted.walls.pocket_floor if name in pockets else tilted.walls.floor
        assert (tilted.frames.kb_to_desk * room).bounding_box().min.Z - desk.bounding_box().min.Z >= floor - 1e-3, name


@pytest.mark.slow
def test_t420_pins_dont_depend_on_the_angle(case, tilted):
    """User, Dec 13: a bar's pins are where the flat case has them at every angle, only its sockets turn (beta 87 at
    kb_angle 3: snapshroom sets their arms by the print's up). A socket that doesn't fit then is left out with its pin,
    and noted (Dec 13: 5 of 8 at kb_angle 3, both of the AB bar's, the top panel's, one of the CB bar's and of the
    battery bar's: turned for the tilted print, their blocks don't fit round the same pins; angles are parked)."""
    for bar in case.spec.bars:
        flat = [tuple(p.position) for p, _ in case.snaps[bar.key]]
        for p, beta in tilted.snaps[bar.key]:
            assert any(tuple(p.position) == pytest.approx(f, abs=1e-6) for f in flat), bar.key
            if bar.way_in[2] < -0.5:
                assert beta == pytest.approx(90.0 - TILT), bar.key
        left_out = len(flat) - len(tilted.snaps[bar.key])
        assert sum(n.startswith(f"{bar.key}:") for n in tilted.notes) == left_out, bar.key
    assert tilted.body.is_valid


@pytest.mark.slow
def test_tilted_gaps_follow_the_print(tilted):
    """Printed lying on its (tilted) underside: the faces towards the rear lean up and get a little more
    than the side gap, those towards the front a little less."""
    up = tilted.up
    assert up[1] == pytest.approx(math.sin(math.radians(TILT)))
    flat = t420_case(0.0)
    assert tilted.extent[3] > flat.extent[3]  # the rear room grew by the extra gap


def test_slides_dont_turn():
    bay = Bay("battery", POUCH_503450, Rot(Z=0), (Slide((0, -8, 0)), Slide((0, 0, 12))))
    moved = bay.placed(POUCH_503450.body())
    assert tuple(moved.bounding_box().center()) == pytest.approx((0, -8, 12 + POUCH_503450.thickness / 2))


# --- printed on its rear (M4; slow: it prints on its bottom)
@pytest.mark.slow
def test_t420_printed_on_its_rear(upright, tilted):
    """Standing on its rear face: the up is the case's front, every room still valid (slides in a row are one
    polyline sweep: two sweeps fused exactly made an invalid adapter board room), the same case on the desk."""
    assert upright.up == pytest.approx((0, -1, 0))
    body = upright.body
    assert body.is_valid and not problems(body) and len(body.solids()) == 1
    assert overlaps(at_rest(upright), {"case": body}) == {}
    assert upright.cuts_top() == {}
    notes = [n for n in upright.notes if "inside failed" not in n]  # Dec 13: printed on its rear
    # the rounds' cut isn't valid, so it's left out (noted): not looked into, this print is parked
    assert len(notes) == 2 and all(n.startswith("adapter board: bar:") for n in notes)  # its sockets
    # in the middle of the shelf (user, Dec 10) at beta 0 don't fit under it (the case is printed on its bottom)
    assert upright.heights() == pytest.approx(tilted.heights(), abs=0.2)  # only the gaps differ
    s = upright.summary()
    assert s["fits"] and s["size"][2] == pytest.approx(upright.extent[3] - upright.extent[2], abs=0.5)  # its depth is its height


@pytest.mark.slow
def test_the_rear_prints_share_their_sweeps():
    """The gaps follow print_angle - kb_angle only: 90 for every case printed on its rear."""
    assert t420_case(0.0, "rear").up == t420_case(TILT, "rear").up == (0.0, -1.0, 0.0)


# --- summary and crops
def test_summary(case):
    s = case.summary()
    assert s["valid"]
    assert s["volume"] == pytest.approx(case.body.volume / 1000)
    assert 0 < s["filament"] < s["volume"] * 1.27  # g of PETG: less than solid
    assert s["fits"] and max(s["size"]) <= max(H2D.volume)


@pytest.mark.slow
def test_summary_tilted(case, tilted):
    s, t = case.summary(), tilted.summary()
    assert t["valid"] and t["volume"] > s["volume"] and t["rear"] > t["front"]  # the wedge


@pytest.mark.parametrize("name", list(CROPS))
def test_crops(case, name):
    """Each crop: one valid solid, the size of its box (all of the case's height there, or from its z0 up), on the
    bed."""
    x0, x1, y0, y1, *z0 = CROPS[name]
    piece = case.crop(*CROPS[name])
    assert piece.is_valid and not problems(piece) and len(piece.solids()) == 1
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0, abs=1e-6)
    assert bb.size.X <= x1 - x0 + 1e-6 and bb.size.Y <= y1 - y0 + 1e-6
    assert bb.size.Z <= case.heights()["front"] + 1e-6
    if z0:  # a slice of the top (user, Dec 15)
        assert bb.size.Z == pytest.approx(case.top - z0[0], abs=1e-3)
    flat = case.crop(*CROPS[name], printed=False)
    assert flat.volume == pytest.approx(piece.volume, rel=1e-6)
    assert (flat & case.body).volume == pytest.approx(flat.volume, rel=1e-6)  # where the case is


# --- bars and panels (M5)
BARS = {"control board: bar", "battery: bar", "battery: envelope", "adapter board: bar", "control board: top panel", "control board: rear panel", "control board: switch slider"}


def test_t420_bars(case):
    """The bars, the battery's envelope, the CB's panels and switch slider: one valid solid each, clear
    of the case, of the parts at rest and of each other (the snaps' pins aside), and those that should lift out
    upwards. The parts themselves, not their keepouts: the lips and the top panel's tunnels reach into the
    keepouts' boxes."""
    assert set(case.bars) == BARS
    for name, bar in case.bars.items():
        assert bar.is_valid and not problems(bar) and len(bar.solids()) == 1, name
    assert case.bars_touching() == {}
    bays = {bay.name for bay in case.spec.bays}
    assert overlaps(case.bars, {k: v for k, v in at_rest(case).items() if k not in bays}) == {}  # the keyboard, screws
    assert case.bars_stuck() == {}
    assert case.notes == []  # every snap fit's socket fits
    stays = {bar.key for bar in case.spec.bars if not bar.lifts}
    assert stays == {"battery: envelope", "control board: top panel", "control board: rear panel", "control board: switch slider"}
    # with the cell; a tongue under the case; pressed in from the rear; in its channel


def test_t420_bars_are_flat(case):
    """The boards' and the battery's bars (user, Dec 10): DIMS.bar thick over all of their top (printed on it, the pins
    up), the ribs under it; their tops level."""

    for name in ("control board: bar", "adapter board: bar", "battery: bar"):
        spec = next(b for b in case.spec.bars if b.key == name)
        tops = {round(b.z1, 6) for b in spec.blocks if not b.name.startswith(("rib", "keel"))}
        assert len(tops) == 1, name  # one level top: it prints flat
        assert case.bars[name].bounding_box().max.Z == pytest.approx(tops.pop() + 0.0, abs=1e-6), name
        assert spec.print_up == (0.0, 0.0, -1.0), name
        assert all(b.z1 - b.z0 == pytest.approx(DIMS.bar) for b in spec.blocks if not b.name.startswith(("rib", "keel"))), name


def test_t420_battery_bar_and_envelope(case):
    """The battery's hole fits the biggest cell (README: 85 x 35 x 6.5) with DIMS.envelope_wall of envelope round it, no further
    back than the CB's room (user, Dec 10). The envelope fills it (BAR_GAP in), as high as under the rear strip: a
    pocket for the cell, through (6.5 thick), a notch for its cable out through its right end; for a thinner cell a
    floor. The bar: plain, its pins at both of its X ends, past the hole. User, Dec 17: the cable's slot a U from the
    top that stops short of the bottom (the envelope one ring): through the right end for Framework's cell (its
    cable leaves its end), through the front for the 503450's; under the bar, in front of the envelope, a store for
    a long cable's slack, closed in front by the bar's skirt. User, Dec 18: Framework's cell DIMS.cell_forward in front of the
    hole's rear, its cable out of its rear side into a room for its turn, then out through the right end; the
    503450 against the rear; the bar ends at the hole's end, its right pin on a tab forward of it. Later (Dec 18):
    the envelope 7.0 high (the cell's room: 6.5 + 0.5); the bar's right end as deep as its left (its +X+Y corner cut
    away), finger cutouts in front of both ends."""
    from rethink_case.cases.t420_case import envelope_for
    from rethink_case.features.battery import cable_exit_y, cell_at

    battery = next(b for b in case.spec.bays if b.name == "battery")
    cb = next(b for b in case.spec.bays if b.name == "control board")
    hole, cell = battery.hole, battery.shape().bounding_box()
    hx0, hx1 = min(x for x, _ in hole.points), max(x for x, _ in hole.points)
    hy1 = max(y for _, y in hole.points)
    big = DIMS.biggest.keepout().bounding_box().size
    assert hx1 - hx0 == pytest.approx(big.X + 2 * (DIMS.envelope_wall + BAR_GAP), abs=1e-6)
    assert hy1 <= cb.keepout(case.up).bounding_box().max.Y + 1e-6
    envelope = case.bars["battery: envelope"]
    e = envelope.bounding_box()
    assert (e.min.X, e.max.X, e.max.Y) == pytest.approx((hx0 + BAR_GAP, hx1 - BAR_GAP, hy1 - BAR_GAP), abs=1e-3)
    assert e.size.Y == pytest.approx(big.Y + 2 * DIMS.envelope_wall, abs=1e-3)
    floor = (battery.at * battery.part.keepout()).bounding_box().min.Z  # the hole's floor: under the keepout
    # user, Dec 23: at its front right corner up to the case's level under the rear strip (DIMS.envelope_rest; a test of its own)
    assert e.max.Z == pytest.approx(2.05, abs=1e-3) and e.min.Z == pytest.approx(floor, abs=1e-3)
    c = cell.center()
    assert not envelope.is_inside(Vector(c.X, c.Y, cell.min.Z - 0.1))  # through: no floor
    assert envelope.is_inside(Vector(c.X, cell.min.Y - 5.0, c.Z)) and envelope.is_inside(Vector(hx0 + 2.0, c.Y, c.Z))
    cable = (battery.at * battery.part.datums["cable"]).position  # Framework's: out of its rear side (Dec 18)
    exit_y = cable_exit_y(DIMS, battery.part)
    assert exit_y == pytest.approx((battery.at * battery.part.keepout()).bounding_box().max.Y + DIMS.cable_bend / 2, abs=1e-6)  # the turn's middle
    assert hy1 - DIMS.envelope_wall - BAR_GAP - (battery.at * battery.part.keepout()).bounding_box().max.Y == pytest.approx(DIMS.cell_forward, abs=1e-6)
    assert not envelope.is_inside(Vector(cable.X, cable.Y + DIMS.cable_bend - 0.5, cable.Z))  # the turn's room behind the cell
    assert not envelope.is_inside(Vector(hx1 - 0.5, exit_y, cable.Z))  # the slot, through its right end
    assert envelope.is_inside(Vector(hx1 - 0.5, exit_y, cable.Z - DIMS.cable_slot[1] - 0.3))  # the wall under it
    assert envelope.is_inside(Vector(cable.X, hy1 - 2.0, cable.Z))  # behind the turn: envelope
    assert envelope.is_inside(Vector(c.X, e.min.Y + 0.5, c.Z))  # its front closed
    from rethink_case.parts.battery import POUCH_503450

    other = envelope_for(POUCH_503450)
    assert other.is_valid and len(other.solids()) == 1
    assert other.is_inside(Vector(hx1 - 20.0, hy1 - 15.0, cell.min.Z + 0.5))  # its floor
    assert not other.is_inside(Vector(hx1 - 20.0, hy1 - 15.0, cell.min.Z + 2.0))  # the thinner cell's pocket over it
    small = (cell_at(DIMS, POUCH_503450) * POUCH_503450.datums["cable"]).position  # out of its front side
    assert not other.is_inside(Vector(small.X, e.min.Y + 0.5, small.Z))  # the slot, through its front
    assert other.is_inside(Vector(small.X, e.min.Y + 0.5, small.Z - DIMS.cable_slot[1] - 0.3))  # the wall under it
    assert other.is_inside(Vector(hx1 - 0.5, small.Y, small.Z))  # its right end closed
    k = (cell_at(DIMS, POUCH_503450) * POUCH_503450.keepout()).bounding_box()  # user, Dec 20: in the middle across,
    assert k.min.Y - other.bounding_box().min.Y == pytest.approx(other.bounding_box().max.Y - k.max.Y, abs=1e-6)  # DIMS.envelope_end_wall
    assert other.bounding_box().max.X - k.max.X == pytest.approx(DIMS.envelope_wall + DIMS.envelope_end_wall, abs=1e-6)  # further left (was against the rear)
    pins = [place.position for place, _ in case.snaps["battery: bar"]]
    assert len(pins) == 2 and min(p.X for p in pins) < hx0 and max(p.X for p in pins) > hx1
    spec = next(b for b in case.spec.bars if b.key == "battery: bar")
    assert [b.name for b in spec.blocks] == ["plate", "rib: the store's front", "rib: along the envelope"]  # no hooks
    front_wall, wall = spec.blocks[1:]  # user, Dec 23, 2026: the front one 2.0; one beside the battery over 3/4, not at the cable's hole (+X)
    span = [f(x for x, _ in wall.points) for f in (min, max)]
    assert max(y for _, y in front_wall.points) - min(y for _, y in front_wall.points) == pytest.approx(2.0)
    assert 0.7 * (hx1 - hx0) < span[1] - span[0] < 0.8 * (hx1 - hx0) and span[1] < hx1 - 0.2 * (hx1 - hx0)

    pts = spec.blocks[0].points

    right = hx1 + DIMS.battery_right_pin + 3.5 + DIMS.pin_tab  # DIMS.pin_tab round its pin
    front, back = min(y for _, y in pts), max(y for _, y in pts)
    assert max(x for x, _ in pts) == pytest.approx(right, abs=1e-6)
    assert (right, front) in pts and (right, back - DIMS.battery_bar_corner[1]) in pts  # its right end as deep as its left, but for
    assert (hx1 - BAR_GAP - DIMS.battery_bar_corner[0], back) in pts  # the corner cut away
    assert [p.name for p in spec.pry] == ["left finger", "right finger"]
    for f in spec.pry:  # in front of the bar, under its front edge, the case cut down under its underside
        fy = [y for _, y in f.points]
        assert min(fy) < min(y for _, y in pts) < max(fy) and f.z0 < min(p.Z for p in pins)
    bar, mid = case.bars["battery: bar"], (hx0 + hx1) / 2
    store = Vector(mid, e.min.Y - 4.0, floor + 1.0)  # under the bar, between its two walls
    assert not any(s.is_inside(store) for s in (bar, envelope, case.body))
    front = min(y for _, y in spec.blocks[0].points)  # the plate's front (the tab reaches further)
    assert bar.is_inside(Vector(mid, front + 0.6, floor + 0.5))  # the skirt in front of it


def test_t420_envelope_holds_the_keyboard(case):
    """The keyboard gave way at the power button and PrtSc (user, Dec 23, 2026): nothing held its rear strip between the envelope's
    front and the CB's bar. The envelope's front right corner and right wall now go up to the case's level under it, both
    cells' alike, clear of the keyboard's cables and their bracket all along its way in."""
    from rethink_case.cases.t420_case import envelope_for
    from rethink_case.checks import problems

    kb, level = case.keyboard, 2.1 - 0.05  # the rear strip's underside, KEYBOARD.floor
    for envelope in (case.bars["battery: envelope"], envelope_for(POUCH_503450)):
        assert envelope.is_valid and not problems(envelope) and len(envelope.solids()) == 1
        raised = envelope & Pos(0, 0, level - 0.4) * Box(400, 400, 0.8)  # over its flat top
        assert raised.bounding_box().max.Z == pytest.approx(level) and raised.bounding_box().max.Y <= 1.0 + 1e-6
        common = raised & kb.keepout()
        assert (common.volume if common else 0) < 1e-6
        for x, y in ((33.9, -16.0), (34.6, -10.0), (34.6, -2.0)):
            assert envelope.is_inside(Vector(x, y, level - 0.1)), (x, y)
        assert not envelope.is_inside(Vector(20.0, -17.0, level - 0.3))  # the cables


def test_t420_bars_hold_the_parts(case):
    """A board pushed 1 mm along its way out meets its bar; lifted 0.5 it meets its bar's hooks. The cell moved 0.5
    any way meets its envelope, the envelope pushed 0.5 forward its bar, lifted 0.3 the case's ledges over it (user,
    Dec 18: held down from the walls); the cell lifted 0.5 meets the keyboard's cables' bracket."""
    for bay in case.spec.bays:
        if bay.name == "battery":
            continue
        bar, keepout = case.bars[f"{bay.name}: bar"], bay.keepout(case.up)
        first = Vector(*bay.removal[0].vector)
        assert (Pos(first.normalized() * 1.0) * keepout & bar).volume > 1.0, bay.name
        assert touches(Pos(0, 0, 0.5) * bay.shape(), bar), bay.name
    battery = next(b for b in case.spec.bays if b.name == "battery")
    envelope = case.bars["battery: envelope"]
    for d in ((0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0)):
        assert touches(Pos(*d) * battery.shape(), envelope), d
    assert touches(Pos(0, -0.5, 0) * envelope, case.bars["battery: bar"])
    from build123d import Part

    from rethink_case.keyboard import _prism

    r = next(r for r in case.keyboard.spec.room if r.name.startswith("cables' bracket"))
    bracket = Part(_prism(r.face(), r.z0, r.z1).wrapped)
    assert touches(Pos(0, 0, 0.3) * envelope, case.body) and touches(Pos(0, 0, 0.5) * battery.shape(), bracket)


def test_t420_snap_fits(case):
    """The pins on the bars and panels, the sockets in the case (user, Dec 10). The case printed on its bottom:
    the pins going down into it beta 90, the rear panel's going forward beta 0."""
    assert {bar.socket for bar in case.spec.bars if bar.snaps} == {"case"}
    for bar in case.spec.bars:
        betas = [beta for _, beta in case.snaps[bar.key]]
        assert len(betas) == len(bar.snaps), bar.key
        assert all(b == pytest.approx(90.0 if bar.way_in[2] < -0.5 else 0.0) for b in betas), bar.key
        for pin in case.snap_pins[bar.key]:
            where = case.body if bar.socket == "bar" else case.bars[bar.key]
            assert (pin - where).volume < 1e-3, bar.key  # the pin is there


def test_t420_top_panel(case):
    """Over each LED a tunnel (air) under a translucent cap in the panel's top; the plunger over the tact
    switch; the button on its bridges (one solid with the panel, test_t420_bars), the slot round it through, the
    bridges and the button DIMS.button_stop over the panel's underside (a recess in it), the case under it flat: the stop (user,
    Dec 15: the case's lower level moved into the 2.0 panel); flush with the case's top."""

    name = "control board: top panel"
    panel, windows = case.bars[name], case.windows[name]
    cb = next(b for b in case.spec.bays if b.name == "control board")
    top, z0 = case.top, case.top - DIMS.top_panel
    assert len(windows.solids()) == 4
    for i in range(1, 5):
        led = (cb.at * cb.part.datums[f"led_{i}"]).position
        assert windows.is_inside(Vector(led.X, led.Y, top - 0.2))  # the cap
        for z in (led.Z + 1.0, z0 + 0.5):  # the tunnel: air from the LED up to the cap
            assert not panel.is_inside(Vector(led.X, led.Y, z)) and not windows.is_inside(Vector(led.X, led.Y, z))
    switch = (cb.at * cb.part.datums["button"]).position
    assert panel.is_inside(Vector(switch.X, switch.Y, switch.Z + 0.5))  # the plunger
    by = panel.bounding_box().center().Y  # the button in the middle of the panel (user, Dec 21)
    edge = by - DIMS.button[0] / 2 - DIMS.button[1] / 2  # the slot in front of the button
    assert not panel.is_inside(Vector(switch.X, edge, top - 0.1)) and not panel.is_inside(Vector(switch.X, edge, z0 + 0.1))
    assert not panel.is_inside(Vector(switch.X + 2.0, by, z0 + DIMS.button_stop / 2))  # the travel: in the panel
    assert panel.is_inside(Vector(switch.X + 2.0, by, z0 + DIMS.button_stop + 0.2))  # the button
    # the stop: the case's flat top under the panel, right up to the plunger's hole (user, Dec 15: no round there)
    for dx in (2.5, DIMS.plunger[0] / 2 + DIMS.plunger_hole + 0.05):
        assert case.body.is_inside(Vector(switch.X + dx, switch.Y, z0 - 0.02)), dx
    assert panel.bounding_box().max.Z == pytest.approx(top, abs=1e-3)
    # the bridges' pockets (user, Dec 28, 2026): 0.8 or more of panel to its edges, 0.4 of air under the skin; the switch clicks before the stop
    layer = panel & Pos(switch.X, by, z0 + DIMS.button_stop + DIMS.button_bridge[1] / 2) * Box(24.0, 40.0, 0.01)
    face = max((f for f in layer.faces() if f.normal_at().Z > 0.99), key=lambda f: f.area)
    outer = face.outer_wire()
    assert len(layer.solids()) == 1 and min(outer.distance_to(w) for w in face.inner_wires()) > 0.8
    assert DIMS.top_panel - DIMS.button_stop - DIMS.button_bridge[1] - DIMS.button_skin == pytest.approx(0.4)
    assert DIMS.plunger[1] + 0.25 < DIMS.button_stop - 0.1
    h = DIMS.button[0] / 2  # bigger, its corners round (user, Dec 11)
    assert DIMS.button[0] >= 6.0
    assert panel.is_inside(Vector(switch.X + h - 0.2, by, top - 0.1)) and not panel.is_inside(Vector(switch.X + h + 0.2, by, top - 0.1))
    assert not panel.is_inside(Vector(switch.X + h - 0.1, by + h - 0.1, top - 0.1))  # the corner's arc: the slot there
    led = (cb.at * cb.part.datums["led_1"]).position
    w, _, wall = DIMS.led_window  # the hole round the tunnels' block: DIMS.tunnel_hole wider all round (user, Dec 10: more room)
    assert not case.body.is_inside(Vector(led.X - w / 2 - wall - DIMS.tunnel_hole + 0.05, led.Y, z0 - 0.3))
    reach = DIMS.plunger[0] / 2 + DIMS.plunger_hole - 0.05  # the plunger's, bigger all round (user, Dec 29, 2026)
    assert not any(case.body.is_inside(Vector(switch.X + dx, switch.Y + dy, z0 - 0.3)) for dx, dy in ((reach, 0), (-reach, 0), (0, reach), (0, -reach)))
    # no faces narrower than 0.2 at the button and its bridges (user, Dec 29, 2026: eight, 0.04 wide)
    narrow = [f for f in panel.faces() if 2 * f.area / sum(e.length for e in f.edges()) < 0.2 and (f.center() - Vector(switch.X, by, z0)).length < 9.0]
    assert not narrow, [tuple(f.center()) for f in narrow]
    from rethink_case.features.common import _block
    from rethink_case.clearance import KEYBOARD

    back = max(y for _, y in _block(case.keyboard, "rear strip").points) + KEYBOARD.side  # the rear strip's room
    for y in (back + 0.1, back + DIMS.top_land - 0.1):  # the case the lip in front of the panel stands on (user, Dec 13)
        assert case.body.is_inside(Vector(led.X, y, z0 - 0.3)) and case.body.is_inside(Vector(led.X, y, top - 0.2)), y

    # the tongue under the case's top, DIMS.tongue_sag more over it: its pocket's ceiling is an overhang (user, Dec 16)
    spec = next(b for b in case.spec.bars if b.key == name)
    tongue = next(b for b in spec.blocks if b.name == "tongue")
    tx, ty = min(x for x, _ in tongue.points) + DIMS.top_tongue[0] / 2, sum(y for _, y in tongue.points) / len(tongue.points)
    assert panel.is_inside(Vector(tx, ty, z0 + DIMS.top_tongue[1] - 0.1))
    assert not case.body.is_inside(Vector(tx, ty, z0 + DIMS.top_tongue[1] + BAR_GAP + DIMS.tongue_sag - 0.05))
    assert case.body.is_inside(Vector(tx, ty, z0 + DIMS.top_tongue[1] + BAR_GAP + DIMS.tongue_sag + 0.1))


def test_t420_rear_panel_and_slider(case):
    """The rear panel: an island in the rear face (flush, the case round it), open at the USB-C's mouth (1.8 behind
    the rear face, no overmold recess, nothing of the case between the USB-C's room and the panel: user, Dec 15), a
    window for the RGB LED; the wall behind the board but where the slider is and under the USB-C's room (Dec 15; Dec
    16: over the USB-C too); an M snap at its right end, a tongue into the case at its left (Dec 16: the wall going on
    left, flat with the CB room's rear wall, 5 tall in the middle of the panel's height); the slider's round handle in
    its slot. The slider's body just behind the board's edge (user, Dec 10), its fork just behind the edge of the
    board's notch and as high as the board (Dec 11), DIMS.slider_ceiling over the fork, the body's channel up to the CB's ceiling
    and into the wall's pockets (Dec 16: no 0.1 walls between them), its corners square; the case right behind the
    rest of the board's edge (Dec 11: its outline, not its box)."""
    from rethink_case.features.cb_panels import _cb_ceiling, _slider_x, rear_panel_left
    from rethink_case.features.common import _board_edge

    cb = next(b for b in case.spec.bays if b.name == "control board")
    panel = case.bars["control board: rear panel"]
    bb = panel.bounding_box()
    rear = case.extent[3]
    assert bb.max.Y == pytest.approx(rear, abs=1e-3)
    assert bb.min.Z > case.bottom_z(bb.center().X, bb.max.Y) + 1.0 and bb.max.Z < case.top - 1.0
    y = rear - 0.4  # in the panel's thickness and its window's cap
    usb = (cb.at * cb.part.datums["usb_c"]).position
    assert not panel.is_inside(Vector(usb.X, y, usb.Z - 0.5)) and not case.body.is_inside(Vector(usb.X, y, usb.Z - 0.5))
    assert DIMS.overmold is None and panel.is_inside(Vector(usb.X + 5.5, rear - 0.1, usb.Z)) and panel.is_inside(Vector(usb.X + 5.5, rear - 1.4, usb.Z))
    assert rear - usb.Y == pytest.approx(1.8, abs=0.01)
    room = (cb.at * cb.part.keepout(pockets=False)).bounding_box()  # to the USB-C's room's rear
    for dx in (-3.0, 3.0):
        assert not case.body.is_inside(Vector(usb.X + dx, room.max.Y + 0.05, usb.Z)) and not panel.is_inside(Vector(usb.X + dx, room.max.Y + 0.05, usb.Z)), dx
    rgb = (cb.at * cb.part.datums["rgb_led"]).position
    assert case.windows["control board: rear panel"].is_inside(Vector(rgb.X, y, rgb.Z))
    spec = next(b for b in case.spec.bars if b.key == "control board: top panel")
    plate = [x for x, _ in next(b for b in spec.blocks if b.name == "plate").points]  # without its tongue
    assert (bb.min.X + DIMS.rear_tongue[0], bb.max.X) == pytest.approx((min(plate), max(plate)), abs=1e-3)  # as long as each other
    assert min(plate) == pytest.approx(rear_panel_left(DIMS, cb) - DIMS.panel_longer, abs=1e-3)  # user, Dec 13: longer (the logo)
    assert max(plate) < case.extent[1] - case.walls.corner  # clear of the case's round corner
    assert case.snap_sizes["control board: rear panel"] == ["M"]  # beside the CB's room
    hs = (bb.min.Z + bb.max.Z) / 2
    b = (cb.at * cb.part.board).bounding_box()
    wall, ceiling = b.max.Y + 0.15, _cb_ceiling(cb)  # the board's room's rear
    tl, tt, th = DIMS.rear_tongue
    x = min(plate) - tl / 2
    assert panel.is_inside(Vector(x, wall + 0.05, hs + th / 2 - 0.1)) and panel.is_inside(Vector(x, wall + tt - 0.05, hs - th / 2 + 0.1))  # the tongue
    assert not panel.is_inside(Vector(x, wall + tt / 2, hs + th / 2 + 0.05)) and not panel.is_inside(Vector(x, wall - 0.05, hs))
    assert case.body.is_inside(Vector(x, wall + tt + DIMS.tongue_slot + 0.2, hs)) and case.body.is_inside(Vector(x, wall + tt / 2, hs - th / 2 - DIMS.tongue_slot - 0.2))  # behind it, under it
    assert not case.body.is_inside(Vector(x, wall + tt + DIMS.tongue_slot - 0.05, hs))  # its slot

    # DIMS.tongue_sag more over it: the slot's ceiling is an overhang (user, Dec 16)
    assert not case.body.is_inside(Vector(x, wall + tt / 2, hs + th / 2 + DIMS.tongue_slot + DIMS.tongue_sag - 0.05))
    assert case.body.is_inside(Vector(x, wall + tt / 2, hs + th / 2 + DIMS.tongue_slot + DIMS.tongue_sag + 0.1))
    assert panel.is_inside(Vector(min(plate) + 6.0, wall + 0.1, b.center().Z))  # the wall behind the board
    assert not panel.is_inside(Vector(usb.X + 3.0, wall + 0.3, usb.Z))  # the recess inside: the USB-C's room
    assert panel.is_inside(Vector(usb.X, wall + 0.3, ceiling - 0.2))  # the wall over it (user, Dec 16)
    slider = case.bars["control board: switch slider"]
    knob = (cb.at * cb.part.datums["slide_switch"]).position
    assert slider.is_inside(Vector(knob.X, y, hs))  # its handle in the slot
    assert slider.bounding_box().max.Y == pytest.approx(rear + DIMS.handle[1])  # proud of the rear face
    assert not panel.is_inside(Vector(knob.X + DIMS.switch_travel, y, hs))  # the slot: the handle's travel
    reach = DIMS.handle[0] / 2 + 0.25  # the slot's edge from the handle's middle
    body = slider.bounding_box()  # its body covers the slot at both ends of the travel
    assert body.min.X <= knob.X - DIMS.switch_travel - reach - DIMS.slider_cover + 1e-3 and body.max.X >= knob.X + DIMS.switch_travel + reach + DIMS.slider_cover - 1e-3
    board = (cb.at * cb.part.board).bounding_box()
    z = board.center().Z
    across = slider & Pos(knob.X - 4.0, board.max.Y, z) * Box(0.1, 20.0, 0.1)  # its body's thickness (user, Dec 23, 2026: 1.05 too thin)
    assert DIMS.slider_body == 1.6 and across.bounding_box().size.Y == pytest.approx(DIMS.slider_body, abs=0.01)
    for dx in (0.0, DIMS.switch_travel, -DIMS.switch_travel):  # clear of the board all along its travel
        common = (Pos(dx, 0, 0) * slider) & (cb.at * cb.part.board)
        assert (common.volume if common else 0) < 1e-6, dx
    notch = _board_edge(cb, knob.X - 3.55, knob.X + 6.55)  # the board's edge in front of the fork
    assert notch < board.max.Y - 4.0
    assert slider.is_inside(Vector(knob.X - 2.0, notch + DIMS.slider[0] + 0.05, board.max.Z - 0.1))  # as high as the board
    assert not slider.is_inside(Vector(knob.X - 2.0, notch + DIMS.slider[0] - 0.05, z - 1.0))  # a gap to the board
    y1 = board.max.Y + 1.0  # over the slider's body, in its channel: up to the CB's ceiling (user, Dec 16), then the
    # rear panel's pocket over its guide (user, Dec 20): up to the recess's one ceiling
    top = case.bars["control board: rear panel"].bounding_box().max.Z
    for x in (knob.X - 4.0, body.min.X - 0.1):  # the channel's corner square
        assert not case.body.is_inside(Vector(x, y1, top + 0.05)) and case.body.is_inside(Vector(x, y1, top + 0.2)), x
    xa, xb = _slider_x(DIMS, cb)
    for x in (xa - 0.2, xb + DIMS.switch_travel + 0.2):  # no 0.1 wall between the channel and the rear panel's pockets
        assert not case.body.is_inside(Vector(x, y1, hs)), x
    y2 = board.max.Y - 1.0  # over the fork, behind the board's edge beside the notch
    assert not case.body.is_inside(Vector(knob.X, y2, board.max.Z + DIMS.slider_ceiling - 0.05)) and case.body.is_inside(Vector(knob.X, y2, board.max.Z + DIMS.slider_ceiling + 0.1))
    main = _board_edge(cb, 55.0, 65.0)  # the board's rear edge away from the notch and USB-C's bump
    for zz in (board.max.Z + 1.0, z, board.min.Z - 1.0):  # the case right behind it, over, beside and under the board
        assert case.body.is_inside(Vector(60.0, main + 0.3, zz)), zz


def _meets(a, b, within) -> float:
    """The volume of a and b both inside `within` (0 when nothing)."""
    near = a & within
    if not near.solids():
        return 0.0
    both = near & b
    return both.volume if both.solids() else 0.0


def test_t420_panels_dec20(case):
    """User, Dec 20 (the CB crop printed). The rear panel's recess one ceiling (it had 2.95 over the filler and 4.1
    over the plate): the filler as high as the plate (4.0). Over the slider's body the filler is its top guide,
    DIMS.slider_guide over it (the gap went all the way up: it could lift). The top panel DIMS.top_wall shorter at its rear: a wall
    between its pocket and the recess. A peg on each panel near its tongue (DIMS.peg): the rear panel's forward into the
    case wall behind the CB (Dec 21: a wedge), the top panel's down into its pocket's floor; each panel goes in along its way
    without its peg meeting the case."""
    from build123d import Pos as P, Rot

    from rethink_case.features.cb_panels import _cb_ceiling, _slider_reach

    rp, tp, sl = (case.bars[f"control board: {n}"] for n in ("rear panel", "top panel", "switch slider"))
    cb = case.spec.bays[0]
    r, s = rp.bounding_box(), sl.bounding_box()
    face = case.extent[3] - DIMS.rear_panel
    wall = (cb.at * cb.part.board).bounding_box().max.Y + 0.15
    z1 = r.max.Z  # the plate's top
    assert ceiling_levels(case, r.min.X + 3.0, wall + 0.2, r.max.X - 3.0, face + 1.0, _cb_ceiling(cb) - 0.5, z1 + 1.0) == {round(z1 + BAR_GAP, 2)}  # one
    for x in (80.0, 110.0, 125.0):  # the filler as high as the plate
        assert rp.is_inside(Vector(x, wall + 0.5, z1 - 0.1)), x
    hs = (r.min.Z + z1) / 2  # the handle's middle: the panel's
    guide = hs + _slider_reach(DIMS) + DIMS.slider_cover + DIMS.slider_guide
    assert s.max.Z == pytest.approx(guide - DIMS.slider_guide, abs=1e-3)
    knob = (cb.at * cb.part.datums["slide_switch"]).position
    assert rp.is_inside(Vector(knob.X, wall + 0.5, guide + 0.1)) and not rp.is_inside(Vector(knob.X, wall + 0.5, guide - 0.05))  # its guide
    t = tp.bounding_box()
    assert t.max.Y == pytest.approx(case.extent[3] - 2.0 - 0.5 - DIMS.top_wall, abs=1e-3)
    for x in (80.0, 120.0):  # the wall between the top panel's pocket and the recess, from the CB's ceiling up
        for z in (_cb_ceiling(cb) + 0.2, z1 + 0.5, case.top - 0.3):
            assert case.body.is_inside(Vector(x, wall - 0.5, z)), (x, z)
    side, gap, at = DIMS.peg
    assert side == pytest.approx(4.0)  # user, Dec 21 (2.0: printed round)
    x0 = r.min.X + DIMS.rear_tongue[0]  # both panels' left end
    short, long, leans = DIMS.rear_peg
    for x, deep in ((x0 + at - side / 2 + 0.05, short), (x0 + at + side / 2 - leans - 0.05, long)):  # a wedge: longer on the right
        deep += (0.05 if deep == short else -0.05) * (long - short) / (side - leans)
        assert rp.is_inside(Vector(x, wall - deep + 0.03, hs)) and not rp.is_inside(Vector(x, wall - deep - 0.05, hs)), x
        assert not case.body.is_inside(Vector(x, wall - deep - 0.05, hs)) and case.body.is_inside(Vector(x, wall - deep - gap - 0.1, hs)), x  # its hole, blind
    assert case.body.is_inside(Vector(x0 + at + side / 2 + gap + 0.1, wall - 0.3, hs))  # the case beside it: the wall that holds
    z0 = case.top - DIMS.top_panel
    yc = (t.min.Y + t.max.Y) / 2
    down, under = DIMS.top_peg
    assert tp.is_inside(Vector(x0 + at, yc, z0 - down + 0.05)) and not tp.is_inside(Vector(x0 + at, yc, z0 - down - 0.05))
    low = _cb_ceiling(cb) + under  # user, Dec 21: a floor under it again
    assert not case.body.is_inside(Vector(x0 + at, yc, low + 0.02)) and case.body.is_inside(Vector(x0 + at, yc, low - 0.1)) and low < z0 - down
    button = DIMS.button[0] / 2  # user, Dec 21: the button in the middle of the panel's depth
    switch = (cb.at * cb.part.datums["button"]).position
    zt = t.max.Z - 0.3
    assert all(tp.is_inside(Vector(switch.X, yc + s * (button - 0.2), zt)) for s in (-1, 1))
    assert not any(tp.is_inside(Vector(switch.X, yc + s * (button + DIMS.button[1] / 2), zt)) for s in (-1, 1))
    pin = 0.75  # a seated snap pin meets its socket by about 0.7: the panels' own
    slide = DIMS.rear_tongue[0] + DIMS.tongue_slot
    for dx, a in ((slide, DIMS.rear_turn_in), (0.0, DIMS.rear_turn_in), (0.0, 2.0)):  # the rear panel's way: turned, slid left, turned in
        moved = P(dx, 0, 0) * P(x0, face, 0) * Rot(0, 0, a) * P(-x0, -face, 0) * rp
        assert _meets(moved, case.body, Box(6.0, 4.0, 5.0).moved(Location((x0 + at, wall, hs)))) < 0.05, (dx, a)  # round the peg:
        # its square end rubs 0.03 on its hole at 4° (user, Dec 21: square even if it collides going in)
    zp = z0 + DIMS.top_tongue[1]
    for a in (DIMS.top_tilt_in, 3.0, 1.0):  # the top panel's: tilted about its tongue
        moved = P(x0, 0, zp) * Rot(0, -a, 0) * P(-x0, 0, -zp) * tp
        assert _meets(moved, case.body, Box(6.0, 6.0, 3.0).moved(Location((x0 + at, yc, z0)))) < 1e-4, a
    assert (rp & case.body).volume < pin and (tp & case.body).volume < pin


def test_t420_cb_rear_lip(case):
    """User, Dec 18: something holds the CB's rear edge down (as the AB is held): a lip of case over the board's rear
    edge, behind its parts, 0.1 over the board (the slab's gap); the board slides back under it. Dec 20 (the crop
    printed: the board couldn't be put in under a band 3.0 deep all along): two lips at its rear corners only, 5.0
    wide, 1.0 over the board (BoardSpec.rear_lip 1.15, rear_lip_ends 5.0): x 39.8..44.8 and 130.1..135.1 from y 15.0.
    The PicoBlade's room and the battery cable's channel beside the board stop at the left one."""
    cb = case.spec.bays[0]
    board = (cb.at * cb.part.board).bounding_box()
    top = board.max.Z
    for x in (40.5, 42.0, 44.5, 130.5, 133.0, 134.3):  # the lips, over the board's rear edge
        assert case.body.is_inside(Vector(x, 15.5, top + 0.5)) and not case.body.is_inside(Vector(x, 15.5, top + 0.05)), x
        assert not case.body.is_inside(Vector(x, 14.9, top + 0.5)), x  # in front of them: room
    for x in (46.0, 60.0, 85.0, 118.0, 128.5):  # between them: room up to the board's rear edge
        assert not case.body.is_inside(Vector(x, 15.9, top + 0.5)), x


def test_t420_small_spots_gone(case):
    """User, Dec 18: small faces and a block where features nearly met. The CB bar's FFC cutout as wide as the tunnel
    and BAR_GAP (the blocks beside it end at 48.4 and 75.3, it was 48.6..75.2); the flat bay back to the bar's pocket
    (y -9.55: the step at -9.65 left a 0.1 jog with a small round, x 40.07..40.4); the bar's right hook's root round
    inside the board's room (it cut a round into the wall past x 135.1, y -9.55); no block at x 46.9..48.5, y
    -30.65..-28.65 (the flat bay on to the FFC tunnel)."""
    from rethink_case.checks import small_faces

    bar = case.bars["control board: bar"]
    for face, _, _ in small_faces(bar):  # nothing small at the FFC cutout's walls (item 56's step beside it stays)
        bb = face.bounding_box()
        flat = face.geom_type.name == "PLANE"  # the hooks' root rounds are round, and one sits near 48.4
        assert not (flat and any(bb.min.X - 0.3 < x < bb.max.X + 0.3 and bb.max.X - bb.min.X < 1.0 for x in (48.4, 75.3))), (bb, face.area)
    planes = [f for f in bar.faces() if f.geom_type.name == "PLANE" and abs(f.normal_at().X) > 0.99]
    xs = sorted({round(f.center().X, 2) for f in planes if 47.5 < f.center().X < 80.0})  # 46.95: item 56's step
    assert xs == [48.4, 75.3], xs  # one wall each side of the cutout, as the tunnel ± BAR_GAP
    body = case.body
    assert not body.is_inside(Vector(47.7, -29.65, -1.5))  # the block's place: the flat bay's floor (-2.45) under it
    for face, _, _ in small_faces(body):
        at = face.position_at(0.5, 0.5)
        for x, y in ((135.1, -9.55), (40.2, -9.6), (47.7, -29.65)):
            assert abs(at.X - x) > 1.0 or abs(at.Y - y) > 1.0, (at, face.area)


def test_t420_small_spots_gone_dec19(case):
    """User, Dec 19: the top panel's holes one box round every angle it tilts in by (the turned copies left steps at
    x 123.97, y 9.6); the AB's ceiling cut from the board's top + 0.05 and over its front edge (slivers at y -141.045;
    its port's ledges at x 36.95 and 61.75 stay: the room's own, 0.05 under the cut); no wall between the TrackPoint shield's legs' room and the AB's (x 1.0
    ..2.1, y -109.45..-81.05); the legs' lead-ins gone (x ±130.6, ±144.5)."""
    from rethink_case.checks import small_faces

    body = case.body
    for y in (-108.0, -95.0, -85.0, -82.0):
        assert not body.is_inside(Vector(1.6, y, -2.0)), y  # the wall's place
    assert body.is_inside(Vector(1.6, -95.0, -3.2))  # the floor under it
    spots = ((123.97, 9.6), (2.92, -141.04), (83.78, -141.04), (130.6, 12.0), (144.5, 12.0), (-130.6, 12.0), (-144.5, 12.0))
    for face, _, _ in small_faces(body):
        at = face.center()
        for x, y in spots:
            assert abs(at.X - x) > 0.5 or abs(at.Y - y) > 2.0, (at, face.area)


def test_t420_small_features(case):
    """User, Dec 18: find small faces where features nearly meet, on every keyboard (Case.small_features: smaller than
    1 mm² or narrower than 0.3, not a cutter's own). The T420 has no more than when last looked at (KNOWN_SMALL): a change
    that adds one fails here, with its place and the cutters it lies on."""
    found = case.small_features()
    listed = "\n".join(f"{f['at']} {f['area']} mm2, {f['width']} wide: {f['by']}" for f in found)
    assert len(found) <= KNOWN_SMALL, listed


def test_t420_sharp_ledge(case):
    """User, Dec 16: the ledge in front of the rear lip (y 1.65, z 5.4) stays sharp: no rim round there."""
    for x in (-110.0, -50.0, 5.0):
        assert case.body.is_inside(Vector(x, 1.7, 5.35)), x


def test_t420_bars_print(case):
    """Each part as it prints: on the bed, fits the printer; the panels with their windows."""
    for name, (part, windows) in case.bars_printed().items():
        assert part.bounding_box().min.Z == pytest.approx(0, abs=1e-6), name
        assert fits(part, Pos(), H2D)[0], name
        assert (windows is not None) == (name in case.windows), name


def test_t420_cable_channels(case):
    """The FFC cables' way from the AB's rear edge to the CB's front is open, under the plate; the bars over it
    have a cutout for them under their top skin. The keyboard's cables (a template: keyboards/t420_keyboard.py) have room
    under the plate, up the step to the rear strip and under it."""

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    cb = next(b for b in case.spec.bays if b.name == "control board")
    x = (cb.at * cb.part.datums["ffc_34"]).position.X
    a, c = (ab.at * ab.part.board).bounding_box(), (cb.at * cb.part.board).bounding_box()
    for y in (a.max.Y + 3.0, (a.max.Y + c.min.Y) / 2, c.min.Y - 25.0):
        assert not case.body.is_inside(Vector(x, y, -1.0)), y
    for y in (c.min.Y - 3.0, c.min.Y - 10.0):  # the tunnel goes on under the CB bar (user, Dec 11)
        low = case.bottom_z(x, y) + DIMS.ffc_floor
        assert not case.body.is_inside(Vector(x, y, low + 0.2)) and case.body.is_inside(Vector(x, y, low - 0.3)), y
    floor = case.bottom_z(x, -50.0) + DIMS.ffc_floor  # the tunnel: down to DIMS.ffc_floor over the underside (user, Dec 10)
    assert not case.body.is_inside(Vector(x, -50.0, floor + 0.2)) and case.body.is_inside(Vector(x, -50.0, floor - 0.3))
    for name, y, rib, board in (("adapter board", a.max.Y + 3.0, a.max.Y + 0.75, a), ("control board", c.min.Y - 3.0, c.min.Y - 0.75, c)):
        bar = case.bars[f"{name}: bar"]
        top = bar.bounding_box().max.Z
        assert not bar.is_inside(Vector(x, y, top - DIMS.bar_skin - 0.2)) and bar.is_inside(Vector(x, y, top - DIMS.bar_skin / 2)), name
        assert not bar.is_inside(Vector(x, rib, board.center().Z)), name  # through the rib: it bridges the cables
    names = {r.name for r in case.keyboard.spec.room}
    assert {"cables under the plate", "cables up the step 1", "cables' bracket under the rear strip"} <= names


def test_t420_battery_bar_under_the_keyboards_cables(case):
    """The keyboard's cables measured (user, Dec 17): they slope up the step over the battery bar's front, the
    bracket over its middle. The bar stays flat (it prints on its top face), 0.15 under the lowest of their rooms
    over it, in front of the envelope over all of the hole's way (user, Dec 18). The cell under the bracket (user,
    Dec 18: 1.1 thick, the battery 0.35 lower, then 0.2 more). The envelope's top flat, as high as the cell's room
    (user, Dec 18: 7.0 over the hole's floor, 6.5 + 0.5; it met the keyboard's bracket and cables at 7.75). The bar's
    +X+Y corner cut away (user, Dec 18): the 503450's cable comes up out of the store there."""
    from build123d import Part

    from rethink_case.keyboard import _prism

    kb = case.keyboard
    bar = case.bars["battery: bar"]
    b = bar.bounding_box()
    over = [r for r in kb.spec.room if r.name.startswith(("cables up the step", "cables' bracket", "cables under the plate"))]
    hit = [r for r in over if min(y for _, y in r.points) < b.max.Y and max(y for _, y in r.points) > b.min.Y]
    assert b.max.Z == pytest.approx(min(r.z0 for r in hit) - 0.15, abs=1e-3)
    envelope, battery = case.bars["battery: envelope"], next(b for b in case.spec.bays if b.name == "battery")
    hole = battery.hole.points
    floor = envelope.bounding_box().min.Z
    tops = sorted({round(f.center().Z, 2) for f in envelope.faces() if f.normal_at().Z > 0.99})[-2:]
    assert tops == [round(floor + 7.0, 2), 2.05]  # and DIMS.envelope_rest's (user, Dec 23)
    assert envelope.is_inside(Vector(-20.0, -15.5, floor + 6.9))  # under the bracket's and the stairs' rooms: not cut
    for r in over:
        room = Part(_prism(r.face(), r.z0 - 0.1, r.z1).wrapped)
        assert (bar & room).volume < 1e-6, r.name
        assert (battery.shape() & Part(_prism(r.face(), r.z0, r.z1).wrapped)).volume < 1e-6, r.name  # the cell (Dec 18)
    plate = next(k for k in next(s for s in case.spec.bars if s.key == "battery: bar").blocks if k.name == "plate")
    assert min(y for _, y in plate.points) == pytest.approx(min(y for _, y in hole) + BAR_GAP, abs=1e-3)  # the way's front
    assert max(y for _, y in plate.points) == pytest.approx(envelope.bounding_box().min.Y - BAR_GAP, abs=1e-3)  # the envelope's front

    end, back, z = max(x for x, _ in battery.hole.points) - BAR_GAP, max(y for _, y in plate.points), plate.z0 + 0.9
    assert not bar.is_inside(Vector(end - DIMS.battery_bar_corner[0] + 0.5, back - DIMS.battery_bar_corner[1] + 0.5, z))  # the corner cut away
    assert bar.is_inside(Vector(end - DIMS.battery_bar_corner[0] - 0.5, back - 0.5, z)) and bar.is_inside(Vector(end - 0.5, back - DIMS.battery_bar_corner[1] - 0.5, z))


def test_t420_drain_slots(case):
    """Under the plate's cutouts at its front edge (user, Dec 17): a slot straight down through the floor, open into
    the pocket up to the plate's top, the lip over it closed (not seen from the top)."""
    from rethink_case.keyboards.t420_keyboard import DRAINS, WIDTH

    body = case.body
    for x0, x1, edge in DRAINS:
        x, y = (x0 + x1) / 2 - WIDTH / 2, edge - 1.0
        bottom = case.bottom_z(x, y)
        for z in (bottom + 0.2, bottom + 3.0, 0.0, 2.2):
            assert not body.is_inside(Vector(x, y, z)), (x0, z)
        assert body.is_inside(Vector(x, y, 2.5)) and body.is_inside(Vector(x, y, 3.8)), x0  # the lip over it (the palm rest's top 4.0)
        assert not body.is_inside(Vector(x, edge + DIMS.drain[1] - 0.2, -1.0)), x0  # under the plate's edge
        for side in (x0 - DIMS.drain[0] - 0.3, x1 + DIMS.drain[0] + 0.3):
            assert body.is_inside(Vector(side - WIDTH / 2, y, -3.0)), (x0, side)  # only as wide as asked


def test_t420_flat_bay(case):
    """Between the battery's hole and the CB's room (user, Dec 10; Dec 17: the hole 4.8 short of the CB's room,
    Framework's cable is short); the battery cable's channel to the CB's battery connector, back only as far as the
    PicoBlade's room (Dec 18). User, Dec 18 (it was a mess of floors and walls): one floor at the battery bar's
    underside from the CB's way's front back to the board's front, and beside the board back to the cable's channel;
    no wall in front of the board or beside it (the room's wall only under the channel, its edge not rounded); both
    sockets in that floor, the CB bar's left post down to it; the battery bar's right socket in front of the CB bar
    (the CB bar not cut)."""
    from rethink_case.features.battery import cable_exit_y

    cb = next(b for b in case.spec.bays if b.name == "control board")
    battery = next(b for b in case.spec.bays if b.name == "battery")
    board = (cb.at * cb.part.board).bounding_box()
    base = board.max.Z + BAR_GAP  # the CB bar's underside
    room = cb.keepout(case.up, pockets=False).bounding_box()
    hx1 = max(x for x, _ in battery.hole.points)
    assert room.min.X - hx1 == pytest.approx(4.8, abs=1e-6)
    assert len(case.snaps["control board: bar"]) == len(case.snaps["battery: bar"]) == 2, case.notes  # every socket fits
    left = min((p.position for p, _ in case.snaps["control board: bar"]), key=lambda v: v.X)
    right = max((p.position for p, _ in case.snaps["battery: bar"]), key=lambda v: v.X)
    floor = right.Z  # the battery bar's underside: its pins start there
    assert left.Z == pytest.approx(floor, abs=1e-6)  # the CB bar's left post down to the floor
    assert room.min.X < left.X < room.min.X + 4.0  # in the CB's way
    cb_bar = case.bars["control board: bar"]
    assert hx1 < right.X - 3.5 and right.Y + 4.25 < cb_bar.bounding_box().min.Y  # in front of the CB bar
    assert cb_bar.is_inside(Vector(left.X + 1.5, left.Y + 2.0, floor + 0.2))  # its post
    spec = next(b for b in case.spec.bars if b.key == "control board: bar")
    assert [c.name for c in spec.cuts] == ["FFC cables"]  # not cut round the battery bar
    body = case.body
    # one floor: beside the hole, in front of the board, beside the board, round the sockets
    for x, y in ((hx1 + 1.0, -20.0), (room.min.X + 3.0, -20.0), (room.min.X + 6.0, -24.0), (hx1 + 1.0, -21.0)):
        assert not body.is_inside(Vector(x, y, floor + 0.3)) and body.is_inside(Vector(x, y, floor - 0.3)), (x, y)
    for x in (hx1 + DIMS.cable_edge + 0.1, room.min.X - 0.5):  # beside the board: the cable channel's floor (user, Dec 18: from its front)
        assert not body.is_inside(Vector(x, -9.0, base + 0.5)) and body.is_inside(Vector(x, -9.0, base + 0.1)), x
    for x in (44.0, 100.0, 131.0):  # the CB bar on the floor under it (user, Dec 18: it floated): 0.1 at most
        col = cb_bar & Pos(x, -20.0, 0.0) * Box(0.05, 0.05, 30.0)
        z = col.bounding_box().min.Z
        assert body.is_inside(Vector(x, -20.0, z - 0.15)), x
    for x, y in ((37.4, -24.1), (39.3, -5.05)):  # the two walls that were there (user, Dec 18)
        assert not body.is_inside(Vector(x, y, base + 1.0)), (x, y)
    assert body.is_inside(Vector(room.min.X - 0.5, 5.0, base - 0.5))  # the wall beside the board, under the channel
    assert body.is_inside(Vector(room.min.X - 0.05, 10.0, base + 0.15))  # its edge sharp (SHARP)
    assert not body.is_inside(Vector(room.min.X - 0.5, 5.0, base + 1.0))  # the battery cable's channel
    assert not body.is_inside(Vector(hx1 + 1.0, cable_exit_y(DIMS, battery.part), base + 1.0))  # out of the envelope's end
    assert body.is_inside(Vector(hx1 + 2.0, 16.6, base + 2.0))  # the channel only as far back as the PicoBlade's room
    # the edge the battery's cable goes over, from the hole up to the channel: rounded (user, Dec 21: it pinched)
    r, zf = DIMS.cable_edge, 0.3
    for a in (20.0, 45.0, 70.0):
        x, z = (hx1 + r - q * math.cos(math.radians(a)) for q in (r + 0.1, r - 0.1)), (zf - r + q * math.sin(math.radians(a)) for q in (r + 0.1, r - 0.1))
        out, into = zip(x, z)
        assert not body.is_inside(Vector(out[0], 0.565, out[1])) and body.is_inside(Vector(into[0], 0.565, into[1])), a


def test_t420_envelope_held_down(case):
    """User, Dec 18 (as the adapter board): where the case is over the battery's hole (behind the keyboard's room),
    ledges along its left and rear walls DIMS.hold[1] over the envelope, the ceiling between them DIMS.hold[2] over it; under the
    keyboard the hole open up into the keyboard's room (the envelope's way out: forward, then up)."""

    envelope = case.bars["battery: envelope"].bounding_box()
    top, body = envelope.min.Z + 7.0, case.body  # its flat top (the corner under the keyboard is higher)
    for x, y, z in ((envelope.min.X + 0.5, 10.0, top + DIMS.hold[1]), (-20.0, envelope.max.Y - 0.5, top + DIMS.hold[1]), (-20.0, 10.0, top + DIMS.hold[2])):
        assert not body.is_inside(Vector(x, y, z - 0.05)) and body.is_inside(Vector(x, y, z + 0.05)), (x, y, z)
    assert not body.is_inside(Vector(-20.0, -5.0, 2.0))  # under the keyboard: open
    assert not body.is_inside(Vector(-20.0, -5.0 - 21.0, top + 0.5))  # where it lifts out


def test_t420_control_board_bar(case):
    """User, Dec 11: its right hook wider towards -X, from just right of the 2.54 header (R5 under its last column is
    further in than the hook reaches); a pit in front of its right end, past the CB's way, to lift it by."""

    cb = next(b for b in case.spec.bays if b.name == "control board")
    b = (cb.at * cb.part.board).bounding_box()
    bar = case.bars["control board: bar"]
    z, tip = b.max.Z + BAR_GAP + 0.5, b.min.Y + DIMS.hook_lip - 0.2  # in the hooks, over the board
    assert bar.is_inside(Vector(b.max.X - 7.4, tip, z)) and bar.is_inside(Vector(b.max.X - 2.0, tip, z))
    assert not bar.is_inside(Vector(b.max.X - 9.0, tip, z)) and not bar.is_inside(Vector(b.max.X - 7.4, b.min.Y + DIMS.hook_lip + 0.2, z))
    front, base = bar.bounding_box().min.Y, b.max.Z + BAR_GAP
    rx = case.snaps["control board: bar"][1][0].position.X  # its right pin
    for zz in (base - 1.0, base + 1.0):  # the pit: from under its underside up into the keyboard's room
        assert not case.body.is_inside(Vector(rx, front - 2.0, zz)), zz

    pit = next(b for b in case.spec.bars if b.key == "control board: bar").pry[0]  # user, Dec 11: DIMS.finger_under under the
    xs, ys = [x for x, _ in pit.points], [y for _, y in pit.points]  # bar, short of its round corner (no slivers)
    assert pit.r == DIMS.finger_round and max(ys) == pytest.approx(front + DIMS.finger_under) and max(xs) <= bar.bounding_box().max.X - DIMS.bar_round - 0.5 + 1e-6
    assert not case.body.is_inside(Vector(rx, front + DIMS.finger_under - 0.2, base - 1.0))

    back = b.min.Y - 0.15  # the rib's back: the board's room's front (user, Dec 13: its pocket cut 0.1 into the room's
    room = case.rooms["control board"].bounding_box()  # end walls)
    for x in (room.max.X + 0.05,):  # the left one gone (user, Dec 18: no wall in front of the board, the flat bay)
        assert case.body.is_inside(Vector(x, back - DIMS.stop_rib / 2, (b.min.Z + base) / 2)), x
    # user, Dec 15: the rib DIMS.stop_rib wide, down to the room's floor where the room is that deep (the box under the
    # board), as deep as the board at the room's ends; the keel DIMS.keel under the plate in front of it; not over the
    # FFC cables
    x = (b.min.X + b.max.X) / 2 + 20.0
    assert bar.is_inside(Vector(x, back - DIMS.stop_rib + 0.1, b.min.Z - 1.8))
    assert bar.is_inside(Vector(x, back - DIMS.stop_rib - 2.0, b.min.Z - 1.8))  # in front of it on the deeper floor too (user, Dec 18)
    assert bar.is_inside(Vector(b.max.X - 1.0, back - 0.5, b.min.Z + 0.1)) and not bar.is_inside(Vector(b.max.X - 1.0, back - 0.5, b.min.Z - 0.5))
    assert bar.is_inside(Vector(x, back - DIMS.stop_rib - 2.0, base - DIMS.keel + 0.1))
    ffc = (cb.at * cb.part.datums["ffc_34"]).position.X
    assert not bar.is_inside(Vector(ffc, back - DIMS.stop_rib - 2.0, base - 0.3)) and not bar.is_inside(Vector(ffc, back - 1.0, b.min.Z - 1.0))


def test_t420_bars_open_over(case):
    """User, Dec 13: over a bar the case is open up into the keyboard's room, its pocket's walls straight up: no
    ledge round its top (a room of its own, 0.05 bigger, left them; Dec 13)."""
    from build123d import GeomType

    for key in ("control board: bar", "battery: bar", "adapter board: bar"):
        spec = next(b for b in case.spec.bars if b.key == key)
        top = max(b.z1 for b in spec.blocks)
        bb = case.bars[key].bounding_box()
        for f in case.body.faces():
            if f.geom_type == GeomType.PLANE and abs(f.normal_at().Z) > 0.999 and f.area > 0.3:  # not a round's patch
                fb = f.bounding_box()
                at = fb.max.X > bb.min.X - 1 and fb.min.X < bb.max.X + 1 and fb.max.Y > bb.min.Y - 1 and fb.min.Y < bb.max.Y + 1
                assert not (at and abs(fb.center().Z - top) < 0.02), (key, fb)  # the old room's floor: the bar's top
        x, y = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
        assert not case.body.is_inside(Vector(x, y, top + BAR_GAP + 0.1)), key  # open over its middle


def _caps(shape) -> int:
    """How many small upright flat faces with a level round's arc `shape` has: a rim's round ending where it shows."""
    from build123d import GeomType
    from OCP.BRepAdaptor import BRepAdaptor_Curve

    found = 0
    for f in shape.faces():
        if f.area < 0.6 and f.geom_type == GeomType.PLANE and abs(f.normal_at().Z) < 1e-6:
            found += any(e.geom_type == GeomType.CIRCLE and abs(BRepAdaptor_Curve(e.wrapped).Circle().Axis().Direction().Z()) < 1e-3 for e in f.edges())
    return found


def test_rounds_go_up_their_corner():
    """User, Dec 13: a corner's round in its place, not under it (a kite drawn clockwise faces down: extruded
    without a direction it went down); the rims round a pillar's top with the corners' arcs (one chain, one radius),
    and turn about a pit's corners (a rolling ball's: no end to see, no step)."""
    from build123d import Box, Pos, Rectangle

    from rethink_case.case import _corner_rounds, _rim_rounds

    outline = Rectangle(10, 10).wire()
    base = Pos(0, 0, 1) * Box(10, 10, 2)
    pillar = base + Pos(0, 0, 4.5) * Box(3, 3, 5)  # its 4 corners z 2..7, each way round
    tools = _corner_rounds(pillar, (1.0, 0.5), outline, 20.0, lambda x, y: 0.0, [])
    assert len(tools) == 4 and all(t.bounding_box().min.Z == pytest.approx(2.0 - 0.0, abs=1e-6) and t.bounding_box().max.Z == pytest.approx(7.0) for t in tools)
    rounded = pillar - tools
    stats = {}
    rims = _rim_rounds(rounded, (0.5, 0.25), outline, 20.0, lambda x, y: 0.0, [], [], stats)
    assert len(rims) == 8 and stats["chains"] == 1 and not stats["dropped"]  # its top: 4 lines, 4 arcs
    a = 0.25 * (1 - math.pi / 4)  # the piece's cross-section
    centroid = 1.0 - 0.5 * (10 - 3 * math.pi) / (12 - 3 * math.pi)  # its middle's distance from the corners' axes
    done = rounded - rims
    assert done.is_valid and rounded.volume - done.volume == pytest.approx(4 * 1.0 * a + 2 * math.pi * centroid * a, rel=1e-6)
    pit = Pos(0, 0, 5) * Box(10, 10, 10) - Pos(0, 0, 8) * Box(3, 3, 6)  # a pit from z 5 up: its rim's corners point in
    rims = _rim_rounds(pit, (0.5, 0.25), outline, 20.0, lambda x, y: 0.0, [], [])
    assert len(rims) == 8  # 4 lines as long as the pit's sides, 4 turns about its corners
    done = pit - rims
    turn = 0.5 * (10 - 3 * math.pi) / (12 - 3 * math.pi)  # the cross-section's middle from the corner's vertical line
    assert done.is_valid and pit.volume - done.volume == pytest.approx(4 * 3.0 * a + 4 * (math.pi / 2) * turn * a, rel=1e-6)
    assert not done.is_inside(Vector(1.5 + 0.1, 1.5 + 0.1, 10.0 - 0.05)) and _caps(done) == 0


def test_rims_fade_out_where_their_end_would_show():
    """User, Dec 13: a round's end showing (a small flat face with the round's arc), at a pocket's rim where a
    part sits on one side (that rim stays sharp): the rims next to it fade out over their last 4r, the profile
    moving out of the corner till the circle takes nothing. One chain, one radius; the volume as the profile's area
    over the fade."""
    from build123d import Box, Pos, Rectangle

    from rethink_case.case import _rim_rounds

    pocket = Pos(0, 0, 2.5) * Box(20, 20, 5) - Pos(0, 0, 4) * Box(6, 6, 2)
    part = (Pos(0, 3.45, 5.5) * Box(4, 1.1, 1)).bounding_box()  # over the rim at y 3, clear of the ones at x -3, 3
    stats = {}
    tools = _rim_rounds(pocket, (0.5, 0.25), Rectangle(20, 20).wire(), 30.0, lambda x, y: 0.0, [], [part], stats)
    done = pocket - tools
    assert stats["rims"] == 3 and stats["chains"] == 1 and stats["fades"] == 2 and not stats["dropped"]
    assert done.is_valid and _caps(done) == 0 and min(f.area for f in done.faces()) > 1e-3
    r, shift = 0.5, 1.15 * 0.5 * (1 - math.sqrt(0.5))

    def taken(s: float, n: int = 400) -> float:  # the profile's area, the circle moved s out of the wall and s up
        c = r - s
        return sum(max(0.0, min(c, c - math.sqrt(max(0.0, r * r - (c - (i + 0.5) * c / n) ** 2)))) * c / n for i in range(n))

    fade = sum(taken(shift * (k + 0.5) / 200) for k in range(200)) * 2.0 / 200  # over 4r: 2.0
    a = r * r * (1 - math.pi / 4)
    turn = r * (10 - 3 * math.pi) / (12 - 3 * math.pi)
    assert pocket.volume - done.volume == pytest.approx(6 * a + 2 * 4 * a + 2 * fade + 2 * (math.pi / 2) * turn * a, rel=2e-4)
    assert done.is_inside(Vector(3.02, 2.97, 4.98)) and not done.is_inside(Vector(3.05, 1.0, 4.95))  # sharp at its end, round 2 before


def test_rim_ends_before_a_round_corner():
    """User, Dec 13: a round's end showing where a raised block's round corner stands on the rim's wall (its wall
    flush with the rim's): the floor narrows to nothing there, a round would cut into the corner. The rim fades out
    before it, the corner's foot as it was."""
    from build123d import Axis, Box, Pos, Rectangle, fillet

    from rethink_case.case import _rim_rounds

    base = Pos(0, 0, 2.5) * Box(20, 20, 5) - Pos(0, -6.5, 3.5) * Box(20, 7, 3)  # a step down along y -3
    block = Pos(4, 0, 6) * Box(4, 6, 2)
    block = fillet(block.edges().filter_by(Axis.Z).sort_by_distance(Vector(2, -3, 6))[0], 1.0)  # touches y -3 at x 3
    body = base + block
    stats = {}
    tools = _rim_rounds(body, (0.5, 0.25), Rectangle(20, 20).wire(), 30.0, lambda x, y: 0.0, [], [], stats)
    done = body - tools
    assert stats["set_back"] == 1 and done.is_valid and _caps(done) == 0 and min(f.area for f in done.faces()) > 1e-3
    assert done.is_inside(Vector(2.9, -2.95, 5.02)) and not done.is_inside(Vector(0, -2.95, 4.95))


def test_rims_turn_up_vertical_rounds():
    """User, Dec 13 (vertical meeting horizontal): a window through a wall, its corners rounded (their rounds rise from
    the sill): the sill's rims turn up into them about the corners' lines (a rolling ball's: no fade, no end to see)
    when their radii match. A smaller round on the sill: the corners asked for one as small (refit), then both
    turn."""
    from build123d import Box, Pos, Rectangle

    from rethink_case.case import _corner_rounds, _rim_rounds

    outline = Rectangle(20, 20).wire()
    body = Pos(0, 0, 1) * Box(20, 20, 2) + Pos(0, 0, 5) * Box(20, 4, 6) - Pos(0, 0, 6) * Box(4, 4, 2)  # the wall z 2..8,
    # y -2..2 (its top the case's), its window x -2..2, z 5..7

    def rounded(r: float, rim: float, caps=None):
        made, stats = {}, {}
        shape = body - _corner_rounds(body, (r, r / 2), outline, 8.0, lambda x, y: 0.0, [], caps, made)
        return shape, _rim_rounds(shape, (rim, rim / 2), outline, 8.0, lambda x, y: 0.0, [], [], stats), made, stats

    def turned(r: float) -> float:  # the volume a rim of r takes, from corner to corner, and its turns at both ends
        return r * r * (1 - math.pi / 4) * 4.0 + 2 * (math.pi / 2) * r**3 * (5 / 6 - math.pi / 4)

    shape, tools, made, stats = rounded(1.0, 1.0)
    assert len(made) == 4 and set(made.values()) == {1.0}
    assert stats["feet"] == 4 and stats["feet_faded"] == 0 and stats["fades"] == 0 and stats["radii"] == {1.0: 2}
    done = shape - tools
    assert done.is_valid and _caps(done) == 0 and min(f.area for f in done.faces()) > 1e-3
    assert shape.volume - done.volume == pytest.approx(2 * turned(1.0), rel=1e-6)
    assert not done.is_inside(Vector(2.1, 1.95, 4.95)) and done.is_inside(Vector(2.5, 1.0, 4.0))  # round under the corner
    shape, tools, made, stats = rounded(1.0, 0.5)  # the sill's round smaller: it fades out, the corners asked for 0.5
    assert stats["feet"] == 0 and stats["feet_faded"] == 4
    assert sorted((round(x, 4), round(y, 4), round(z, 4), r) for (x, y, z), r in stats["refit"]) == [(x, y, 5.0, 0.5) for x in (-2.0, 2.0) for y in (-2.0, 2.0)]
    shape, tools, made, stats = rounded(1.0, 0.5, {key: 0.5 for key in made})
    assert set(made.values()) == {0.5} and stats["feet"] == 4 and stats["fades"] == 0 and not stats["refit"]
    done = shape - tools
    assert done.is_valid and _caps(done) == 0 and shape.volume - done.volume == pytest.approx(2 * turned(0.5), rel=1e-6)


def test_corner_rounds_past_a_small_round():
    """User, Dec 13 (the CB room's end): a pocket's small round corner (R 0.4) cut short by a room's wall left a sharp
    edge where the wall meets it. The corner where the flat walls would meet is rounded instead, its round taking
    the small one's place; walls that meet exactly (not at their edge's ends: a sliver face)."""
    from build123d import Axis, Box, GeomType, Pos, Rectangle, fillet
    from OCP.BRepAdaptor import BRepAdaptor_Surface

    from rethink_case.case import _corner_rounds

    block = Pos(3, 3, 3.5) * Box(6, 6, 3)
    block = fillet(block.edges().filter_by(Axis.Z).sort_by_distance(Vector(0, 0, 3))[0], 0.4)
    body = Pos(0, 0, 1) * Box(20, 20, 2) + (block - Pos(-2.4, 3, 3.5) * Box(5, 10, 3))  # its wall at x 0.1 cuts the round
    tools = _corner_rounds(body, (1.0, 0.5, 0.25), Rectangle(20, 20).wire(), 30.0, lambda x, y: 0.0, [])
    done = body - tools
    arcs = [BRepAdaptor_Surface(f.wrapped).Cylinder() for f in done.faces() if f.geom_type == GeomType.CYLINDER]
    assert len(tools) == 4 and done.is_valid and min(f.area for f in done.faces()) > 1e-3
    assert all(a.Radius() == pytest.approx(1.0) for a in arcs) and any((a.Location().X(), a.Location().Y()) == pytest.approx((1.1, 1.0)) for a in arcs)


def test_corner_rounds_two_round_walls():
    """User, Dec 13: corners where two round walls meet (a round next to a round) stayed sharp: the circle that
    touches both, its middle as far from each wall's axis as from the wall, less r. A lens (two posts' overlap): r 1
    too big for it, r 0.5's rounds would meet (each takes 1.45 of 2.89 along a wall), r 0.25."""
    from build123d import Cylinder, Pos, Rectangle

    from rethink_case.case import _corner_rounds

    lens = Pos(-1.5, 0, 3.5) * Cylinder(2.0, 3) & Pos(1.5, 0, 3.5) * Cylinder(2.0, 3)
    body = Pos(0, 0, 1) * Box(20, 20, 2) + lens  # its corners at (0, +-1.32), z 2..5
    tools = _corner_rounds(body, (1.0, 0.5, 0.25), Rectangle(20, 20).wire(), 30.0, lambda x, y: 0.0, [])
    done = body - tools
    assert len(tools) == 2 and done.is_valid and min(f.area for f in done.faces()) > 1e-3
    top = math.sqrt(1.75**2 - 1.5**2) + 0.25  # the round's circle's top, under the tip at 1.32: taken over it, kept under
    assert not done.is_inside(Vector(0, top + 0.1, 3.5)) and done.is_inside(Vector(0, top - 0.05, 3.5))


def test_t420_assembly_movie(case):
    """User, Dec 11: every part goes in, step by step, in the viewer. The movie's paths as the viewer makes them,
    every track through the viewer's own checks, no `[ ] . :` in its path (user, Dec 11: the bars stood still: three.js
    reads them as part of the path); every piece moves, in time order, and ends where it rests. The
    keyboard's pose at the end of its way out (turned about its pivot, then moved) is where the way out takes it."""
    from build123d import Axis
    from ocp_tessellate.convert import to_ocpgroup
    from ocp_viewer_core.animation import Animation
    from ocp_viewer_core.show import _collect_paths

    from rethink_case.assembly import Pose
    from rethink_case.bench import assembly_movie

    movie = assembly_movie(DIMS, case, "T420")
    paths = _collect_paths(to_ocpgroup(movie.compound())[0], "")

    class Viewer:
        def get_last_paths(self):
            return paths

    film = Animation(Viewer())
    for track in movie.tracks():
        film.add_track(*track)
        assert not re.search(r"[\[\].:]", track[0]), track[0]  # three.js reads these as part of the path: no move
    assert set(movie.pieces) >= {*BARS, "control board", "battery", "adapter board", "keyboard", "screw 1", "screw 2"}
    for name, keys in movie.keys.items():
        times = [t for t, _ in keys]
        assert len(keys) > 2 and keys[-1][1] == Pose(), name
        assert times == sorted(times) and len(set(times)) == len(times), name
    assert 20.0 < film.max_duration < 60.0
    kb, piece = case.keyboard, movie.pieces["keyboard"]
    out = next(p for _, p in movie.keys["keyboard"] if p is not None and p.angle and p.at[2] == 0)  # pushed in, tilted
    moved = Pos(*out.at) * kb.body().rotate(Axis(piece.pivot, (1, 0, 0)), out.angle)
    assert tuple(moved.bounding_box().min) == pytest.approx(tuple(kb.placed().bounding_box().min), abs=1e-3)
    ab, piece = next(b for b in case.spec.bays if b.name == "adapter board"), movie.pieces["adapter board"]  # it turns too
    keep = ab.keepout(case.up)
    for n, pose in enumerate(p for _, p in list(reversed(movie.keys["adapter board"]))[:4]):  # at rest, back, turned, on back
        shown = Pos(*pose.at) * keep.rotate(Axis(piece.pivot, (1, 0, 0)), pose.angle)
        assert (shown.center() - ab.placed(keep, list(ab.removal[:n])).center()).length < 1e-3, n


def test_viewer_names():
    """three.js reads `[ ] . : /` in a node's name as part of a path (user, Dec 11: the bars didn't move)."""
    from rethink_case.assembly import node

    assert node("control board: bar") == "control board - bar"
    assert node("a.b[1]/c:d") == "a_b_1__c_d"


def test_export_folders():
    """User, Dec 11: in 3D-models, release/ (the parts to print, a folder per keyboard and universal/) and tests/
    (test geometry: fit gauges, crops), next to build123d/."""
    from rethink_case import RELEASE, TESTS

    assert RELEASE.parent == TESTS.parent and RELEASE.parent.name == "3D-models" and (RELEASE.parent / "build123d").is_dir()
    assert (RELEASE.name, TESTS.name) == ("release", "tests")
    assert (RELEASE / "universal" / "ffc_guide.step").is_file()


def test_t420_control_board_clear_of_the_keyboard(case):
    """The CB 3 further back and 1.5 higher (user, Dec 10): its battery connector behind the keyboard's rear strip
    on its way in (its room); the CB bar's top under the rear strip."""
    cb = next(b for b in case.spec.bays if b.name == "control board")
    connector = [c for c in cb.part.components if any(p.startswith("GWF-125186") for p in c.path)]
    assert connector and not any(touches(cb.at * c.shape, case.rooms["keyboard"]) for c in connector)
    assert case.bars["control board: bar"].bounding_box().max.Z <= 2.1 - BAR_GAP - 0.1 + 1e-6


def test_t420_adapter_board_ceiling(case):
    """One level over the AB (user, Dec 10: no 2 steps to support; Dec 13: over its front edge too): open over the
    board as high as its way out goes."""

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    k = ab.keepout(case.up).bounding_box()
    z = k.max.Z + 0.5  # over its room at rest
    for y in (k.min.Y + 0.2, k.min.Y + DIMS.ab_lip / 2, k.min.Y + DIMS.ab_lip + 0.5, (k.min.Y + k.max.Y) / 2, k.max.Y - 0.5):
        assert not case.body.is_inside(Vector(30.0, y, z)), y
    for x in (10.0, 30.0, 70.0):  # under the lip: one level, its front a plane (a rectangle, user Dec 10)
        assert not case.body.is_inside(Vector(x, k.min.Y + 0.02, k.max.Z - 0.1)), x
        assert case.body.is_inside(Vector(x, k.min.Y - 0.1, k.max.Z - 0.1)), x


def test_t420_adapter_board_lips(case):
    """User, Dec 23, 2026: the lips over the AB's front edge one with the front wall and the floor in front of the board: they
    ended 0.65 short of the wall, nothing under that gap. Dec 28: their undersides at 45°, as the E480's."""
    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    b = (ab.at * ab.part.board).bounding_box()
    for x in (6.0, 12.0, 77.0, 82.0) if case.body.is_inside(Vector(12.0, b.min.Y + 0.5, -1.5)) else (6.0, 77.0, 82.0):
        for y in (b.min.Y - 1.2, b.min.Y - 0.9, b.min.Y - 0.5, b.min.Y - 0.2):
            assert all(case.body.is_inside(Vector(x, y, z)) for z in (-4.0, -3.05, -2.95, -2.0, -0.2)), (x, y)
        for y in (0.1, 0.8):  # from 0.15 in front of the board, 0.1 over it, up at 45°
            z = b.max.Z + 0.1 + 0.15 + y
            assert case.body.is_inside(Vector(x, b.min.Y + y, z + 0.1)) and not case.body.is_inside(Vector(x, b.min.Y + y, z - 0.1)), (x, y)


def test_t420_front_lip(case):
    """User, Dec 23, 2026: a second lip hides the plate's front edge, HIDE over it, 0.3 over the plate; open over the tabs (they reach
    further forward than the keyboard is pushed back) and at the TrackPoint buttons; its underside slopes up to its edge: no
    supports, nothing sags onto the plate. The case's corner
    left of the arrows R2.5: the plate's own round there met it."""
    from rethink_case.keyboards.t420_keyboard import HIDE, INNER, LIP_RISE, NOTCH, TABS

    assert 0.7 < HIDE < 1.0 and INNER >= 2.0
    assert LIP_RISE / (HIDE + 0.15) > math.tan(math.radians(30.0))
    body = case.body
    for x, plate in ((-130.0, -124.6), (-95.0, -124.6), (60.0, -124.6), (135.0, -131.6)):
        edge = plate + HIDE
        assert body.is_inside(Vector(x, edge - 0.05, 3.4)) and not body.is_inside(Vector(x, edge + 0.05, 3.4)), x
        for back in (0.05, 0.45, 0.85):  # this far from its edge
            z = 2.6 + LIP_RISE * (1.0 - back / (HIDE + 0.15))
            assert not body.is_inside(Vector(x, edge - back, z - 0.04)) and body.is_inside(Vector(x, edge - back, z + 0.04)), (x, back)
    for tab in TABS:
        x, plate = (tab[0][0] + tab[3][0]) / 2, tab[0][1]
        for dx in (-NOTCH + 0.6, 0.0, NOTCH - 0.6):
            assert not body.is_inside(Vector(x + dx, plate - 0.1, 3.0)), (x, dx)
        assert body.is_inside(Vector(x, plate - 0.2, 3.0)), x
    for z, y in ((1.0, -124.75), (3.4, -124.6 + HIDE)):  # the corner left of the arrows (x 89.5), under the lip and on it
        c = Vector(89.5 - INNER, y - INNER, z)
        d = math.sqrt(0.5)
        assert body.is_inside(c + Vector(d, d, 0) * (INNER - 0.03)) and not body.is_inside(c + Vector(d, d, 0) * (INNER + 0.03)), z
    # the underside's slope on round every corner (user, the same day: it broke off beside the rounds), at mid height: beside the TrackPoint
    # buttons (R1.0, the case stands out), left of the arrows, and at the ends (R0.5, the room's corner)
    z, up = 2.6 + LIP_RISE / 2, (HIDE + 0.15) / 2
    for x, y, r, sx in ((-52.0, -124.75, 1.0, 1), (23.3, -124.75, 1.0, -1), (89.5, -124.75, INNER, 1)):
        for a in (30.0, 60.0, 85.0):
            out = Vector(sx * math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0)
            c = Vector(x - sx * r, y + up - r, z)
            assert body.is_inside(c + out * (r - 0.04)) and not body.is_inside(c + out * (r + 0.04)), (x, a)
    for x, y, sx in ((-143.85, -124.75, 1), (143.85, -131.75, -1), (89.5, -131.75, 1)):
        c, out = Vector(x + sx * 0.5, y + up + 0.5, z), Vector(-sx * math.sqrt(0.5), -math.sqrt(0.5), 0.0)
        assert not body.is_inside(c + out * 0.46) and body.is_inside(c + out * 0.54), x


def ceiling_levels(case, x0, y0, x1, y1, z0, z1) -> set[float]:
    """The heights of the case's ceilings (flat faces looking down) that reach into the box x0..x1, y0..y1, z0..z1.
    Not the patches over the rounds of corners that end under the case (Walls.round: r^2 (1 - pi/4), 0.21 mm2 for
    r 1): a millimetre held by both walls."""
    from build123d import GeomType

    found = set()
    for f in case.body.faces():
        if f.geom_type != GeomType.PLANE or f.normal_at().Z > -0.999 or f.area < 0.3:
            continue
        b = f.bounding_box()
        if b.max.X > x0 and b.min.X < x1 and b.max.Y > y0 and b.min.Y < y1 and z0 < b.center().Z < z1:
            found.add(round(b.center().Z, 2))
    return found


def test_t420_one_ceiling(case):
    """User, Dec 11 (the first slicer test): one ceiling, not two levels to bridge, over the battery (its hole as
    high as the cell's room), over the PicoBlade (the cable's channel as high as the plug's room; no ledge over the
    CB's rear edge) and in front of the AB (a rectangle; open to the keyboard where the plate is over it). Dec 13:
    all of it over the AB. Dec 18: over the battery the ledges along the walls that hold the envelope down (DIMS.hold:
    overhangs from the walls, as the AB's) and one ceiling between them."""

    top = case.bars["battery: envelope"].bounding_box().min.Z + 7.0  # its flat top (the corner under the keyboard is higher)
    assert ceiling_levels(case, -60.0, 6.0, 15.0, 18.0, 0.0, 3.0) == {round(top + DIMS.hold[1], 2), round(top + DIMS.hold[2], 2)}  # the battery
    assert len(ceiling_levels(case, 25.0, 4.0, 50.0, 10.0, 2.5, 4.5)) == 1  # the battery cable and the plug
    assert len(ceiling_levels(case, 42.0, 3.0, 85.0, 17.4, 2.0, 4.5)) == 2  # the CB's top boxes: the plug's, the rest
    assert len(ceiling_levels(case, 25.0, -143.0, 83.0, -125.0, -1.0, 2.0)) == 1  # over the AB, its front edge too
    assert not ceiling_levels(case, 5.0, -142.0, 22.0, -140.0, -1.0, 0.5)  # under the plate: open


def test_t420_logos(case):
    """User, Dec 11: the logo grooved its depth into the underside and into the CB's top panel's top (both print on
    the bed: a "stealth" logo, its ceiling a bridge), the case or the panel all over it. Dec 13: the underside's
    as big as the prototype's (its groove: 2084 mm2), the panel's bigger; the letters smooth (splines, not the
    short straight pieces of a polygon)."""
    from dataclasses import replace

    from build123d import GeomType

    from rethink_case.cases.t420_case import LOGO_BOTTOM
    from rethink_case.logo import logo_faces

    def layer(logo, a, b, z, outward):  # the logo's letters from a to b into the face
        return replace(logo, depth=b).cut(z, outward) - replace(logo, depth=a).cut(z, outward)

    n = tuple(-case.bottom.z_dir)
    z = case.bottom_z(LOGO_BOTTOM.x, LOGO_BOTTOM.y)
    groove, under = layer(LOGO_BOTTOM, 0.05, 0.15, z, n), layer(LOGO_BOTTOM, 0.25, 0.45, z, n)  # one layer deep (user, Dec 28, 2026)
    assert groove.volume > 0.1 * 2000.0 and (groove & case.body).volume < 1e-3  # the groove: no case
    assert (under & case.body).volume == pytest.approx(under.volume, rel=1e-4)  # the case under all of it
    assert not case.notes
    panel = case.bars["control board: top panel"]
    top = case.keyboard.spec.lip_top
    floors = [f for f in panel.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z > 0.999 and abs(f.center().Z - (top - 0.4)) < 1e-3]
    spec = next(b for b in case.spec.bars if b.key == "control board: top panel")
    assert all(f.bounding_box().min.X >= spec.blocks[0].points[0][0] + 1.9 for f in floors)  # on the panel
    xs = [x for f in floors for x in (f.bounding_box().min.X, f.bounding_box().max.X)]
    width = max(xs) - min(xs)  # DIMS.logo_panel, less where it doesn't fit (Dec 15: the panel 0.4 shorter, 21.3; Dec 20: DIMS.top_wall 1.5 shorter, 18.65: its depth)
    assert 18.5 < width <= DIMS.logo_panel + 0.05 and DIMS.logo_panel >= 22.0
    assert sum(f.area for f in floors) == pytest.approx(sum(f.area for f in logo_faces(width).faces()), rel=2e-3)
    edges = logo_faces(DIMS.logo_panel).edges()
    assert sum(e.geom_type == GeomType.BSPLINE for e in edges) >= 8 and min(e.length for e in edges) > 0.15


def test_t420_inside_corners_rounded(case):
    """User, Dec 13: the convex corners inside the case rounded (Walls.round), round the bars and the FFC tunnel;
    not where something fits (the snap fits' sockets) nor the outline. The level edges where a floor drops down a
    wall too (Walls.rim; user, Dec 13: not a ceiling's, not where a bar sits; no round's end to see, no sliver; at
    least 0.5, mostly 1; turning up into a corner's round where it rises from a rim's end). case.cut as it was (OCCT's
    Boolean changed it: Dec 13)."""
    from build123d import GeomType
    from OCP.BRepAdaptor import BRepAdaptor_Surface

    if not case.walls.round:
        pytest.skip("the rounds inside are off (user, Dec 18)")
    r = case.walls.round
    assert r == 1.0

    def rounds(shape, x0, y0, x1, y1):  # the vertical round faces of radius r or r/2 in x0..x1, y0..y1
        found = 0
        for f in shape.faces():
            if f.geom_type != GeomType.CYLINDER:
                continue
            radius = BRepAdaptor_Surface(f.wrapped).Cylinder().Radius()  # Face.radius: None when trimmed
            if min(abs(radius - r), abs(radius - r / 2), abs(radius - r / 4)) > 1e-6:
                continue
            m = f.center()
            found += x0 < m.X < x1 and y0 < m.Y < y1 and abs(f.normal_at().Z) < 1e-6
        return found

    assert rounds(case.rounded, -150, -160, 150, 30) - rounds(case.cut, -150, -160, 150, 30) >= 50
    # the FFC tunnel (8 corners; a rim as tall as its step takes a corner's round whole: a torus, at (47.5, -31.65))
    assert rounds(case.rounded, 45.0, -90.0, 80.0, -25.0) - rounds(case.cut, 45.0, -90.0, 80.0, -25.0) >= 6
    assert 5.0 < case.cut.volume - case.rounded.volume < 400.0
    assert not any("round" in n for n in case.notes)
    tori = [BRepAdaptor_Surface(f.wrapped).Torus() for f in case.rounded.faces() if f.geom_type == GeomType.TORUS]
    up = sum(abs(t.Axis().Direction().Z()) < 1e-6 for t in tori)  # about a level line: a rim turning up a corner's round
    level = {case.walls.rim: 0, case.walls.rim / 2: 0}  # along lines, rim or rim/2: one radius a chain
    for f in case.rounded.faces():
        if f.geom_type == GeomType.CYLINDER:
            a = BRepAdaptor_Surface(f.wrapped).Cylinder()
            for radius in level:
                level[radius] += abs(a.Radius() - radius) < 1e-6 and abs(a.Axis().Direction().Z()) < 1e-6
    fades = sum(f.geom_type == GeomType.EXTRUSION for f in case.rounded.faces())  # where a chain ends in sight
    assert case.walls.rim == 1.0 and len(tori) >= 30 and up >= 10 and level[1.0] >= 19 and level[0.5] >= 20 and fades >= 19  # Dec 15: 37 (the stop's level and the lip's slope gone); Dec 17: fades 19 (the battery's hole 11.8 right, the flat bay a channel); Dec 17: 32 (the keyboard's cables measured: other levels; the drains change none); Dec 18: 31 (the battery 0.35 lower); Dec 18: 29 (no wall in front of the CB, the flat bay into its way); Dec 18: 19 (the flat bay one floor, 0.6 over the deeper floor: that chain round the CB's way and the FFC tunnel 0.5; the battery bar under the plate, its opening's edge 0.5 high: the chain left of the hole 0.5; SHARP beside the CB)
    from OCP.BRepCheck import BRepCheck_Analyzer

    assert BRepCheck_Analyzer(case.cut.wrapped).IsValid()
    assert _caps(case.rounded) == 0  # user, Dec 13: no round's end to see (the rims fade out)
    assert sum(f.area < 1e-3 for f in case.rounded.faces()) <= sum(f.area < 1e-3 for f in case.cut.faces())  # no slivers
    from snapshroom import SnapSocket

    for key, snaps in case.snaps.items():  # the sockets' blocks as they were
        if next(b for b in case.spec.bars if b.key == key).socket == "case":
            for (place, beta), size in zip(snaps, case.snap_sizes[key]):
                block = place * SnapSocket(size, beta).block()
                assert (block & case.rounded).volume == pytest.approx((block & case.cut).volume, abs=1e-3), key


def test_t420_print_helpers(case):
    """User, Dec 11: for the slicer, a fuzzy skin modifier on the case's outside only (not where a panel or the
    slider fits) and support enforcers only where a ceiling can't bridge; both on or over the bed."""
    from rethink_case.printing import _lowest, ceilings, fuzzy_skin, supports

    up, bed = Vector(*case.up), _lowest(case)
    band = fuzzy_skin(case)
    assert band.is_valid and min(Vector(v.X, v.Y, v.Z).dot(up) for v in band.vertices()) >= bed - 1e-6
    x0, x1, y0, y1 = case.extent
    assert band.is_inside(Vector(x0 + 0.5, (y0 + y1) / 2, case.top - 2.0))  # the outer wall
    assert not band.is_inside(Vector(x0 + 3.0, (y0 + y1) / 2, case.top - 2.0))  # further in
    for name, cut in {**case.rooms, **case.bar_pockets}.items():  # nowhere near a room or a bar's pocket: no fit
        common = cut & band  # spoilt (the rear panel's recess, the USB-C plug's way, the slider's slot)
        assert common is None or common.volume < 1e-3, name
    # user, Dec 22: a room's own wall line plain too, where the room stops short of the band (the battery's hole, 1.65 from
    # the rear face, was fuzzy inside); the outside there still fuzzy
    for name in ("battery", "control board"):
        r = case.rooms[name].bounding_box()
        x, z = (r.min.X + r.max.X) / 2, r.min.Z + 1.0
        assert not any(band.is_inside(Vector(x, r.max.Y + d, z)) for d in (0.05, 0.2, 0.4)), name
    r = case.rooms["battery"].bounding_box()
    assert band.is_inside(Vector((r.min.X + r.max.X) / 2, y1 - 0.2, r.min.Z + 1.0))
    # user, Dec 13: right up to the rear panel's recess, round its corners too (not a box round it): LINE from its
    # walls, at its bounding box's corner (its corner round DIMS.panel_round: 0.8 from it)
    b = case.bar_pockets["control board: rear panel"].bounding_box()
    y = y1 - 0.2  # in the rear wall
    assert band.is_inside(Vector(b.max.X, y, b.min.Z)) and band.is_inside(Vector(b.min.X, y, b.max.Z))
    z = (b.min.Z + b.max.Z) / 2  # its left end: the right end has the lift notch there (user, Dec 16)
    assert band.is_inside(Vector(b.min.X - 0.6, y, z))
    assert not band.is_inside(Vector(b.min.X - 0.4, y, z))  # its wall's line plain
    p = case.spec.profile
    if p is not None:  # user, Dec 18: under the palm rest's slope too, as far back as it starts; not at the opening
        start = p.start(-100.0)
        y = start - 10.0
        z = min(p.curve(start, case.top, y0, n=400), key=lambda q: abs(q[0] - y))[1]
        assert band.is_inside(Vector(-100.0, y, z - 0.5)) and not band.is_inside(Vector(-100.0, y, z - 2.0))
        assert not band.is_inside(Vector(-100.0, start - 0.3, case.top - p.palm - 0.5))  # LINE from its front wall
    found = ceilings(case)
    assert any(c.kind == "bridge" for c in found)
    enforcers = supports(case)
    if any(c.kind == "support" for c in found):
        assert enforcers is not None and enforcers.is_valid
        assert min(Vector(v.X, v.Y, v.Z).dot(up) for v in enforcers.vertices()) >= bed - 1e-6
        # user, Dec 22: the lip over the keyboard's rear all along: left of the battery's hole, behind it, its right corner
        assert all(enforcers.is_inside(Vector(x, y, 4.0)) for x, y in ((-135.0, 0.0), (-90.0, 2.0), (0.0, 2.0), (30.0, 0.0)))
    else:
        assert enforcers is None


@pytest.mark.parametrize("name", list(CROPS))
def test_crop_print_helpers(case, name):
    """User, Dec 13: each crop with the slicer's helpers, as the case. The fuzzy skin: the case's band in the crop's
    box (none when the crop has none of the outside). The supports: the crop's own, at least the case's in the box
    (but crumbs: a face the crop cut holds nothing). Both in the box, on or over the crop's bed."""
    from rethink_case.printing import _lowest, fuzzy_skin, supports

    box, crop = case.crop_box(*CROPS[name]), CROPS[name]
    up, bed = Vector(*case.up), _lowest(case, case.crop(*crop, printed=False))

    def volume(shape):
        return 0.0 if shape is None else shape.volume

    def check(helper):
        assert helper.is_valid
        assert volume(helper - box) < 1e-3
        assert min(Vector(v.X, v.Y, v.Z).dot(up) for v in helper.vertices()) >= bed - 1e-6

    band, whole = fuzzy_skin(case, crop=crop), fuzzy_skin(case)
    if band is None:
        assert volume(whole & box) < 1e-3
    else:
        check(band)
        assert volume(band - whole) < 1e-3 and band.volume == pytest.approx(volume(whole & box), rel=1e-3)
    enforcers, everywhere = supports(case, crop=crop), supports(case)
    if enforcers is not None:
        check(enforcers)
    inside = volume(everywhere & box) if everywhere is not None else 0.0
    assert volume(enforcers) >= inside - 10.0  # crumbs (under 5 mm2) at the cut
    if name == "flat bay":  # it cuts across ceilings that bridge in the case: there they hang free
        assert volume(enforcers) > inside + 100.0


@pytest.mark.parametrize("crop", [None, *CROPS.values()], ids=["case", *CROPS])
def test_enforcers_in_the_ceilings_first_layer(case, crop):
    """User, Dec 14 (the CB crop sliced: no support over the board): a slicer cuts each layer at its middle, and an
    enforcer counts only in the layers whose cut it's in. At every layer height the enforcers are in the cut where a
    ceiling that needs support starts, under all of what needs it (of a wide one its band, _banded: user, Dec 15)."""
    from rethink_case.printing import _banded, _body, _by_level, _lowest, ceilings, supports

    body = _body(case, crop)[0]
    up, bed = Vector(*case.up).normalized(), _lowest(case, body)
    enforcers = supports(case, crop=crop)
    banded = [p for c in ceilings(case, crop=crop) for p in _banded(c)]
    split = _by_level(banded, body, up)  # user, Dec 21: by level, gaps between
    assert sum(p.area for p in split) >= 0.5 * sum(p.area for p in banded)
    if enforcers is not None:
        solids = enforcers.solids()
        assert all(a.distance_to(b) > 0.95 for i, a in enumerate(solids) for b in solids[:i] if abs(a.bounding_box().max.Z - b.bounding_box().max.Z) > 0.3)
    for pieces in (split,):
        for piece in pieces:
            at = piece.center() if piece.is_inside(piece.center(), 1e-4) else piece.position_at(0.5, 0.5)
            if not piece.is_inside(at, 1e-4):  # a hole in its middle: next to an edge
                edge = max(piece.edges(), key=lambda e: e.length)
                side = edge.tangent_at(0.5).cross(piece.normal_at()).normalized() * 0.05
                at = next(p for p in (edge.position_at(0.5) + side, edge.position_at(0.5) - side) if piece.is_inside(p, 1e-4))
            over = at.dot(up) - bed
            for layer in (0.08, 0.12, 0.16, 0.2, 0.24, 0.28, 0.32, 0.4):
                cut = (math.floor(over / layer - 0.5 + 1e-9) + 1 + 0.5) * layer  # the first one over it
                assert 0 < cut - over <= layer + 1e-6
                assert enforcers.is_inside(at + up * (cut - over), 1e-4), (layer, tuple(at))


@pytest.mark.parametrize("crop", [None, *CROPS.values()], ids=["case", *CROPS])
def test_printed_in_one_piece(case, crop):
    """User, Dec 14: the case (a crop) and its helpers in one file, the helpers where they belong: all made the same
    move, the body on the bed. The case's own body keeps its place and label."""
    from rethink_case.printing import SLICER_PARTS, fuzzy_skin, logo_bridges, printed, supports

    here = {"case": case.crop(*crop, printed=False) if crop else case.body, "fuzzy skin": fuzzy_skin(case, crop=crop), "supports": supports(case, crop=crop), "logo bridges": logo_bridges(case, crop=crop)}
    here = {name: shape for name, shape in here.items() if shape is not None}
    whole = printed(case, "T420", crop=crop)
    assert whole.label == "T420" and whole.is_valid
    assert [child.label for child in whole.children] == list(here) and set(here) <= set(SLICER_PARTS)
    body, *helpers = whole.children
    assert body.bounding_box().min.Z == pytest.approx(0.0, abs=1e-5)
    move = body.center() - (case.frames.kb_to_print * here["case"]).center()
    for child in helpers:
        assert child.bounding_box().min.Z >= -1e-5
        assert (child.center() - (case.frames.kb_to_print * here[child.label]).center() - move).length < 1e-5, child.label
    assert case.body.label != "case"


def test_the_plungers_hole_supported_all_round(case):
    """User, Dec 29, 2026: the hole's sagging edges held the button down. Its ceiling supported on all four sides."""
    from rethink_case.printing import EDGE, INTO, ceilings, supports

    cb = next(b for b in case.spec.bays if b.name == "control board")
    p = (cb.at * cb.part.datums["button"]).position
    crop = (p.X - 14.0, p.X + 12.0, p.Y - 16.0, p.Y + 9.0)
    r = DIMS.plunger[0] / 2 + DIMS.plunger_hole
    z = next(c.face.center().Z for c in ceilings(case, crop) if c.face.is_inside(Vector(p.X + r + 0.3, p.Y, c.face.center().Z), 1e-3))
    enforcers = supports(case, crop)
    for d in (r + 0.05, r + EDGE - 0.05):
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, d), (d, -d), (-d, -d)):
            assert all(enforcers.is_inside(Vector(p.X + dx, p.Y + dy, z + dz)) for dz in (-0.5, INTO - 0.05)), (dx, dy)


def test_supports_only_a_band_of_a_wide_ceiling(case):
    """User, Dec 15 (the CB crop printed: many supports, hard to remove; bridges print well, the overhang's outer wall
    droops): under the CB's ceiling the enforcers are a BAND along its free edges, its middle left to the bridge; a
    narrow loose part (a long ledge) gets them whole."""
    from rethink_case.printing import BAND, _banded, _wide, ceilings, supports

    cb = next(b for b in case.spec.bays if b.name == "control board")
    board = (cb.at * cb.part.board).bounding_box()
    found = [c for c in ceilings(case) if c.kind == "support" and c.face.is_inside(Vector(board.center().X, board.center().Y, c.face.center().Z), 1e-3)]
    assert found, "the CB's ceiling needs support"
    ceiling = max(found, key=lambda c: c.face.area)
    banded, loose = _banded(ceiling), ceiling.loose
    assert 0 < sum(f.area for f in banded) < 0.8 * sum(f.area for f in loose)
    enforcers, whole = supports(case), supports(case, band=False)
    z = ceiling.face.center().Z - 0.5
    middle = Vector(board.center().X, board.center().Y, z)
    assert whole.is_inside(middle) and not enforcers.is_inside(middle)
    for piece in banded:  # each piece within BAND of a free edge: every corner of it (Dec 18: with the CB's rear lip
        # the ceiling's rear edge isn't free, the bands along its front and round the windows one L, its middle off it)
        for v in piece.vertices():
            assert min(e.distance_to(v) for e in ceiling.free) <= BAND + 1e-3, (v.X, v.Y)
    for c in ceilings(case):  # a narrow loose part: whole
        for piece in c.loose:
            if c.free and not _wide(piece, c):  # within two BANDs of a free edge
                assert piece in _banded(c)


def test_panels_print_in_one_piece(case):
    """User, Dec 15: each panel as it prints, one object: the panel, its windows (the second filament) and the support
    enforcers under its tongue, which hangs over the bed past the plate's end."""
    from rethink_case.printing import SLICER_PARTS, printed_bar

    for key in ("control board: top panel", "control board: rear panel"):
        whole = printed_bar(case, key, key)
        assert whole.is_valid and [c.label for c in whole.children] == ["part", "windows", "supports"], key
        assert SLICER_PARTS["windows"][1]["extruder"] != SLICER_PARTS["part"][1]["extruder"]
        part, windows, enforcers = whole.children
        printed, _ = case.bars_printed()[key]
        assert (part.center() - printed.center()).length < 1e-5 and part.bounding_box().min.Z == pytest.approx(0, abs=1e-6), key
        assert enforcers.bounding_box().min.Z == pytest.approx(0, abs=1e-6), key  # from the bed
        assert (enforcers & part).volume > 0.1, key  # into the tongue
        assert (enforcers - part).volume > 1.0, key  # under it


def test_loose_band_round_a_line():
    """A held line's band lies in the face (it was offset_2d's: for a line it picks a plane of its own, and with the
    face's corners 1e-15 off its plane some bands stood at right angles to the face, taking nothing away: the rear
    strip's ceiling had 341 mm2 loose instead of 101)."""
    from build123d import Face, Wire

    from rethink_case.printing import LEDGE, _loose

    face = Face(Wire.make_polygon([Vector(0, 0, 2e-15), Vector(120, 0, 2e-15), Vector(120, 3, -3e-15), Vector(0, 3, -3e-15)], close=True))
    for held, rest in ((lambda e: abs(e.center().X - 120) < 1e-6, (120 - LEDGE) * 3), (lambda e: abs(e.center().Y) < 1e-6, 120 * (3 - LEDGE))):
        assert sum(p.area for p in _loose(face, [e for e in face.edges() if held(e)], LEDGE)) == pytest.approx(rest, abs=0.5)


def test_t420_adapter_board_bar(case):
    """User, Dec 10: its pins in the middle of the shelf, the finger cutouts by them; one long shallow hook on the
    left; a slot round post 1 (it moves on the keyboard's way in). User, Dec 11: the cutouts DIMS.finger_under under its ends,
    along their straight part (0.5 clear of the round corners: no slivers), their corners DIMS.finger_round. Dec 13: the slot
    is the case's hole round the post, BAR_GAP bigger."""

    ab = next(b for b in case.spec.bays if b.name == "adapter board")
    bar, spec = case.bars["adapter board: bar"], next(b for b in case.spec.bars if b.key == "adapter board: bar")
    pins = [place.position.Y for place, _ in case.snaps["adapter board: bar"]]
    fingers = [(f.points[0][1] + f.points[2][1]) / 2 for f in spec.pry]
    assert pins == pytest.approx(fingers, abs=1.7)  # (1.5 till Dec 23, 2026: the sockets' blocks 0.4 bigger)
    front, (x0, x1, back) = min(y for _, y in spec.blocks[1].points), (bar.bounding_box().min.X, bar.bounding_box().max.X, bar.bounding_box().max.Y)
    base = case.snaps["adapter board: bar"][0][0].position.Z  # the bar's underside
    for f, end, inward in zip(spec.pry, (x0, x1), (1, -1)):
        xs, ys = [x for x, _ in f.points], [y for _, y in f.points]
        assert f.r == DIMS.finger_round and front + DIMS.bar_round + 0.5 - 1e-6 <= min(ys) and max(ys) <= back - DIMS.bar_round - 0.5 + 1e-6, f.name
        assert (max(xs) if inward > 0 else min(xs)) == pytest.approx(end + inward * DIMS.finger_under), f.name
        y = (min(ys) + max(ys)) / 2
        assert not case.body.is_inside(Vector(end + inward * (DIMS.finger_under - 0.2), y, base - 1.0)), f.name  # under the bar
        assert bar.is_inside(Vector(end + inward * (DIMS.finger_under - 0.2), y, base + 0.5)), f.name
    board = (ab.at * ab.part.board).bounding_box()
    z = bar.bounding_box().max.Z - 0.5
    assert bar.is_inside(Vector(15.0, board.max.Y - DIMS.ab_hook + 0.1, z)) and not bar.is_inside(Vector(15.0, board.max.Y - DIMS.ab_hook - 0.1, z))
    post = next(p for p in case.keyboard.posts if p.name == "post 1")
    hole = (case.rooms["keyboard"] & Pos(post.x, post.y, base - 0.05) * Box(20.0, 20.0, 0.02)).bounding_box()
    assert not case.body.is_inside(Vector(post.x, hole.min.Y + 0.1, base - 0.05))  # the case's hole under the bar
    assert case.body.is_inside(Vector(post.x, hole.min.Y - 0.2, base - 0.05)) and case.body.is_inside(Vector(post.x, hole.max.Y + 0.2, base - 0.05))
    for y in (hole.min.Y - BAR_GAP + 0.05, post.y, hole.max.Y + BAR_GAP - 0.05):  # the bar's slot: as long, BAR_GAP more
        assert not bar.is_inside(Vector(post.x, y, z)), y
    for y in (hole.min.Y - BAR_GAP - 0.05, hole.max.Y + BAR_GAP + 0.05):
        assert bar.is_inside(Vector(post.x, y, z)), y
    from rethink_case.features.common import _ffc_way

    # user, Dec 16, as the CB's: the rib DIMS.stop_rib wide, down to the board's underside (the room's floor all along
    # its way back); the keel DIMS.keel under the plate behind it, back to the shelf; neither under the FFC cables
    x = x0 + 10.0
    assert bar.is_inside(Vector(x, front + DIMS.stop_rib - 0.1, board.min.Z + 0.05)) and not bar.is_inside(Vector(x, front + 0.5, board.min.Z - 0.05))
    assert bar.is_inside(Vector(x, front + DIMS.stop_rib + 2.0, base - DIMS.keel + 0.1)) and not bar.is_inside(Vector(x, front + DIMS.stop_rib + 2.0, base - DIMS.keel - 0.1))
    shelf = (ab.at * ab.part.keepout()).bounding_box().max.Y + ab.removal[0].vector[1]  # where the way goes up
    assert not bar.is_inside(Vector(x, shelf + 0.1, base - 0.2))
    ffc = sum(_ffc_way(ab, "FH34SRJ")) / 2
    assert not bar.is_inside(Vector(ffc, front + DIMS.stop_rib + 2.0, base - 0.3)) and not bar.is_inside(Vector(ffc, front + 1.0, board.min.Z + 0.5))
    assert (bar & case.rooms["keyboard"]).volume < 1e-3  # the keel clear of the keyboard's way (post 1)


# --- legs (H2) and profile (M7)
def test_t420_legs(case):
    """Plan H2 (user, Dec 18): 3 strips along the front, 5.0 behind the front face, 2 at the rear, a folding leg at each
    rear corner. Their negatives inside the case: clear of every room, pocket, socket and cut, the strips' ceilings
    (Strip.ceiling) and the pockets' (1.0) left over them. Folded, a leg's PETG (without its pegs and ridge) and its
    cap meet no case, the whole leg only by the click's seat; a strip only by its hooks. Open, the case leans back
    LEG_TILT on the front strips and the caps."""
    legs = case.spec.legs
    negatives = case.legs_negatives
    assert sorted(negatives) == ["leg 1", "leg 2", "strip, front 1", "strip, front 2", "strip, front 3", "strip, rear 1", "strip, rear 2", "strip, rear 3", "strip, rear 4"]
    for k, s in ((3, -1), (4, 1)):  # at the sides, along Y (user, Dec 23, 2026)
        b = negatives[f"strip, rear {k}"].bounding_box()
        assert b.size.Y > 40.0 > 10.0 > b.size.X and s * b.center().X > 135.0
        edge = max(abs(b.min.X), abs(b.max.X))  # 2.0 to the underside's chamfer, in line with the folding legs' outer face (user, the same day)
        assert case.extent[1] - case.walls.edge - edge == pytest.approx(2.0, abs=0.01)
        assert edge == pytest.approx(case.leg_frames["leg 2"].origin.X + legs.leg.width / 2, abs=0.01)
    front = case.extent[2] + legs.inset
    assert all(case.leg_frames[f"strip, front {k}"].origin.Y == pytest.approx(front) for k in (1, 2, 3))
    cutters = {k: v for k, v in case.cutters().items() if not k.startswith(("legs:", "profile", "opening"))}
    for name, n in negatives.items():
        assert n.is_valid, name
        bb = n.bounding_box()
        up = legs.strip.ceiling if name.startswith("strip") else 0.5  # (user, Dec 21: about 0.6)
        grown = Pos(0, 0, up) * n  # the case it needs over it
        for other, c in cutters.items():
            if not _near_xy(bb, c.bounding_box()):
                continue
            hit = grown & c
            # the right leg's inner hole under the CB's room: its teardrop's point opens into it (user, Dec 23, 2026: fine), a slit
            if (name, other) == ("leg 2", "room: control board"):
                slit = (n & c).bounding_box()
                assert slit.size.X < 0.8 and slit.size.Y < 0.5 and slit.size.Z < 0.3
                continue
            if name == "strip, rear 2" and "control board" in other:  # under the USB-C: one layer is enough (user, Dec 21)
                hit = Pos(0, 0, 0.2) * n & c
            limit = 1e-3
            assert hit is None or hit.volume < limit, (name, other, hit.volume)
        x0, x1, y0, y1 = case.extent
        assert x0 < bb.min.X and bb.max.X < x1 and y0 < bb.min.Y and bb.max.Y < y1, name
    body = case.body
    closed = body.bounding_box().min.Z + legs.strip.room_top + 0.12  # the layer between the USB-C and the strip's slot
    assert all(body.is_inside(Vector(x, y, closed)) for x in (114.0, 118.2, 122.4) for y in (11.5, 14.0, 16.5))
    for name, (leg, cap) in case.folding_legs(plain=True).items():
        assert not overlaps({name: leg, f"{name}: cap": cap}, {"case": body}), name
    for name, (leg, cap) in case.folding_legs().items():
        assert overlaps({name: leg}, {"case": body}).get((name, "case"), 0.0) < 1.0, name  # the click's seat only
    for name, strip in case.strips().items():
        squeeze = (strip & body).volume
        assert 0 < squeeze < 0.01 * strip.volume, name  # the hooks only
    assert case.leg_tilt() == pytest.approx(LEG_TILT, abs=0.1)


def _near_xy(a, b, m: float = 0.5) -> bool:
    return a.min.X - m <= b.max.X and b.min.X - m <= a.max.X and a.min.Y - m <= b.max.Y and b.min.Y - m <= a.max.Y


def test_t420_profile(case):
    """The palm rest (user, Dec 18): 2.0 under the top at each stretch of the opening's front edge, a quarter
    ellipse down to the front face; the sides 2.0 higher, dropping to the same height there; the 45° chamfer
    between them 1.0 deep beside the keyboard, 2.0 over the palm rest; the outer edges rounded."""
    if case.spec.profile is None:
        pytest.skip("PROFILE is off")
    p, (x0, x1, y0, y1) = case.spec.profile, case.extent

    def top(x, y):
        hit = case.body & Pos(x, y, 0) * Box(0.02, 0.02, 40)
        return max(s.bounding_box().max.Z for s in hit.solids())

    def curve(x, y, kind="palm"):
        pts = p.curve(p.start(x), case.top, y0, kind, n=400)
        return min(pts, key=lambda q: abs(q[0] - y))[1]

    palm = case.top - p.palm
    for x, y in ((-100.0, -124.4), (0.0, -145.75), (60.0, -124.4), (100.0, -131.4)):  # each stretch, just in front of it
        assert top(x, y) == pytest.approx(curve(x, y), abs=0.01) and curve(x, y) > palm - 0.02, (x, y)  # past its edge's round
    for x, y in ((-100.0, y0 + 15.0), (-100.0, y0 + 5.0), (0.0, y0 + 5.0), (120.0, y0 + 8.0)):
        assert top(x, y) == pytest.approx(curve(x, y), abs=0.05), (x, y)
    assert top(-57.0, -140.0) > curve(-80.0, -140.0) + 0.3  # eased towards the TrackPoint buttons' start
    side = p.sides + p.chamfer
    assert top(side + 0.4, -100.0) == pytest.approx(case.top, abs=0.01)  # the sides' level strip
    assert top(p.sides + 0.5, -100.0) == pytest.approx(case.top - 0.5, abs=0.02)  # the chamfer beside the keyboard
    over = curve(-140.0, -129.0) + (curve(-140.0, -129.0, "side") - curve(-140.0, -129.0)) / 4  # over the palm rest: a quarter of
    assert top(-(p.sides - 0.5), -129.0) == pytest.approx(over, abs=0.05)  # the way up from its foot (the slope has begun)
    assert top(side + 0.4, -140.0) == pytest.approx(curve(140.0, -140.0, "side"), abs=0.05)
    assert top(side + 0.4, y0 + 2.0) - top(130.0, y0 + 2.0) < 0.05  # the chamfer flat at the front
    assert top(-100.0, y0 + 0.05) == pytest.approx(p.front, abs=0.3)  # the front face up to `front` (80°: 0.05 in, 0.28 up)
    assert top(-100.0, y1 - 0.2) < case.top - 0.3  # the rear edge rounded too
    # round the opening (user, Dec 18): the case beside the keys' way out at the rear lip's ends gone, the chamfer
    # all round the rim (the sides, the lip, the top bar's notch), the rim's corners round, and the front edge's
    lip, notch, c, q = p.rim[1][1], p.rim[3][1], p.chamfer, p.round
    for sx in (-1.0, 1.0):
        assert top(sx * (p.sides - 0.5), lip - 0.7) < p.ledge  # the rectangles gone: down to the rear strip's room
        assert top(sx * (p.sides + 0.5), lip - 2.0) == pytest.approx(case.top - 0.5, abs=0.02)  # the side's chamfer
        assert top(sx * (p.sides - 0.2), lip - 0.2) == pytest.approx(case.top - c + 0.13, abs=0.03)  # round its corner
    assert top(100.0, lip + 0.5) == pytest.approx(case.top - 0.5, abs=0.02)  # along the lip
    deep = p.rim[3][3]  # the notch's rear: as deep as its wall over the tongue (0.6)
    assert deep < c and top(0.0, notch + 0.3) == pytest.approx(case.top - deep + 0.3, abs=0.02)
    for x, y in ((-100.0, -123.9), (0.0, -145.25), (-52.1, -135.0), (100.0, -130.9)):  # 0.1 from the wall
        assert top(x, y) == pytest.approx(palm - q + math.sqrt(q * q - (q - 0.1) ** 2), abs=0.02), (x, y)
    assert top(-51.9, -145.05) > palm - q  # a corner the room's round keeps (the keyboard's round)
    assert top(-52.2, -124.0) < 0.0  # one it rounds: down to the pocket's floor
    assert not case.notes
