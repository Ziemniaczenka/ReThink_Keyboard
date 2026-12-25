"""Disk cache for slow operations whose result depends on nothing but their inputs.

What is cached, and nothing else:
    reading a STEP file     5-20 s each; the stored copy loads in under half a second (sources.read_step)
    solidsweep's sweeps     seconds to minutes each (solid_sweep, solid_revolve below)
Never a stage of our own build: its result depends on our code, and a key can't see code.
Everything that is built from these results is computed again on every run.

How a stale result is kept out:
- The key is a SHA-256 of everything the result depends on: the input itself (the STEP file's
  bytes, or the body as BREP and the path or axis), every argument, and the versions of build123d,
  OCP and, for sweeps, solidsweep. When solidsweep is installed editable (to work on it), its version
  number stays the same while its code changes: the key also holds a hash of its source files. A STEP entry holds the
  file as sources._leaves() lays it out: that function's source is part of its key.
- A changed input gives a new key: a miss, never a wrong hit. The same body built twice and written
  differently just misses too.
- Each entry has a .json beside the .brep: what it is, its inputs in words, the versions, its face
  count and volume, how long it took. On load the shape must have the same face count and volume
  (sweeps: and be valid), else the entry is deleted and computed again.
- Entries are written to a temporary file and then renamed, so a crash or a parallel test
  process never leaves half an entry.
- RETHINK_CACHE=off: nothing is read or written. RETHINK_CACHE_DIR=<folder>: another place.
  To clear it: delete the .cache folder (or one of its subfolders).
Downloads (sources.py) live in .cache/downloads and are checked by their SHA-256 instead.
"""

import hashlib
import io
import json
import os
import re
import time
from collections.abc import Callable
from functools import lru_cache
from importlib import metadata
from pathlib import Path

from build123d import Axis, Edge, Part, Shape, Wire
from OCP.BinTools import BinTools, BinTools_FormatVersion
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Shape
from OCP.TopTools import TopTools_FormatVersion

FORMAT = 1  # raise it when what an entry holds changes: every old entry then misses
DEFAULT_DIR = Path(__file__).resolve().parents[1] / ".cache"  # ...\3D-models\build123d\.cache (gitignored)

stats = {"hits": 0, "misses": 0, "saved_s": 0.0}  # this process, for tests and curiosity


def cache_dir() -> Path:
    return Path(os.environ.get("RETHINK_CACHE_DIR") or DEFAULT_DIR)


def enabled() -> bool:
    return os.environ.get("RETHINK_CACHE", "on").strip().lower() not in ("off", "0", "no", "false")


# %% Shapes as bytes
def _wrapped(shape: Shape | TopoDS_Shape) -> TopoDS_Shape:
    return shape.wrapped if isinstance(shape, Shape) else shape


def shape_bytes(shape: Shape | TopoDS_Shape) -> bytes:
    """The shape in binary BREP, without meshes: how an entry is stored."""
    buf = io.BytesIO()
    BinTools.Write_s(_wrapped(shape), buf, False, False, BinTools_FormatVersion.BinTools_FormatVersion_CURRENT)
    return buf.getvalue()


_FLAGS = re.compile(rb"^([01])[01][01]([01]{4})\r?$", re.MULTILINE)


def shape_key(shape: Shape | TopoDS_Shape) -> bytes:
    """The shape for a key: text BREP without meshes, and with each sub-shape's "modified" and
    "checked" flags blanked. They are bookkeeping, not geometry: meshing a shape (the viewer does)
    clears "checked", and the same box would get another key."""
    buf = io.BytesIO()
    BRepTools.Write_s(_wrapped(shape), buf, False, False, TopTools_FormatVersion.TopTools_FormatVersion_CURRENT)
    # a flags line: free, modified, checked, orientable, closed, infinite, convex
    return _FLAGS.sub(rb"\g<1>00\g<2>", buf.getvalue())


def shape_from_bytes(data: bytes) -> TopoDS_Shape:
    shape = TopoDS_Shape()
    BinTools.Read_s(shape, io.BytesIO(data))
    return shape


def measures(shape: TopoDS_Shape) -> dict:
    """What a loaded entry is compared with: face count and volume."""
    faces, explorer = 0, TopExp_Explorer(shape, TopAbs_FACE)
    while explorer.More():
        faces += 1
        explorer.Next()
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    return {"faces": faces, "volume": props.Mass()}


# %% Keys
@lru_cache
def versions(with_solidsweep: bool) -> dict[str, str]:
    """The versions a result depends on. solidsweep: its version AND a hash of its source files."""
    found = {"format": str(FORMAT), "build123d": metadata.version("build123d")}
    ocp = sorted(set(metadata.packages_distributions().get("OCP", [])))
    found["OCP"] = ", ".join(f"{d} {metadata.version(d)}" for d in ocp) or "unknown"
    if with_solidsweep:
        import solidsweep

        src = Path(solidsweep.__file__).resolve().parent
        digest = hashlib.sha256()
        for file in sorted(src.rglob("*.py")):
            digest.update(file.relative_to(src).as_posix().encode())
            digest.update(file.read_bytes())
        found["solidsweep"] = f"{metadata.version('solidsweep')} (source {digest.hexdigest()[:12]})"
    return found


