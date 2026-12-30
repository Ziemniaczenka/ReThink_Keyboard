"""The zips for a GitHub release: every part built again from the code, then packed.

    ReThink_T420_<version>.zip      the T420's case and the parts that go on it (STEP, 3MF)
    ReThink_E480_<version>.zip      the E480's, with its hooks and the adapter board's cover
    ReThink_common_<version>.zip    what every case needs: the folding leg, the FFC guide, the silicone's molds, the socket tool
    ReThink_adapter_<version>.zip   the adapter board: Gerbers, BOMs, schematic (KiCad's exports, copied from circuit/)

They go into 3D-models/release/zips/<version> (not in git). The parts are built into an empty folder of their own, never
taken from 3D-models/release: an old file can't get in. Each zip has a fixed list of files (FILES): one missing or one
too many stops the script, and no zip is written. A new part needs a line there.

The adapter's files are the only ones not made here: after a change to the board, export them from KiCad first.

Run it in a terminal, not in the Interactive Window (its console can hold an older version of the code):
    .venv/Scripts/python release.py
Then: commit, tag the version, make the release on GitHub (mark it as a prerelease) and attach the zips.
"""

# %% Setup
# Setup: the version, which zips to make
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

LIB = Path(__file__).resolve().parent  # ...\3D-models\build123d
REPO = LIB.parents[1]
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

VERSION = "v0.1.0-alpha"  # the tag on GitHub (user, Dec 29, 2026: alpha, the cases' fixes aren't printed yet)
ZIPS = ("T420", "E480", "common", "adapter")  # leave one out while trying: ZIPS = ("common",)

# %% The files
# The files: what goes into each zip, with a line for its README (and how many to print)
CAD = ("step", "3mf")
CASE = {
    "case": "the case, with its slicer helpers in the 3MF",
    "battery_bar": "holds the battery",
    "battery_envelope": "round Framework's battery. Print this one or the next",
    "battery_envelope_for_503450": "round a 503450 cell",
    "control_board_bar": "holds the Control Board",
    "control_board_rear_panel": "the rear panel (USB-C, switch)",
    "control_board_switch_slider": "the switch's slider",
    "control_board_top_panel": "the top panel (LEDs, button), two materials: the windows are translucent",
}
E480_ONLY = {
    "adapter_board_cover": "over the adapter board, the keyboard rests on it",
    "keyboard_hook": "print 5: snapped into the case",
    "keyboard_bar_hook": "print 3: one held by the Control Board's bar, two by the battery's",
    "keyboard_cover_hook": "held by the adapter board's cover",
}


def _named(label: str, parts: dict[str, str]) -> dict[str, tuple[tuple[str, ...], str]]:
    return {f"{label}_{name}": (CAD, note) for name, note in parts.items()}


# zip -> file name without the extension -> (its extensions, a line for the README)
FILES: dict[str, dict[str, tuple[tuple[str, ...], str]]] = {
    "T420": _named("T420", {**CASE, "adapter_board_bar": "holds the adapter board"}),
    "E480": _named("E480", {**CASE, **E480_ONLY}),
    "common": {
        "folding_leg": (CAD, "print 2 for a case"),
        "folding_leg_cap_mold_x2": (CAD, "mold: the folding legs' silicone caps, 2 at once: one case"),
        "folding_leg_cap_mold_x6": (CAD, "the same, 6 at once: three cases. Print this one or the one before"),
        "strip_mold_x7": (CAD, "mold: the silicone strips under the case, 7 at once (a case needs 7)"),
        "socket_tool": (CAD, "optional, opens the snap fit sockets gently before the first pin: end 1 in and out, then end 2"),
        "ffc_guide": (("step", "stl"), "guides the 12-pin cable into the adapter board: only for keyboards on FFC2"),
    },
    "adapter": {
        "Gerber": (("zip",), "for the PCB manufacturer, upload it as it is"),
        "ReThink_adapter_Schematic": (("pdf",), "schematic"),
        "ReThink_adapter_PCB": (("pdf",), "the board's layers"),
        "ReThink_adapter_default": (("csv",), "BOM, Full variant"),
        "ReThink_adapter_Mezz_no_BL": (("csv",), "BOM, Mezz_no_BL variant"),
        "ReThink_adapter_FFC1": (("csv",), "BOM, FFC1 variant"),
        "ReThink_adapter_FFC2": (("csv",), "BOM, FFC2 variant"),
        "ibom_full": (("html",), "where each part goes, Full variant (open it in a browser)"),
        "ibom_Mezz_no_BL": (("html",), "the same, Mezz_no_BL variant"),
        "ibom_ffc1": (("html",), "the same, FFC1 variant"),
        "ibom_ffc2": (("html",), "the same, FFC2 variant"),
    },
}
ADAPTER = ("circuit", "circuit/ReThink_adapter", "circuit/ReThink_adapter/bom")  # where the adapter's files are

