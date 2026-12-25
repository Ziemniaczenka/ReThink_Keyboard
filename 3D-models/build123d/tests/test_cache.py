import json

import pytest
from build123d import Box, Compound, Pos, Solid, export_step, fillet, Axis
from OCP.BRepMesh import BRepMesh_IncrementalMesh

from rethink_case import cache
from rethink_case.sources import read_step


def plug():
    return fillet(Box(9, 20, 3.2).edges().filter_by(Axis.Y), 1.5)


def test_mesh_doesnt_change_the_key():
    box = Box(10, 10, 10)
    before = cache.shape_key(box)
    BRepMesh_IncrementalMesh(box.wrapped, 0.01)  # what the viewer does to a shape it shows
    assert cache.shape_key(box) == before
    assert cache.shape_key(Box(10, 10, 10)) == before  # the same box built again
    assert cache.shape_key(Pos(0, 0, 1e-9) * Box(10, 10, 10)) != before  # moved: another key


def test_sweep_is_stored_and_found(tmp_cache):
    first = cache.solid_sweep(plug(), (0, 15, 0))
    assert cache.stats == {"hits": 0, "misses": 1, "saved_s": pytest.approx(cache.stats["saved_s"])}
    second = cache.solid_sweep(plug(), (0, 15, 0), time_limit=100)  # time_limit isn't part of the key
    assert cache.stats["hits"] == 1
    assert second.volume == pytest.approx(first.volume, rel=1e-12)
    assert len(second.faces()) == len(first.faces())
    notes = list((tmp_cache / "sweeps").glob("*.json"))
    assert len(notes) == 1
    meta = json.loads(notes[0].read_text())
    assert "solidsweep" in meta["versions"] and "source" in meta["versions"]["solidsweep"]


def test_other_input_other_key(tmp_cache):
    cache.solid_sweep(plug(), (0, 15, 0))
    cache.solid_sweep(Pos(1, 0, 0) * plug(), (0, 15, 0))  # moved body
    cache.solid_sweep(plug(), (0, 15.0001, 0))  # longer path
    cache.solid_sweep(plug(), (0, 15, 0), tolerance=1e-3)  # another argument
    assert cache.stats == {"hits": 0, "misses": 4, "saved_s": 0.0}


def test_damaged_entry_is_computed_again(tmp_cache):
    first = cache.solid_sweep(plug(), (0, 15, 0))
    notes = next((tmp_cache / "sweeps").glob("*.json"))
    meta = json.loads(notes.read_text())
    meta["volume"] += 1.0
    notes.write_text(json.dumps(meta))
    again = cache.solid_sweep(plug(), (0, 15, 0))
    assert cache.stats["misses"] == 2
    assert again.volume == pytest.approx(first.volume)
    assert json.loads(notes.read_text())["volume"] == pytest.approx(first.volume)


def test_entry_in_use_by_another_process(tmp_cache, monkeypatch):
    """Windows refuses to replace a file another process is reading: the result comes anyway, no temporary files stay."""

    def refuse(src, dst):
        raise PermissionError(5, "Access is denied", str(src))

    with monkeypatch.context() as m:
        m.setattr(cache.os, "replace", refuse)
        first = cache.solid_sweep(plug(), (0, 15, 0))
    assert first.volume > 0
    assert not list((tmp_cache / "sweeps").iterdir())
    cache.solid_sweep(plug(), (0, 15, 0))
    cache.solid_sweep(plug(), (0, 15, 0))
    assert cache.stats["misses"] == 2 and cache.stats["hits"] == 1


def test_cache_off(tmp_cache, monkeypatch):
    monkeypatch.setenv("RETHINK_CACHE", "off")
    cache.solid_sweep(plug(), (0, 15, 0))
    cache.solid_sweep(plug(), (0, 15, 0))
    assert cache.stats["misses"] == 2
    assert not tmp_cache.exists()


def test_revolve_is_cached(tmp_cache):
    lever = Pos(15, 0, 0) * Box(20, 6, 4)
    first = cache.solid_revolve(lever, Axis.Z, 75)
    second = cache.solid_revolve(lever, Axis.Z, 75)
    third = cache.solid_revolve(lever, Axis.Z, 80)
    assert cache.stats["hits"] == 1 and cache.stats["misses"] == 2
    assert second.volume == pytest.approx(first.volume) and third.volume > first.volume


def test_step_file_keeps_labels_and_places(tmp_cache, tmp_path):
    a, b = Box(1, 2, 3), Pos(10, 0, 0) * Box(4, 4, 4)
    a.label, b.label = "small", "big"
    inner = Compound(children=[b], label="group")
    inner.location = Pos(0, 5, 0) * inner.location  # a child's place is relative to its parent
    assembly = Compound(children=[a, inner], label="top")
    file = tmp_path / "test.step"
    export_step(assembly, file)

    first = read_step(file)
    second = read_step(file)
    assert cache.stats["misses"] == 1 and cache.stats["hits"] == 1
    for items in (first, second):
        by_label = {i.label: i for i in items}
        assert set(by_label) == {"small", "big"}
        assert by_label["big"].path[-2:] == ("group", "big")
        center = by_label["big"].shape.bounding_box().center()
        assert (center.X, center.Y) == pytest.approx((10, 5))
        assert by_label["big"].shape.volume == pytest.approx(64)
        assert isinstance(by_label["small"].shape, Solid | Compound)
