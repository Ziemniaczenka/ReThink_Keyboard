"""The case skeleton (M3): the T420 case, laid out as the Fusion prototype, at two keyboard angles,
printed on its bottom or its rear (M4); its summary and crops."""

import math

import pytest
from build123d import Location, Pos, Rot, Vector

from rethink_case.case import Bay
from rethink_case.cases.t420 import ANGLES, CROPS, t420_case
from rethink_case.checks import H2D, overlaps, problems
from rethink_case.moves import Slide
from rethink_case.parts.battery import POUCH_503450


@pytest.fixture(scope="module")
def case():
    return t420_case(0.0)


@pytest.fixture(scope="module")
def tilted():
    return t420_case(ANGLES[-1])


@pytest.fixture(scope="module")
def upright():
    """Printed standing on its rear face."""
    return t420_case(ANGLES[-1], "rear")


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


def test_t420_outline_is_the_prototypes(case):
    """Walls' defaults give the prototype's 293.7 x 169.6 around the same rooms. 13.41 high: the prototype's
    13.75 was set by its screw heads (2 mm into the posts, now 3)."""
    assert case.extent == pytest.approx((-146.85, 146.85, -155.0, 14.6), abs=0.01)
    assert case.heights() == pytest.approx({"front": 13.405, "rear": 13.405}, abs=0.01)


def test_t420_bottom_is_set_by_the_lowest_room(case):
    """1.5 of floor under the control board's USB-C (its room down to -5.905), the battery's 0.005 higher;
    the screw heads (3 mm into the posts) sit higher, inside the underside. Every room has its floor."""
    assert case.set_by == "control board"
    assert case.bottom_z(0, 0) == pytest.approx(-7.405, abs=1e-3)
    assert case.lowest["battery"] - case.lowest["control board"] < 0.01
    for name, room in case.rooms.items():
        assert room.bounding_box().min.Z - case.bottom_z(0, 0) >= case.walls.floor - 1e-6, name
    for k, place in enumerate(case.keyboard.screw_places(), 1):
        assert case.lowest[f"screw {k}"] > case.bottom_z(0, 0) + 0.5  # the head's pocket opens in the underside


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
    themselves (case.parts(): the Check cell) take 20 s: the boards are hundreds of solids."""
    found = {"keyboard": case.keyboard.body()} | {f"screw {k}": s for k, s in enumerate(case.keyboard.screws(), 1)}
    return found | {bay.name: bay.keepout(case.up) for bay in case.spec.bays}


def test_t420_parts_at_rest_dont_touch_the_case(case):
    assert overlaps(at_rest(case), {"case": case.body}) == {}


def test_t420_every_way_out_is_free(case):
    """Each part's keepout at the end of every move is out of the case's material, and it ends above the top."""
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


def test_t420_thin_layer_over_the_battery_goes(case):
    """The battery's room (its swell and margin) comes within 0.15 of the rear strip: that layer goes."""
    over = [layer for layer in case.layers if layer.under == "battery" and layer.over == "keyboard"]
    assert over and all(layer.thickness < case.walls.min_layer for layer in over)
    assert case.thin_walls() == []


def test_t420_standoffs(case):
    """Post 2's is solid. Post 1's is in the adapter board's way (back 20): its boss goes onto the bar that
    fills that way (M5), as the prototype's AB bar."""
    found = case.standoffs()
    assert found["post 2"] == []
    assert found["post 1"] == ["adapter board"]


def test_t420_screw_holes_go_through(case):
    solid = case.standoffs()
    for post, place in zip(case.keyboard.posts, case.keyboard.screw_places()):
        p = place.position
        assert not case.body.is_inside(Vector(p.X, p.Y, p.Z - 0.5)), post.name  # the head's pocket
        assert not case.body.is_inside(Vector(p.X, p.Y, p.Z + 1.0)), post.name  # the shank's hole
        if not solid[post.name]:
            assert case.body.is_inside(Vector(p.X + 1.8, p.Y, p.Z + 1.0)), post.name  # the boss around it


