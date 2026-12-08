"""Where the models of existing parts come from, and reading them.

Framework Control Board and battery
    Framework's own CAD, "Framework Wireless Touchpad Keyboard © 2026 by Framework Computer Inc,
    licensed under CC BY 4.0" (https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard).
    Not stored in this repository: fetch() downloads a file once, from their repository at the commit
    set below by hand, and checks it against its SHA-256. After that it works offline.
    A newer version: set FRAMEWORK_COMMIT, run fetch() with the new file, check the parts, write the
    new sha256 and size here (the error message gives them).
ReThink adapter board
    Our KiCad export, in this repository: circuit/ReThink_adapter/ReThink_adapter.step.
Fusion 360 prototype (T420)
    Only on the developer's machine (reference/, gitignored): a ghost to compare with. Nothing in a
    result comes from it.

read_step() reads a STEP file through the cache (cache.py): 5-20 s the first time, then well under 1 s.
"""

import hashlib
import inspect
import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from build123d import Compound, Location, Rot, Shape, import_step

from rethink_case import cache

BUILD123D = Path(__file__).resolve().parents[1]  # ...\3D-models\build123d
REPO = BUILD123D.parents[1]  # ...\ReThink_keyboard


# %% Downloads
@dataclass(frozen=True)
class Download:
    """One file from a GitHub repository, at a fixed commit, with the hash it must have."""

    repo: str  # "owner/name"
    commit: str  # the full hash: a branch or tag could move
    path: str  # in the repository
    sha256: str
    size: int  # bytes, to say how big the download is

    @property
    def url(self) -> str:
        return f"https://raw.githubusercontent.com/{self.repo}/{self.commit}/{self.path}"

    @property
    def file(self) -> Path:
        return cache.cache_dir() / "downloads" / self.repo.replace("/", "_") / self.commit[:12] / self.path


FRAMEWORK = "FrameworkComputer/Framework-Wireless-Touchpad-Keyboard"
FRAMEWORK_COMMIT = "9a265689e2c09f4df1054cd998e279e380b9e323"  # Nov 7, 2026 (main)

CONTROL_BOARD = Download(FRAMEWORK, FRAMEWORK_COMMIT, "ControlBoard/ControlBoard.stp", "077730acb7ee1168bc97611bf7c06380f37f92ff54b9be60d23ee2e7d7127337", 7_008_935)
BATTERY = Download(FRAMEWORK, FRAMEWORK_COMMIT, "Battery/Battery.stp", "c4e1c0390551801c90b4ca00341fbebf98028dd2d6266e2c1936a0bed04911bd", 29_844)


