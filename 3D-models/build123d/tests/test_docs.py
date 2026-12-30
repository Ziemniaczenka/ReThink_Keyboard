"""The pictures of docs/assembly.md."""

import re

import numpy as np
import pytest


def test_every_picture_of_the_guide_is_there():
    from rethink_case import guide

    used = {f"{label}_{step}.png" for label in guide.LABELS for step in guide.used(label)}
    assert used and used == {f.name for f in guide.OUT.glob("*.png")}
    links = re.findall(r"\]\(([\w./-]+\.md)", guide.GUIDE.read_text(encoding="utf-8"))
    assert all((guide.GUIDE.parent / link).exists() for link in links)


def test_a_piece_at_a_pose_turns_about_its_pivot():
    from rethink_case.assembly import Piece, Pose
    from rethink_case.guide import placed

    p = Piece("bar", (), pivot=(1.0, 0.0, 0.0), axis="y")
    point = np.array([[[2.0, 5.0, 0.0]]])
    assert placed(point, p, Pose((0, 0, 10), 90))[0, 0] == pytest.approx((1.0, 5.0, 9.0))  # right-handed: +X goes to -Z