# --- tilted
def test_t420_tilted_case(tilted):
    """kb_angle 3: the underside parallel to the desk, the rear higher, everything still in and free."""
    body = tilted.body
    assert body.is_valid and not problems(body) and len(body.solids()) == 1
    h = tilted.heights()
    depth = tilted.extent[3] - tilted.extent[2]
    assert h["rear"] - h["front"] == pytest.approx(depth * math.sin(math.radians(ANGLES[-1])), rel=0.02)
    assert overlaps(at_rest(tilted), {"case": body}) == {}
    assert tilted.cuts_top() == {}
    desk = tilted.frames.kb_to_desk * body
    assert desk.bounding_box().min.Z == pytest.approx(min(tilted.lowest.values()), abs=1e-3)
    for name, room in tilted.rooms.items():  # the floor under every room, along the desk's up
        assert (tilted.frames.kb_to_desk * room).bounding_box().min.Z - desk.bounding_box().min.Z >= tilted.walls.floor - 1e-3, name


def test_tilted_gaps_follow_the_print(tilted):
    """Printed lying on its (tilted) underside: the faces towards the rear lean up and get a little more
    than the side gap, those towards the front a little less."""
    up = tilted.up
    assert up[1] == pytest.approx(math.sin(math.radians(ANGLES[-1])))
    flat = t420_case(0.0)
    assert tilted.extent[3] > flat.extent[3]  # the rear room grew by the extra gap


def test_slides_dont_turn():
    bay = Bay("battery", POUCH_503450, Rot(Z=0), (Slide((0, -8, 0)), Slide((0, 0, 12))))
    moved = bay.placed(POUCH_503450.body())
    assert tuple(moved.bounding_box().center()) == pytest.approx((0, -8, 12 + 2.5))


# --- printed on its rear (M4)
def test_t420_printed_on_its_rear(upright, tilted):
    """Standing on its rear face: the up is the case's front, every room still valid (slides in a row are one
    polyline sweep: two sweeps fused exactly made an invalid adapter board room), the same case on the desk."""
    assert upright.up == pytest.approx((0, -1, 0))
    body = upright.body
    assert body.is_valid and not problems(body) and len(body.solids()) == 1
    assert overlaps(at_rest(upright), {"case": body}) == {}
    assert upright.cuts_top() == {}
    assert upright.heights() == pytest.approx(tilted.heights(), abs=0.2)  # only the gaps differ
    s = upright.summary()
    assert s["fits"] and s["size"][2] == pytest.approx(upright.extent[3] - upright.extent[2], abs=0.5)  # its depth is its height


def test_the_rear_prints_share_their_sweeps():
    """The gaps follow print_angle - kb_angle only: 90 for every case printed on its rear."""
    assert t420_case(0.0, "rear").up == t420_case(ANGLES[-1], "rear").up == (0.0, -1.0, 0.0)


# --- summary and crops
def test_summary(case, tilted):
    s, t = case.summary(), tilted.summary()
    assert s["valid"] and t["valid"]
    assert s["volume"] == pytest.approx(case.body.volume / 1000)
    assert 0 < s["filament"] < s["volume"] * 1.27  # g of PETG: less than solid
    assert t["volume"] > s["volume"] and t["rear"] > t["front"]  # the wedge
    assert s["fits"] and max(s["size"]) <= max(H2D.volume)


@pytest.mark.parametrize("name", list(CROPS))
def test_crops(case, name):
    """Each crop: one valid solid, the size of its box (all of the case's height there), on the bed."""
    x0, x1, y0, y1 = CROPS[name]
    piece = case.crop(*CROPS[name])
    assert piece.is_valid and not problems(piece) and len(piece.solids()) == 1
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0, abs=1e-6)
    assert bb.size.X <= x1 - x0 + 1e-6 and bb.size.Y <= y1 - y0 + 1e-6
    assert bb.size.Z <= case.heights()["front"] + 1e-6
    flat = case.crop(*CROPS[name], printed=False)
    assert flat.volume == pytest.approx(piece.volume, rel=1e-6)
    assert (flat & case.body).volume == pytest.approx(flat.volume, rel=1e-6)  # where the case is
