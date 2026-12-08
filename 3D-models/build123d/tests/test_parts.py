"""The parts that go into the case: the boards (frame, keepout, datums) and the batteries."""

import pytest
from build123d import Vector

from rethink_case.checks import problems
from rethink_case.parts.adapter_board import adapter_board
from rethink_case.parts.battery import POUCH_503450, framework_battery
from rethink_case.parts.control_board import control_board

BOARDS = {"control board": control_board, "adapter board": adapter_board}


def z_of(location):
    return tuple(round(c, 6) + 0.0 for c in location.z_axis.direction)


@pytest.fixture(scope="module", params=list(BOARDS))
def board(request):
    b = BOARDS[request.param]()
    return b, b.keepout()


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
        if c.shape.solids():
            assert (c.shape - room).volume < 1e-6, c.label
        else:  # the slide switch on the CB has only faces
            assert all(room.is_inside(Vector(v)) for v in c.shape.vertices()), c.label
    assert (b.board - room).volume < 1e-6


def test_keepout_is_prisms(board):
    """Every face level (a top) or upright (a wall): no slopes, so no overhangs but the tops."""
    _, room = board
    for face in room.faces():
        n = face.normal_at(face.center())
        level = face.geom_type.name == "PLANE" and abs(abs(n.Z) - 1) < 1e-6
        assert level or abs(n.Z) < 1e-6, (face.geom_type, n)


def test_regions_are_few_and_simple(board):
    b, _ = board
    regions = b.regions()
    assert len(regions) <= 12
    assert all(len(r.face.edges()) <= 40 for r in regions)


def test_control_board_datums():
    cb = control_board()
    rear = cb.board.bounding_box().max.Y
    assert z_of(cb.datums["usb_c"]) == (0, 1, 0)
    assert cb.datums["usb_c"].position.Y == pytest.approx(rear + 1.0, abs=0.05)  # the receptacle sticks out 1 mm
    assert cb.datums["usb_c"].position.Z < -1  # under the board
    for name in ("slide_switch", "rgb_led"):
        assert z_of(cb.datums[name]) == (0, 1, 0) and cb.datums[name].position.Z < -1
    for name in ("led_1", "led_2", "led_3", "led_4", "button", "battery"):
        assert z_of(cb.datums[name]) == (0, 0, 1) and cb.datums[name].position.Z > 0
    xs = [cb.datums[f"led_{i}"].position.X for i in range(1, 5)]
    assert xs == sorted(xs) and xs[1] - xs[0] == pytest.approx(5.0, abs=0.01)  # numbered from the left, 5 mm apart
    assert cb.datums["battery"].position.X < 0 < cb.datums["usb_c"].position.X  # battery left, USB-C right
    for name in ("ffc_34", "ffc_6"):
        assert z_of(cb.datums[name]) == (0, -1, 0)


def test_control_board_has_both_sides():
    sides = {r.side for r in control_board().regions()}
    assert sides == {"top", "bottom"}


def test_adapter_board_datums():
    ab = adapter_board()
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


def test_framework_battery():
    bat = framework_battery()
    assert (bat.length, bat.width, bat.thickness) == pytest.approx((78.4, 21.2, 6.5), abs=0.05)


def test_battery_keepout():
    bat = POUCH_503450
    bb = bat.keepout(gap=0.3).bounding_box()
    assert tuple(bb.size) == pytest.approx((50.6, 34.6, 5.0 + 0.6 + 0.6))
    assert bb.min.Z == pytest.approx(-0.3)
    assert (bat.body() - bat.keepout()).volume < 1e-6
    cable = bat.datums["cable"]
    assert z_of(cable) == (1, 0, 0) and cable.position.X == pytest.approx(25.0)