ALPHA = """ALPHA: this case was printed once in full, and it works. These files have fixes from that print (listed in the release
notes) that are not printed yet: expect small things to sand or to report."""
ABOUT = {
    "T420": "The case for the T420 keyboard. You also need the common zip.\n\n" + ALPHA,
    "E480": "The case for the E480 keyboard. You also need the common zip.\n\n" + ALPHA,
    "common": "Parts and molds for every ReThink case.",
    "adapter": "Files to order and assemble the ReThink adapter board V1.0.",
}
PRINTING = """
3MF: for the slicer (made for Bambu Studio and OrcaSlicer). Where a part needs them, supports, fuzzy skin or the
second material are already in the file as separate parts.
STEP: exact geometry, for CAD.
"""
FRAMEWORK = """
The case has room shaped after Framework's CAD models: "Framework Wireless Touchpad Keyboard (c) 2026 by Framework
Computer Inc", licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/),
https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard
"""


# %% Build
# Build: each zip's files into an empty folder, by the same functions as the Export cells
def build_case(label: str, to: Path) -> None:
    from rethink_case import bench
    from rethink_case.parts.battery import POUCH_503450

    if label == "T420":
        from rethink_case.cases.t420_case import ANGLES, PRINTED_ON, envelope_for, t420_case

        cases = {angle: t420_case(angle) for angle in ANGLES}
    else:
        from rethink_case.cases.e480_case import KB_ANGLE, PRINTED_ON, e480_case, envelope_for

        cases = {KB_ANGLE: e480_case()}
    if notes := [note for case in cases.values() for note in case.notes]:  # e.g. a snap fit left out
        raise SystemExit(f"{label}: not for a release: {'; '.join(notes)}")
    bench.export_case(cases, to, label, PRINTED_ON, {f"{label}_battery_envelope_for_503450": envelope_for(POUCH_503450)})


def build_common(to: Path) -> None:
    from cad_tools import export
    from ReThink_adapter.ffc_guide import FfcGuide
    from rethink_case.legs import FOLDING_LEG, LEGS_IN_MOLDS, STRIP, STRIPS_IN_MOLD, _export
    from rethink_case.socket_tool import SocketTool

    _export(FOLDING_LEG.printed(), to, "folding_leg")
    for legs in LEGS_IN_MOLDS:
        _export(FOLDING_LEG.mold_printed(legs), to, f"folding_leg_cap_mold_x{legs}")
    _export(STRIP.mold(STRIPS_IN_MOLD), to, f"strip_mold_x{STRIPS_IN_MOLD}")
    _export(SocketTool(), to, "socket_tool")
    export(FfcGuide(), to / "ffc_guide")


