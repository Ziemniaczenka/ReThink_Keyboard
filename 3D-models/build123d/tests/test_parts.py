"""The parts that go into the case: the boards (frame, keepout, datums) and the batteries."""

import math

import pytest
from build123d import Pos, Vector

from rethink_case.checks import problems
from rethink_case.clearance import BOARD, PARTS, Clearance, Gaps
from rethink_case.parts.adapter_board import HOOK_ROOM, adapter_board
from rethink_case.parts.battery import POUCH_503450, framework_battery
from rethink_case.parts.control_board import SWITCH_TRAVEL, control_board

BOARDS = {"control board": control_board, "adapter board": adapter_board}
TILTED = (0, math.sin(math.radians(20)), math.cos(math.radians(20)))  # the printer's up, case tilted 20 degrees
STEEP = (0, math.sin(math.radians(60)), math.cos(math.radians(60)))


def z_of(location):
    return tuple(round(c, 6) + 0.0 for c in location.z_axis.direction)


def holds(room, shape) -> bool:
    """Is the shape inside the room? Solids by volume, the CB's slide switch (faces only) by its corners."""
    if shape.solids():
        return (shape - room).volume < 1e-6
    return all(room.is_inside(Vector(v)) for v in shape.vertices())


@pytest.fixture(scope="module", params=list(BOARDS))
def board(request):
    b = BOARDS[request.param]()
    return b, b.keepout()


# --- the gaps
def test_gaps_follow_the_printers_up():
    assert BOARD.gaps((0, 0, 1)) == Gaps(0.15, 0.15, 0.15, 0.15, 0.05, 0.1)  # flat: 0.15 to the walls, 0.1 over, 0.05 under
    assert BOARD.gaps((0, -1, 0)) == Gaps(0.15, 0.15, 0.1, 0.05, 0.15, 0.15)  # on its back (front up): the front is under the case
    tilted = BOARD.gaps(TILTED)
    assert tilted.x0 == 0.15 and 0.1 < tilted.z1 < tilted.y0 < 0.15  # a mix by the cosine
    assert PARTS.gaps((0, 0, 1)) == Gaps(0.15, 0.15, 0.15, 0.15, 0.15, 0.25)
    assert Clearance() == BOARD


# --- every board
def test_board_frame(board):
    b, _ = board
    bb = b.board.bounding_box()
    assert bb.max.Z == pytest.approx(0, abs=1e-6)  # the top face is z = 0
    assert bb.center().X == pytest.approx(0, abs=1e-6) and bb.center().Y == pytest.approx(0, abs=1e-6)
    assert b.thickness == pytest.approx({"Framework Control Board": 1.0, "ReThink adapter board": 1.51}[b.spec.name], abs=0.01)


def test_keepout_holds_every_component(board):
    b, room = board
    assert room.is_valid and not problems(room)
    for c in b.components:
        assert holds(room, c.shape), c.label
    assert holds(room, b.board)


def test_keepout_gaps(board):
    """0.15 past the board's ends (it mustn't rattle), the parts' 0.25 over its highest part."""
    b, room = board
    rb, bb = room.bounding_box(), b.board.bounding_box()
    assert rb.min.X == pytest.approx(bb.min.X - 0.15) and rb.max.X == pytest.approx(bb.max.X + 0.15)
    top = max(c.shape.bounding_box().max.Z for c in b.components)
    assert rb.max.Z == pytest.approx(top + 0.25, abs=0.01)


def test_keepout_is_prisms(board):
    """Every face level (a top) or upright (a wall): no slopes, so no overhangs but the tops."""
    _, room = board
    for face in room.faces():
        n = face.normal_at(face.center())
        level = face.geom_type.name == "PLANE" and abs(abs(n.Z) - 1) < 1e-6
        assert level or abs(n.Z) < 1e-6, (face.geom_type, n)


def test_one_simple_polygon_per_side(board):
    """Each side: one polygon with few points for everything that isn't `own`; own parts a block each (those
    that overlap, one block)."""
    b, _ = board
    regions = b.regions()
    for side in ("top", "bottom"):
        shared = [r for r in regions if r.side == side and not all(_own(b, label) for label in r.labels)]
        assert len(shared) <= 1
        assert all(len(r.area.edges()) <= 16 for r in shared)