def make_key(kind: str, parts: list[bytes | str], with_solidsweep: bool) -> str:
    """SHA-256 of the kind, the inputs and the versions. Each part goes in with its length,
    so ("ab", "c") and ("a", "bc") give different keys."""
    digest = hashlib.sha256()
    for part in [kind, json.dumps(versions(with_solidsweep), sort_keys=True), *parts]:
        data = part if isinstance(part, bytes) else part.encode()
        digest.update(len(data).to_bytes(8, "little"))
        digest.update(data)
    return digest.hexdigest()


# %% Entries
def _files(kind: str, key: str) -> tuple[Path, Path]:
    folder = cache_dir() / kind
    return folder / f"{key}.brep", folder / f"{key}.json"


def load(kind: str, key: str, check_valid: bool) -> tuple[TopoDS_Shape, dict] | None:
    """The stored shape and its notes, or None. A damaged or changed entry is deleted."""
    if not enabled():
        return None
    brep, notes = _files(kind, key)
    if not (brep.exists() and notes.exists()):
        return None
    try:
        meta = json.loads(notes.read_text(encoding="utf-8"))
        shape = shape_from_bytes(brep.read_bytes())
        now = measures(shape)
        same = now["faces"] == meta["faces"] and abs(now["volume"] - meta["volume"]) <= 1e-9 * max(1.0, abs(meta["volume"]))
        if check_valid and not BRepCheck_Analyzer(shape).IsValid():
            same = False
    except (OSError, ValueError, KeyError, RuntimeError):
        same = False
    if not same:
        print(f"cache: {kind} entry {key[:12]} doesn't match its notes, computing it again")
        brep.unlink(missing_ok=True)
        notes.unlink(missing_ok=True)
        return None
    return shape, meta


def store(kind: str, key: str, shape: TopoDS_Shape, meta: dict) -> None:
    """Writes the entry: first to temporary files, then renamed (the .json last: it marks the entry complete).
    Several processes may compute the same entry (tests in parallel, an empty cache): Windows refuses to replace a file another one
    is reading. Then the entry is there already, or comes the next time: the result isn't lost over it."""
    if not enabled():
        return
    brep, notes = _files(kind, key)
    brep.parent.mkdir(parents=True, exist_ok=True)
    meta = {**meta, **measures(shape), "created": time.strftime("%Y-%m-%d %H:%M:%S")}
    tmp_brep, tmp_notes = (f.with_name(f"{f.name}.{os.getpid()}.tmp") for f in (brep, notes))
    tmp_brep.write_bytes(shape_bytes(shape))
    tmp_notes.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    try:
        os.replace(tmp_brep, brep)
        os.replace(tmp_notes, notes)
    except PermissionError:
        tmp_brep.unlink(missing_ok=True)
        tmp_notes.unlink(missing_ok=True)


def cached(kind: str, key: str, compute: Callable[[], TopoDS_Shape], meta: dict, check_valid: bool) -> tuple[TopoDS_Shape, dict]:
    """The stored result, or compute() stored with `meta`. A failure (an exception) is not stored."""
    found = load(kind, key, check_valid)
    if found is not None:
        stats["hits"] += 1
        stats["saved_s"] += found[1].get("seconds", 0.0)
        return found
    start = time.perf_counter()
    shape = compute()
    meta = {**meta, "seconds": round(time.perf_counter() - start, 2)}
    stats["misses"] += 1
    store(kind, key, shape, meta)
    return shape, meta


# %% solidsweep, cached
def _path_key(path) -> tuple[bytes | str, str]:
    """The path for the key (bytes) and in words (for the notes)."""
    if isinstance(path, (Edge, Wire)):
        return shape_key(path), f"{type(path).__name__}, length {path.length:.4f}"
    vector = tuple(float(c) for c in path)
    return repr(vector), f"vector {vector}"


def _arguments(kwargs: dict) -> str:
    """Every argument but time_limit: it decides whether a result comes, not what it is."""
    return repr(sorted((k, v) for k, v in kwargs.items() if k != "time_limit"))


def solid_sweep(body: Shape, path, **kwargs) -> Part:
    """solidsweep.solid_sweep() with the disk cache. Same arguments (those after `path` by name)."""
    import solidsweep

    path_bytes, path_words = _path_key(path)
    key = make_key("sweep", [shape_key(body), path_bytes, _arguments(kwargs)], with_solidsweep=True)
    meta = {"what": f"solid_sweep along {path_words}", "arguments": _arguments(kwargs), "versions": versions(True)}
    shape, _ = cached("sweeps", key, lambda: solidsweep.solid_sweep(body, path, **kwargs).wrapped, meta, check_valid=True)
    return Part(shape)


def solid_revolve(body: Shape, axis: Axis = Axis.Z, revolution_arc: float = 360, **kwargs) -> Part:
    """solidsweep.solid_revolve() with the disk cache. Same arguments."""
    import solidsweep

    axis_words = f"axis {tuple(axis.position)} -> {tuple(axis.direction)}, {float(revolution_arc)!r} degrees"
    key = make_key("revolve", [shape_key(body), repr(axis_words), _arguments(kwargs)], with_solidsweep=True)
    meta = {"what": f"solid_revolve about {axis_words}", "arguments": _arguments(kwargs), "versions": versions(True)}
    compute = lambda: solidsweep.solid_revolve(body, axis, revolution_arc, **kwargs).wrapped  # noqa: E731
    shape, _ = cached("sweeps", key, compute, meta, check_valid=True)
    return Part(shape)
