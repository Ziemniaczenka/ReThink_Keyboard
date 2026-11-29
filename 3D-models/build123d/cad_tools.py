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

from build123d import Compound, Mesher, export_step


def export(
    part: Compound,
    path: Path,
    formats: tuple[str, ...] = ("step","stl",),
    tolerance: float = 0.001,
    angular_tolerance: float = 0.1,
) -> list[Path]:
    """Export `part` to path.step / path.3mf / path.stl. Returns the files that changed.

    part               any built shape: export(FfcGuide(width=26), ...) exports a variant
    path               the file path WITHOUT extension: OUT / "ffc_guide"
    formats            "step": exact geometry, for CAD and for slicers that import STEP
                       "3mf", "stl": meshes for printing. 3MF is smaller and knows its unit (mm)
    tolerance          meshes only: max distance from the true surface (mm)
    angular_tolerance  meshes only: max angle between neighbouring facets (radians, 0.1 = 5.7°)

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
        data = _file_bytes(part, fmt, tolerance, angular_tolerance)
        if file.exists() and _geometry(file.read_bytes(), fmt) == _geometry(data, fmt):
            print(f"  {file.name}: unchanged")
            continue
        file.write_bytes(data)
        changed.append(file)
        print(f"  {file.name}: written")
    return changed


def _file_bytes(part: Compound, fmt: str, tolerance: float, angular_tolerance: float) -> bytes:
    """The file's content, made in memory (compared before anything is written)."""
    buf = io.BytesIO()
    if fmt == "step":
        export_step(part, buf)
    elif fmt in ("3mf", "stl"):
        # Mesher meshes a COPY. A shape keeps its finest earlier mesh (from the viewer or an
        # export_stl call) and export_stl would reuse it, ignoring `tolerance`.
        mesher = Mesher()
        mesher.add_shape(part, tolerance, angular_tolerance)
        mesher.write_stream(buf, fmt)
    else:
        raise ValueError(f"unknown format {fmt!r}: use 'step', '3mf' or 'stl'")
    return buf.getvalue()


def _geometry(data: bytes, fmt: str) -> bytes | list[bytes]:
    """What two exports of the same geometry have in common, to compare them.

    STEP: the entities, without the header (it has the export time), without their #numbers,
          sorted. An assembly's entities come out in a different order on every export.
    3MF:  the model, without its random IDs.
    STL:  everything: it's the same for the same mesh.
    """
    if fmt == "step":
        body = data.split(b"DATA;", 1)[1]
        body = re.sub(rb"\r?\n\s*", b"", body)  # undo the line wrapping (it depends on the numbers)
        body = re.sub(rb"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+'", b"NAUO(", body)  # a counter
        return sorted(re.sub(rb"#\d+", b"#", entity) for entity in body.split(b";"))
    if fmt == "3mf":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            return re.sub(rb' p:UUID="[^"]*"', b"", z.read("3D/3dmodel.model"))
    return data
