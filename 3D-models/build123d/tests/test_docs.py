"""bom/bom.py (parts lists, stock, orders) and the pictures of docs/assembly.md."""

import importlib.util
import re
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[3]


@pytest.fixture
def bom(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("bom", REPO / "bom" / "bom.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("RETHINK_PRIVATE", str(tmp_path / "private"))
    return module


def test_parts_page_is_the_lists(bom):
    assert bom.DOCS.read_text(encoding="utf-8") == bom.markdown(), "run: python bom/bom.py docs"


def test_need_adds_up_less_the_stock(bom):
    bom.init()
    (bom.private() / "stock.csv").write_text("part;have\nscrew_M2x5;3\nadapter_FFC2;1,0\nPCA9306DCUR;2\n", encoding="utf-8")  # as Excel saves it here
    rows = {r["part"]: r for r in bom.need({"E480": 3, "T420": 2}, boards=True)}
    assert (rows["control_board"]["need"], rows["screw_M2x5"]["need"], rows["screw_M2x5"]["buy"]) == (5, 4, 1)
    assert rows["adapter_FFC2"]["buy"] == 2 and rows["adapter_Mezz_no_BL"]["buy"] == 2
    assert rows["FH52-40S-0.5SH"]["need"] == 2  # the FFC2 boards' only: not fitted on the Mezz_no_BL
    assert rows["AA01B-S040VA1"]["need"] == 2  # and the other way round


def test_orders_only_the_open_ones(bom, capsys):
    bom.init()
    (bom.private() / "orders.csv").write_text("order,date,client,keyboard,qty,status,price,note\n1,,a,E480,2,open,,\n2,,b,E480,1,sent,,\n3,,a,T420,1,paid,,\n", encoding="utf-8")
    assert bom.orders() == {"E480": 2, "T420": 1}
    bom.init()  # leaves what is there
    assert "left as it is" in capsys.readouterr().out and bom.orders() == {"E480": 2, "T420": 1}


def test_clients_never_in_the_repository(bom, monkeypatch):
    monkeypatch.setenv("RETHINK_PRIVATE", str(REPO / "bom" / "private"))
    with pytest.raises(SystemExit, match="inside the repository"):
        bom.init()


def test_the_lists_have_the_cases_hardware(bom):
    from rethink_case.keyboards.e480_keyboard import e480
    from rethink_case.keyboards.t420_keyboard import t420

    lists = bom.keyboards()
    assert lists["T420"]["screw_M2x5"] == len(t420().screws()) and lists["E480"]["insert_M2x4"] == len(e480().inserts())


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
