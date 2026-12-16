"""cad_tools.export(): several bodies as the parts of one object in a 3MF (user, Dec 14: the case's fuzzy skin and
supports in its file; files of their own were dropped onto the bed, each by itself)."""

import ast
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import pytest
from build123d import Align, Box, Compound, Pos
from cad_tools import PART_SETTINGS, export

from rethink_case.printing import SLICER_PARTS

ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)
CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"


def _case() -> Compound:
    """A small stand-in: a block on the bed, a band from z 3, two supports from z 13."""
    case = Box(60, 40, 20, align=ON_BED)
    fuzzy = Pos(0, 0, 3) * (Box(62, 42, 15, align=ON_BED) - Box(57, 37, 15, align=ON_BED))
    supports = Compound([Pos(x, 0, 13) * Box(10, 10, 1.1, align=ON_BED) for x in (-12, 12)])
    for body, name in zip((case, fuzzy, supports), SLICER_PARTS):
        body.label = name
    return Compound(label="a <case> & co", children=[case, fuzzy, supports])


def _read(file: Path) -> tuple[ElementTree.Element, ElementTree.Element]:
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None
        return ElementTree.fromstring(z.read("3D/3dmodel.model")), ElementTree.fromstring(z.read(PART_SETTINGS))


def test_one_object_with_parts(tmp_path):
    export(_case(), tmp_path / "case", formats=("3mf",), parts=SLICER_PARTS)
    model, settings = _read(tmp_path / "case.3mf")
    (item,) = model.iter(f"{CORE}item")  # one object on the bed
    objects = {o.get("id"): o for o in model.iter(f"{CORE}object")}
    assert len(objects) == 4  # the three bodies and the whole
    whole = objects[item.get("objectid")]
    assert whole.get("name") == "a <case> & co"
    lowest = {}
    for part in whole.iter(f"{CORE}component"):
        assert part.get("transform") is None  # where it is
        body = objects[part.get("objectid")]
        lowest[body.get("name")] = min(float(v.get("z")) for v in body.iter(f"{CORE}vertex"))
    assert lowest == {"case": 0.0, "fuzzy skin": 3.0, "supports": 13.0}
    # the slicers' file: the same ids, each part's name, type and settings
    (whole_settings,) = settings.iter("object")
    assert whole_settings.get("id") == item.get("objectid")
    found = {}
    for part in whole_settings.iter("part"):
        values = {m.get("key"): m.get("value") for m in part.iter("metadata")}
        assert objects[part.get("id")].get("name") == values["name"]
        found[values.pop("name")] = (part.get("subtype"), values)
    assert found == {k: v for k, v in SLICER_PARTS.items() if k in lowest}  # the kinds it has


def test_written_only_when_changed(tmp_path):
    """Like every export; a part's type counts as a change too. The old files (an object each) are written again."""
    file, formats = tmp_path / "case", ("step", "3mf")
    assert len(export(_case(), file, formats=formats)) == 2
    assert [f.suffix for f in export(_case(), file, formats=formats, parts=SLICER_PARTS)] == [".3mf"]
    assert export(_case(), file, formats=formats, parts=SLICER_PARTS) == []
    blocked = SLICER_PARTS | {"supports": ("support_blocker", {})}
    assert [f.suffix for f in export(_case(), file, formats=formats, parts=blocked)] == [".3mf"]


def test_part_without_a_type(tmp_path):
    with pytest.raises(ValueError, match="supports"):
        export(_case(), tmp_path / "case", formats=("3mf",), parts={k: v for k, v in SLICER_PARTS.items() if k != "supports"})
    assert not (tmp_path / "case.3mf").exists()


@pytest.mark.parametrize("file", sorted((Path(__file__).parents[1] / "rethink_case" / "cases").glob("[!_]*.py")), ids=lambda f: f.stem)
def test_cells_hide_nothing(file):
    """The cells share one namespace in the Interactive Window: a cell's variable with the name of one of the file's
    functions hides it (user, Dec 13: `for name, box in CROPS.items()`, then the Export cell called box())."""
    tree = ast.parse(file.read_text(encoding="utf8"))
    cells = [n for n in tree.body if isinstance(n, ast.If)]
    defined = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    defined |= {a.asname or a.name for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    own_scope = (ast.FunctionDef, ast.Lambda, ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)
    hidden = set()
    for cell in cells:
        inner = {id(n) for scope in ast.walk(cell) if isinstance(scope, own_scope) for n in ast.walk(scope)}
        stored = {n.id for n in ast.walk(cell) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and id(n) not in inner}
        hidden |= stored & defined
    assert not hidden
