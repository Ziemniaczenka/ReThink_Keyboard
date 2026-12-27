"""release.py: only complete zips, and its fixed list says what the cases really have."""

import zipfile

import pytest

import release


def _fill(folder, which):
    folder.mkdir()
    for name in release.expected(which):
        (folder / name).write_text(name)
    return folder


@pytest.mark.parametrize("which", release.FILES)
def test_a_zip_has_the_list_the_readme_and_the_license(tmp_path, which):
    file = release.pack(which, _fill(tmp_path / "in", which), tmp_path / "out", "v9", "abc")
    with zipfile.ZipFile(file) as z:
        assert set(z.namelist()) == release.expected(which) | {"README.txt", "LICENSE.txt"}
        assert b"Attribution-ShareAlike 4.0" in z.read("LICENSE.txt")
        text = z.read("README.txt").decode()
    assert all(name in text for name in release.FILES[which])


def test_a_missing_or_an_unknown_file_stops_it(tmp_path):
    folder = _fill(tmp_path / "in", "common")
    (folder / "strip_mold_x5.3mf").write_text("old")
    with pytest.raises(SystemExit, match="not in FILES: strip_mold_x5.3mf"):
        release.pack("common", folder, tmp_path / "out", "v9", "abc")
    (folder / "strip_mold_x5.3mf").unlink()
    (folder / "folding_leg.step").unlink()
    with pytest.raises(SystemExit, match="missing folding_leg.step"):
        release.pack("common", folder, tmp_path / "out", "v9", "abc")
    assert not (tmp_path / "out").exists()


def test_the_adapters_files_are_in_the_repo(tmp_path):
    release.copy_adapter(tmp_path)
    release.check("adapter", tmp_path)


def test_how_many_hooks_and_what_the_molds_cast():
    from rethink_case.cases.e480_case import BAR_HOOKS, HOOKS
    from rethink_case.legs import LEGS_IN_MOLD, STRIPS_IN_MOLD

    assert f"print {len(HOOKS)}:" in release.E480_ONLY["keyboard_hook"]
    assert f"print {len(BAR_HOOKS)}:" in release.E480_ONLY["keyboard_bar_hook"]
    assert {f"folding_leg_cap_mold_x{LEGS_IN_MOLD}", f"strip_mold_x{STRIPS_IN_MOLD}"} <= set(release.FILES["common"])