def _own(b, label):
    """A block of its own: own, a pocket, or an extra marked own."""
    own = (*b.spec.own, *b.spec.pockets.values())
    return any(label.startswith(o) for o in own) or any(e.name == label and e.own for e in b.spec.extras)


def test_tilted_print_holds_every_component(board):
    """Printed tilted the side gaps differ (0.15 along X, less along Y): solidsweep grows the outline. At 60
    degrees, so they differ by more than clearance.GAP_TOLERANCE (at 20 they're all made 0.15)."""
    b, _ = board
    room = b.keepout(up=STEEP)
    assert room.is_valid
    for c in b.components:
        assert holds(room, c.shape), c.label
    bb = room.bounding_box()
    assert bb.min.X == pytest.approx(b.board.bounding_box().min.X - 0.15)


# --- the Control Board
def test_control_board_datums():
    cb = control_board()
    rear = cb.board.bounding_box().max.Y
    assert z_of(cb.datums["usb_c"]) == (0, 1, 0)
    assert cb.datums["usb_c"].position.Y == pytest.approx(rear + 1.0, abs=0.05)  # the receptacle sticks out 1 mm
    assert cb.datums["usb_c"].position.Z < -1  # under the board
    for name in ("slide_switch", "rgb_led"):
        assert z_of(cb.datums[name]) == (0, 1, 0) and cb.datums[name].position.Z < -1
    for name in ("led_1", "led_2", "led_3", "led_4", "button"):
        assert z_of(cb.datums[name]) == (0, 0, 1) and cb.datums[name].position.Z > 0
    xs = [cb.datums[f"led_{i}"].position.X for i in range(1, 5)]
    assert xs == sorted(xs) and xs[1] - xs[0] == pytest.approx(5.0, abs=0.01)  # numbered from the left, 5 mm apart
    assert z_of(cb.datums["battery"]) == (-1, 0, 0)  # plugged from the side, from the battery
    assert cb.datums["battery"].position.X < 0 < cb.datums["usb_c"].position.X  # battery left, USB-C right
    for name in ("ffc_34", "ffc_6"):
        assert z_of(cb.datums[name]) == (0, -1, 0)


