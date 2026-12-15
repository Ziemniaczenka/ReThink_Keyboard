"""Shared helpers for the part files. For now: export().

One copy per project. A part file imports it in its Setup cell:

    LIB = Path(__file__).resolve().parents[1]  # the folder with cad_tools.py (.parent = same folder)
    if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
        sys.path.insert(0, str(LIB))
    from cad_tools import export

Edited this file? Restart the console: a running console keeps the version it imported first.
"""

import io
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import quoteattr

from build123d import Compound, Mesher, export_step

PART_SETTINGS = "Metadata/model_settings.config"  # in a 3MF: where Bambu Studio and OrcaSlicer keep the parts' types


def export(
    part: Compound,
    path: Path,
    formats: tuple[str, ...] = ("step","stl",),
    tolerance: float = 0.001,
    angular_tolerance: float = 0.1,
    parts: dict[str, tuple[str, dict[str, str]]] | None = None,
) -> list[Path]:
    """Export `part` to path.step / path.3mf / path.stl. Returns the files that changed.

    part               any built shape: export(FfcGuide(width=26), ...) exports a variant
    path               the file path WITHOUT extension: OUT / "ffc_guide"
    formats            "step": exact geometry, for CAD and for slicers that import STEP
                       "3mf", "stl": meshes for printing. 3MF is smaller and knows its unit (mm)
    tolerance          meshes only: max distance from the true surface (mm)
    angular_tolerance  meshes only: max angle between neighbouring facets (radians, 0.1 = 5.7°)
    parts              3MF only, for a Compound with labelled children: write them as the parts of ONE object, where
                       they are (without it each is an object of its own, and a slicer drops each onto the bed).
                       Label -> (type, settings) for Bambu Studio and OrcaSlicer. The types: "normal_part",
                       "modifier_part", "negative_part", "support_enforcer", "support_blocker"; the settings by the
                       slicer's own names: {"fuzzy skin": ("modifier_part", {"fuzzy_skin": "external"})}

    A file is written only when its content changed, so exporting the same part again is
    no change for git.
    """
    path = Path(path)
    if not part.is_valid:
        raise ValueError(f"{path.name}: the shape is not valid, nothing exported")
    path.parent.mkdir(parents=True, exist_ok=True)
    changed = []
    for fmt in formats:
        file = path.with_name(f"{path.name}.{fmt}")  # not with_suffix(): "guide_1.2mm" would lose ".2mm"
        data = _file_bytes(part, fmt, tolerance, angular_tolerance, parts)
        if file.exists() and _geometry(file.read_bytes(), fmt) == _geometry(data, fmt):
            print(f"  {file.name}: unchanged")
            continue
        file.write_bytes(data)
        changed.append(file)
        print(f"  {file.name}: written")
    return changed


def _file_bytes(part: Compound, fmt: str, tolerance: float, angular_tolerance: float, parts: dict | None = None) -> bytes:
    """The file's content, made in memory (compared before anything is written)."""
    buf = io.BytesIO()
    if fmt == "step":
        export_step(part, buf)
    elif fmt in ("3mf", "stl"):
        # Mesher meshes a COPY. A shape keeps its finest earlier mesh (from the viewer or an
        # export_stl call) and export_stl would reuse it, ignoring `tolerance`.
        mesher = Mesher()
        mesher.add_shape(part, tolerance, angular_tolerance)
        if parts is not None and fmt == "3mf":
            _one_object(mesher, part.label, parts)
        mesher.write_stream(buf, fmt)
    else:
        raise ValueError(f"unknown format {fmt!r}: use 'step', '3mf' or 'stl'")
    return buf.getvalue()


def _one_object(mesher: Mesher, name: str, parts: dict[str, tuple[str, dict[str, str]]]) -> None:
    """Make the mesher's bodies the parts of one object called `name`, their types and settings from `parts` (by
    label, see export()). The types aren't in the 3MF standard: they go into a file of the slicers' own, which other
    programs ignore."""
    model, here = mesher.model, mesher.wrapper.GetIdentityTransform()
    if unknown := [mesh.GetName() for mesh in mesher.meshes if mesh.GetName() not in parts]:
        raise ValueError(f"{name}: no type for the parts {unknown}")
    items, groups = model.GetBuildItems(), model.GetComponentsObjects()  # add_shape() made one of each per body
    for item in [items.GetCurrent() for _ in iter(items.MoveNext, False)]:
        model.RemoveBuildItem(item)
    for group in [groups.GetCurrentComponentsObject() for _ in iter(groups.MoveNext, False)]:
        model.RemoveResource(group)
    whole = model.AddComponentsObject()
    whole.SetName(name)
    for mesh in mesher.meshes:
        whole.AddComponent(mesh, here)
    model.AddBuildItem(whole, here)

    def setting(key: str, value: str) -> str:
        return f"<metadata key={quoteattr(key)} value={quoteattr(value)}/>"

    rows = [f'<object id="{whole.GetModelResourceID()}">', setting("name", name)]
    for mesh in mesher.meshes:
        kind, settings = parts[mesh.GetName()]
        rows.append(f'<part id="{mesh.GetModelResourceID()}" subtype={quoteattr(kind)}>')
        rows += [setting("name", mesh.GetName()), *(setting(k, v) for k, v in settings.items()), "</part>"]
    text = "\n".join(['<?xml version="1.0" encoding="UTF-8"?>', "<config>", *rows, "</object>", "</config>"])
    model.AddCustomContentType("config", "text/xml")
    model.AddAttachment(f"/{PART_SETTINGS}", "http://schemas.bambulab.com/package/2021/settings").ReadFromBuffer(text.encode())


def _geometry(data: bytes, fmt: str) -> bytes | list[bytes]:
    """What two exports of the same geometry have in common, to compare them.

    STEP: the entities, without the header (it has the export time), without their #numbers,
          sorted. An assembly's entities come out in a different order on every export.
    3MF:  the model, without its random IDs, and the parts' types.
    STL:  everything: it's the same for the same mesh.
    """
    if fmt == "step":
        body = data.split(b"DATA;", 1)[1]
        body = re.sub(rb"\r?\n\s*", b"", body)  # undo the line wrapping (it depends on the numbers)
        body = re.sub(rb"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+'", b"NAUO(", body)  # a counter
        return sorted(re.sub(rb"#\d+", b"#", entity) for entity in body.split(b";"))
    if fmt == "3mf":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            types = z.read(PART_SETTINGS) if PART_SETTINGS in z.namelist() else b""
            return re.sub(rb' p:UUID="[^"]*"', b"", z.read("3D/3dmodel.model")) + types
    return data
