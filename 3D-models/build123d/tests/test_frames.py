from math import cos, radians, sin

import pytest
from build123d import Box, Location, Vector
from snapshroom import mate_location

from rethink_case.frames import Frames, on_bed, up_in


def close(a: Vector, b, tol=1e-9) -> bool:
    return (Vector(a) - Vector(b)).length < tol


def test_flat_case_prints_as_it_stands():
    f = Frames()
    assert close(f.desk_up, (0, 0, 1))
    assert close(f.print_up, (0, 0, 1))


def test_keyboard_tilt_lifts_the_rear():
    f = Frames(kb_angle=8)
    a = radians(8)
    # seen from the keyboard, up from the desk leans towards its rear (+Y)
    assert close(f.desk_up, (0, sin(a), cos(a)))
    # the keyboard's rear corner is higher on the desk than its front corner
    assert (f.kb_to_desk * Location((0, 100, 0))).position.Z == pytest.approx(100 * sin(a))


def test_print_angle_equal_to_kb_angle_levels_the_keyboard():
    f = Frames(kb_angle=7, print_angle=7)
    assert close(f.print_up, (0, 0, 1))


def test_print_angle_90_stands_on_the_rear_face():
    f = Frames(print_angle=90)
    assert close(f.print_up, (0, -1, 0))  # up points to the case's front
    assert close(Frames(print_angle=-90).print_up, (0, 1, 0))


def test_floor_plane_is_parallel_to_the_desk():
    f = Frames(kb_angle=10)
    assert close(f.floor_plane((0, 5, -3)).z_dir, f.desk_up)
    assert close(f.floor_plane((0, 5, -3)).origin, (0, 5, -3))


def test_up_in_any_turn():
    assert close(up_in(Location((0, 0, 0), (0, 90, 0))), (-1, 0, 0))


def test_on_bed():
    turned = on_bed(Box(10, 20, 30), Frames(print_angle=90).kb_to_print)
    bb = turned.bounding_box()
    assert bb.min.Z == pytest.approx(0, abs=1e-6)
    assert (bb.size.X, bb.size.Y, bb.size.Z) == pytest.approx((10, 30, 20), abs=1e-6)


@pytest.mark.parametrize("kb, pr", [(0, 0), (8, 0), (8, 8), (5, 60), (0, -90), (10, 90)])
def test_pins_along_x_print_at_beta_0(kb, pr):
    """The seams of a split case: snap pins inserted along X are always at beta 0."""
    _, beta = mate_location((50, 0, 0), insert=(1, 0, 0), print_up=Frames(kb, pr).print_up)
    assert beta == pytest.approx(0, abs=1e-6)


def test_socket_from_above_in_a_flat_case_opens_up():
    _, beta = mate_location((0, 0, 0), insert=(0, 0, -1), print_up=Frames().print_up)
    assert beta == pytest.approx(90)


def test_angles_out_of_range():
    with pytest.raises(ValueError):
        Frames(kb_angle=40)
    with pytest.raises(ValueError):
        Frames(print_angle=125)
    with pytest.raises(ValueError):
        Frames.printed_on(5, "side")


@pytest.mark.parametrize("kb", [0, 6, -4])
def test_printed_on_a_face(kb):
    """Rear and front faces are square to the keyboard: on the bed whatever kb_angle is."""
    assert close(Frames.printed_on(kb, "rear").print_up, (0, -1, 0))
    assert close(Frames.printed_on(kb, "front").print_up, (0, 1, 0))
    assert close(Frames.printed_on(kb, "level").print_up, (0, 0, 1))
    assert close(Frames.printed_on(kb, "bottom").print_up, Frames(kb).desk_up)