def test_control_board_is_a_box_per_side():
    """User, Dec 9: simpler geometry. Over the board up to the button's top (2.5), the battery connector and the
    room to plug it in a box of their own (3.6, Dec 11); under it down to the next deepest after USB-C; USB-C a
    pocket of its own down to its bottom. The board's ends rest on the case outside the box under it. The slab:
    the board's outline (user, Dec 11: the case right behind its edge), USB-C's part past the edge a box of its
    own, the switch's notch filled where the boxes over and under the board both reach. The boxes over it reach its
    rear edge (user, Dec 11: no ledge, no slot), but for a lip over its rear edge behind the parts on its top, rear_lip
    deep (user, Dec 18: something holds the rear edge down), the slab's gap under it."""
    cb = control_board()
    regions = {(r.side, r.pocket, "GWF-125186-403342B3_1" in r.labels): r for r in cb.regions()}
    assert set(regions) == {("top", None, False), ("top", None, True), ("bottom", None, False), ("bottom", "USB-C", False)}
    assert all(len(r.area.edges()) == 4 for (_, pocket, plug), r in regions.items() if pocket or plug)
    # the shared boxes end at the board's outline (user, Dec 21: in the notches of its rear edge the case hung 1.0 over the
    # floor behind it, at its round corners stood a step 0.1 high)
    slab = cb._slab_face(BOARD.gaps((0, 0, 1)), PARTS.gaps((0, 0, 1)))
    for side in ("top", "bottom"):
        past = regions[side, None, False].area - slab
        assert past is None or sum(f.area for f in past.faces()) < 1e-6, side
    assert regions["top", None, False].height == pytest.approx(2.5 + 0.25 + cb.spec.headroom["top"], abs=0.01)  # Dec 15: 0.2 more
    plug = regions["top", None, True]
    assert plug.height == pytest.approx(3.6 + 0.25, abs=0.01) and "battery plug" in plug.labels
    regions = {(side, pocket): r for (side, pocket, _), r in regions.items() if r is not plug}
    edge = cb.board.bounding_box().max.Y + 0.15  # the board's rear edge, its gap
    usb_c = next(c for c in cb.components if c.label.startswith("UB227")).shape.bounding_box()
    room = cb.keepout()
    assert not room.is_inside(Vector(usb_c.min.X - 2.0, edge + 0.5, -0.5))  # case behind the board's edge
    assert room.is_inside(Vector(usb_c.center().X, edge + 0.5, -0.5))  # but USB-C's way out past it
    left = cb.board.bounding_box().min.X + 20.0
    rear = max(v.Y for v in cb.outline.vertices() if v.X < left)  # the board's rear edge away from USB-C's bump
    for z in (-0.5, -2.0):  # beside and under the board: the case 0.15 behind its edge
        assert room.is_inside(Vector(left, rear + 0.1, z)) and not room.is_inside(Vector(left, rear + 0.2, z)), z
    # over it the lips (Dec 18: one band all along; Dec 20: only at its two rear corners, 1.0 over the board, the band
    # made the board impossible to put in; before Dec 18: room up to the box's top right to the edge, no ledge)
    lip, ends = cb.spec.rear_lip, cb.spec.rear_lip_ends
    assert (lip, ends) == (1.15, 5.0)
    edge, b = rear + 0.15, cb.board.bounding_box()  # the outline's gap
    for x in (b.min.X + 1.0, b.max.X - 1.0):  # at the corners
        for z in (0.5, 1.0, 2.5):
            assert not room.is_inside(Vector(x, edge - 0.5, z)), (x, z)
        assert room.is_inside(Vector(x, edge - 0.5, 0.05))  # the slab's gap over the board under the lip
        assert room.is_inside(Vector(x, edge - lip - 0.1, 1.0))  # in front of it the box
    for x in (b.min.X + ends + 1.0, left, b.max.X - ends - 1.0):  # between them the box to the edge
        assert room.is_inside(Vector(x, edge - 0.5, 1.0)), x
    faces = cb.rear_lip(BOARD.gaps((0, 0, 1)), PARTS.gaps((0, 0, 1)))  # one at each corner, behind every part on the top
    assert len(faces) == 2
    for c in cb.components:
        if c.shape.bounding_box().max.Z > 0.01:
            assert all(f.distance_to(c.shape) > 0.1 for f in faces), c.label
    knob = cb.datums["slide_switch"].position  # in the switch's notch: room where the boxes over and under reach
    assert room.is_inside(Vector(knob.X - 4.0, knob.Y - 0.5, -0.5))
    usb = next(c for c in cb.components if c.label.startswith("UB227")).shape.bounding_box()
    assert regions["bottom", "USB-C"].height == pytest.approx(-cb.thickness - usb.min.Z + 0.15, abs=0.01)
    assert regions["bottom", None].height < regions["bottom", "USB-C"].height - 1.0  # the shield, the RGB LED
    board = cb.board.bounding_box()
    under = regions["bottom", None].area.bounding_box()
    assert under.min.X > board.min.X + 5 and under.max.X < board.max.X - 5  # ledges at both ends
    assert len(cb.keepout().faces()) <= 60  # 5 boxes and the slab (the outline's arcs) with USB-C's piece past the edge
    pocket = cb.pockets()["USB-C"]
    assert (pocket - cb.keepout()).volume < 1e-6  # in the keepout
    assert (pocket & cb.keepout(pockets=False)).volume < pocket.volume - 1.0  # and deeper than the rest


def test_room_to_plug_the_battery():
    cb = control_board()
    room = cb.keepout()
    datum = cb.datums["battery"].position
    for dx in (1, 5, 8.9):  # from the connector's face towards the battery, at mid height
        assert room.is_inside(Vector(datum.X - dx, datum.Y, datum.Z))