def copy_adapter(to: Path) -> None:
    """KiCad's exports. Gerber.zip has to hold the same files as the Gerber folder."""
    board = REPO / "circuit/ReThink_adapter"
    with zipfile.ZipFile(board / "Gerber.zip") as z:
        zipped = {Path(n).name: z.read(n) for n in z.namelist() if not n.endswith("/")}
    if zipped != {f.name: f.read_bytes() for f in (board / "Gerber").iterdir()}:
        raise SystemExit("adapter: Gerber.zip and the Gerber folder differ, export them again")
    for name in expected("adapter"):
        for folder in ADAPTER:
            if (file := REPO / folder / name).exists():
                shutil.copy2(file, to / name)


def build(which: str, folder: Path) -> None:
    folder.mkdir()
    if which in ("T420", "E480"):
        build_case(which, folder)
    elif which == "common":
        build_common(folder)
    else:
        copy_adapter(folder)
    check(which, folder)
    print(f"{which}: built, all {len(expected(which))} files", flush=True)


# %% Pack
# Pack: the files checked against the list, the README and the license added
def expected(which: str) -> set[str]:
    return {f"{name}.{ext}" for name, (exts, _) in FILES[which].items() for ext in exts}


def check(which: str, folder: Path) -> None:
    """Stops if the folder doesn't hold exactly the zip's files."""
    found = {f.name for f in folder.iterdir()}
    if missing := sorted(expected(which) - found):
        raise SystemExit(f"{which}: missing {', '.join(missing)}")
    if extra := sorted(found - expected(which)):
        raise SystemExit(f"{which}: not in FILES: {', '.join(extra)}")


def readme(which: str, version: str, commit: str) -> str:
    wide = max(len(name) for name in FILES[which]) + 2
    lines = [f"ReThink keyboard {version}: {which}", "", ABOUT[which], "", "Files:"]
    lines += [f"  {name:{wide}}{note} ({', '.join(exts)})" for name, (exts, note) in FILES[which].items()]
    if which != "adapter":
        lines += [PRINTING.rstrip()]
    lines += ["", f"Source and documentation: https://github.com/Ziemniaczenka/ReThink_keyboard (made from commit {commit})"]
    lines += ["", "ReThink keyboard by Ziemniaczenka, licensed under CC BY-SA 4.0: see LICENSE.txt"]
    if which in ("T420", "E480"):
        lines += [FRAMEWORK.rstrip()]
    return "\n".join(lines) + "\n"


def pack(which: str, folder: Path, to: Path, version: str, commit: str) -> Path:
    check(which, folder)
    to.mkdir(parents=True, exist_ok=True)
    file = to / f"ReThink_{which}_{version}.zip"
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("README.txt", readme(which, version, commit))
        z.write(REPO / "LICENSE", "LICENSE.txt")
        for part in sorted(folder.iterdir()):
            z.write(part, part.name)
    return file


def commit_now() -> str:
    """The commit the files are made from; says so if something in the folders they come from isn't committed."""

    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout.strip()

    commit = git("rev-parse", "--short", "HEAD")
    if changed := git("status", "--porcelain", "--", "3D-models", "circuit"):
        print(f"WARNING: not committed, for the release commit first and run this again:\n{changed}")
        commit += " with uncommitted changes"
    return commit


# %% Release
# Release: builds everything (minutes, all zips at the same time), then writes the zips into 3D-models/release/zips/<VERSION>
if __name__ == "__main__":
    if "ipykernel" in sys.modules:
        raise SystemExit("Run it in a terminal: .venv/Scripts/python release.py (this console can hold older code)")
    commit = commit_now()
    with tempfile.TemporaryDirectory() as tmp:
        folders = {which: Path(tmp) / which for which in ZIPS}
        with ProcessPoolExecutor() as pool:  # each in a process of its own, at the same time
            for job in [pool.submit(build, which, folder) for which, folder in folders.items()]:
                job.result()  # an error in one stops here
        out = LIB.parent / "release" / "zips" / VERSION
        for which, folder in folders.items():  # only when every folder is complete
            file = pack(which, folder, out, VERSION, commit)
            print(f"{file.name}: {len(expected(which))} files, {file.stat().st_size / 1e6:.1f} MB")
    print(f"in {out}")