def _sha256(file: Path) -> str:
    digest = hashlib.sha256()
    with file.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch(item: Download) -> Path:
    """The local file: downloaded the first time, checked by its SHA-256 every time."""
    if item.file.exists():
        if _sha256(item.file) == item.sha256:
            return item.file
        print(f"{item.file.name}: the stored file has another hash, downloading it again")
    item.file.parent.mkdir(parents=True, exist_ok=True)
    print(f"downloading {item.path} ({item.size / 1e6:.1f} MB) from github.com/{item.repo} at {item.commit[:7]}")
    tmp = item.file.with_suffix(item.file.suffix + ".part")
    request = urllib.request.Request(item.url, headers={"User-Agent": "rethink-case-generator"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, tmp.open("wb") as out:
            while block := response.read(1 << 20):
                out.write(block)
    except OSError as error:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(
            f"couldn't download {item.url}: {error}\n"
            f"Without internet: put the file (from that commit) at {item.file}"
        ) from None
    got, size = _sha256(tmp), tmp.stat().st_size
    if got != item.sha256:
        tmp.unlink()
        raise RuntimeError(
            f"{item.path} at {item.commit[:7]} has sha256 {got} and {size} bytes, expected {item.sha256}. "
            "If the commit was changed on purpose, write the new values into sources.py."
        )
    tmp.replace(item.file)
    return item.file


# %% Reading STEP files
@dataclass
class StepItem:
    """One leaf of a STEP file's assembly tree, in the file's coordinates.

    path   the labels from the top down to this leaf: ("ControlBoard", "4020RGB_1")
    shape  its solids (or faces: some vendor models have no solids), placed where the file puts them
    """

    path: tuple[str, ...]
    shape: Shape

    @property
    def label(self) -> str:
        return self.path[-1] if self.path else ""


def _leaves(node: Shape, placed: Location, path: tuple[str, ...], out: list[StepItem]) -> None:
    """The leaves of import_step()'s tree. A child's location is relative to its parent:
    multiplying them down the tree gives the same solids as root.solids() (checked on three files).

    A leaf is moved as a new shape made from its OCCT shape: moving the node itself copies it with
    its parent, and so the whole assembly, once per leaf (minutes for the adapter board)."""
    children = list(node.children)
    if not children:
        if node.faces():
            out.append(StepItem(path, placed * Shape.cast(node.wrapped)))
        return
    for child in children:
        _leaves(child, placed * node.location, path + (child.label,), out)


def read_step(file: Path) -> list[StepItem]:
    """All leaves of a STEP file with their labels. Cached by the file's content (cache.py):
    one compound of all leaves in the .brep, their label paths in the .json, in the same order."""
    file = Path(file)
    data = file.read_bytes()
    # an entry holds what _leaves() made of the file: its code is part of the key
    key = cache.make_key("step", [data, inspect.getsource(_leaves)], with_solidsweep=False)

    found = cache.load("steps", key, check_valid=False)
    if found is not None:
        shape, meta = found
        leaves = list(Compound(shape))  # the compound's direct children, in the stored order
        if len(leaves) == len(meta["paths"]):
            cache.stats["hits"] += 1
            cache.stats["saved_s"] += meta.get("seconds", 0.0)
            return [StepItem(tuple(p), leaf) for p, leaf in zip(meta["paths"], leaves)]
        print(f"cache: {file.name} has {len(leaves)} shapes and {len(meta['paths'])} labels, reading it again")

    start = time.perf_counter()
    items: list[StepItem] = []
    _leaves(import_step(file), Location(), (), items)
    meta = {
        "what": f"STEP file {file.name}",
        "bytes": len(data),
        "seconds": round(time.perf_counter() - start, 2),
        "paths": [list(i.path) for i in items],
    }
    cache.store("steps", key, Compound([i.shape for i in items]).wrapped, meta)
    cache.stats["misses"] += 1
    return items


# %% The models
ADAPTER_STEP = REPO / "circuit" / "ReThink_adapter" / "ReThink_adapter.step"
FUSION_DIR = BUILD123D / "reference" / "rethink"


def control_board() -> list[StepItem]:
    """Framework's Control Board, as in their file (downloaded on first use)."""
    return read_step(fetch(CONTROL_BOARD))


def battery() -> list[StepItem]:
    """Framework's battery, as in their file (downloaded on first use)."""
    return read_step(fetch(BATTERY))


def adapter_board() -> list[StepItem]:
    """The ReThink adapter board, KiCad's export in this repository."""
    return read_step(ADAPTER_STEP)


def fusion_ghost(name: str = "ReThink_T420") -> Compound | None:
    """The Fusion 360 prototype, turned Z up (Fusion exports Y up), to compare with. None if it isn't there."""
    file = FUSION_DIR / f"{name}.step"
    if not file.exists():
        return None
    ghost = Rot(X=90) * Compound([i.shape for i in read_step(file)])
    ghost.label = f"{name} (Fusion)"
    return ghost


if __name__ == "__main__":
    for name, items in (("control board", control_board()), ("battery", battery()), ("adapter", adapter_board())):
        print(f"{name}: {len(items)} leaves, e.g. {[i.label for i in items[:4]]}")
    print(json.dumps(cache.stats))