def test_switch_knob_has_room_towards_usb_c():
    cb = control_board()
    room = cb.keepout()
    knob = next(c for c in cb.components if c.label.startswith("MSBR-2")).shape
    for dx in (SWITCH_TRAVEL / 2, SWITCH_TRAVEL):  # it slides 3 mm along +X
        assert holds(room, Pos(dx, 0, 0) * knob)
    usb_c = cb.datums["usb_c"].position.X
    assert cb.datums["slide_switch"].position.X < usb_c


# --- the adapter board
def test_adapter_board_datums():
    ab = adapter_board(guide=False)
    assert {r.side for r in ab.regions()} == {"top"}  # every component is on top
    left = ab.board.bounding_box().min.X
    for name in ("ffc1_matrix", "ffc1_pointer"):
        assert z_of(ab.datums[name]) == (-1, 0, 0)
        assert ab.datums[name].position.X == pytest.approx(left, abs=1.0)  # on the left edge
    for name in ("cb_34", "cb_6"):
        assert z_of(ab.datums[name]) == (0, 1, 0)
    for name in ("ffc2_matrix_36", "ffc2_matrix_40", "ffc2_pointer"):
        assert z_of(ab.datums[name]) == (0, -1, 0)
    assert z_of(ab.datums["mezzanine"]) == (0, 0, 1)


def test_ffc_guide_on_the_adapter_board():
    """The guide sits over the 12-pin socket, hooks under the front edge: the keepout goes under the board there."""
    ab = adapter_board()
    guide = next(c for c in ab.components if c.label == "FfcGuide").shape
    socket = ab.datums["ffc2_pointer"].position
    gb = guide.bounding_box()
    assert gb.min.X < socket.X < gb.max.X
    assert gb.min.Y < ab.board.bounding_box().min.Y  # down the front edge
    assert gb.min.Z < -ab.thickness  # hooked under
    assert {r.side for r in ab.regions()} == {"top", "bottom"}
    under = [r for r in ab.regions() if r.side == "bottom"]
    assert min(r.height for r in under) >= HOOK_ROOM  # at least 1 mm under the board around the hooks (user)


# --- batteries
def test_framework_battery():
    bat = framework_battery()
    assert (bat.length, bat.width, bat.thickness) == pytest.approx((78.4, 21.2, 6.5), abs=0.05)
    cable = bat.datums["cable"]  # out of its rear (+Y) side, near the +X end (user, Dec 18; Dec 17: out of its end)
    assert z_of(cable) == (0, 1, 0)
    assert cable.position.Y == pytest.approx(21.2 / 2, abs=0.05) and cable.position.X > 78.4 / 2 - 5


def test_battery_keepout():
    """The 503450 as measured (user, Dec 20): 51.2 x 34 x 5.1, 52.2 over the folded seal's spikes at the corners of the
    end without the cable; snug at its sides (across 0.05), its cable out of the front at the +X corner itself."""
    bat = POUCH_503450
    bb = bat.keepout().bounding_box()
    margin, across, side, over, under = 0.3, 0.05, 0.15, 0.25, 0.15
    assert tuple(bb.size) == pytest.approx((51.2 + 2 * (margin + side), 34 + 2 * (across + side), under + 5.1 + margin + 0.6 + over))
    assert bb.min.Z == pytest.approx(-under)
    assert (bat.body() - bat.keepout()).volume < 1e-6
    cable = bat.datums["cable"]
    assert z_of(cable) == (0, -1, 0) and cable.position.X == pytest.approx(51.2 / 2)
    corners = bat.corners()  # the spikes' room: past the -X end, at both sides
    assert len(corners) == 2
    tip = -51.2 / 2 - 1.0  # the spikes' tips: 52.2 - 51.2 past the end
    for y in (-16.5, 16.5):  # at the corners: in their room, with room to spare
        assert any(c.is_inside(Vector(tip - 0.3, y, 2.5)) for c in corners), y
    assert not any(c.is_inside(Vector(tip, 0.0, 2.5)) for c in corners)  # not in the middle of the end
    assert not POUCH_503450.__class__("plain", 10, 10, 1).corners()
