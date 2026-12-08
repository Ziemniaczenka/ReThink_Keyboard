"""The models of existing parts. The first run downloads Framework's files (7 MB) into .cache/downloads."""

import pytest

from rethink_case import sources


def sizes(shape):
    s = shape.bounding_box().size
    return sorted((s.X, s.Y, s.Z))


def test_control_board():
    items = sources.control_board()
    labels = [i.label for i in items]
    assert "DAISY_KB_PCBA_B_32" in labels  # the board
    assert "4020RGB_1" in labels
    assert labels.count("DAISY_KB_TOP_LED_2") == 4
    # the slide switch has no solids in Framework's file, only faces: it must not get lost
    assert any("MSK-02B" in "/".join(i.path) for i in items)
    board = next(i for i in items if i.label == "DAISY_KB_PCBA_B_32")
    assert sizes(board.shape) == pytest.approx([1.0, 27.5, 95.0], abs=0.05)


def test_battery():
    items = sources.battery()
    assert items
    module = max(items, key=lambda i: i.shape.volume)
    assert sizes(module.shape) == pytest.approx([6.5, 21.2, 78.4], abs=0.1)


def test_adapter_board():
    items = sources.adapter_board()
    board = next(i for i in items if i.label == "ReThink_adapter_PCB")
    assert sizes(board.shape) == pytest.approx([1.5, 52.0, 82.0], abs=0.05)
    assert any(i.label.startswith("XF3M_1__1415") for i in items)  # the FFC socket to the Control Board


def test_pinned_values():
    for item in (sources.CONTROL_BOARD, sources.BATTERY):
        assert len(item.commit) == 40 and len(item.sha256) == 64
        assert item.url.startswith("https://raw.githubusercontent.com/FrameworkComputer/")


@pytest.mark.network
def test_download(tmp_cache):
    file = sources.fetch(sources.BATTERY)
    assert file.is_relative_to(tmp_cache)
    assert file.stat().st_size == sources.BATTERY.size
