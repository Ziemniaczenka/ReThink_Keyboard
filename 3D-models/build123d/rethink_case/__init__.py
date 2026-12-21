"""ReThink case generator: one parametric case for every ThinkPad keyboard, from variants.

    frames.py     keyboard, desk and print frames (kb_angle, print_angle)
    sources.py    models of existing parts: Framework's (downloaded, pinned), our adapter board
    cache.py      disk cache for STEP files and sweeps
    checks.py     valid, collisions, gaps, overhangs, printer size
    clearance.py  gaps by print direction
    moves.py      ways out of the case: slides and turns, swept
    keyboard.py   a keyboard as blocks: its pocket, its fit gauge
    case.py       the case: bays, rooms, stack-up, outline, body, checks
    parts/        the parts that go in (boards, batteries, screws), keyboards/ one file per keyboard,
    features/     the case's features (bars, envelope, panels, channels, palm rest), their dimensions (dims.py)
    legs.py       the strips and folding legs every case uses, their molds and coupon, with cells
    cases/        one file per case (layout, walls, angles), with its cells
    bench.py      what the cells run on any case: previews, checks, exports

Where a variant's file writes its STEP and 3MF files (user, Dec 11), in 3D-models:
    RELEASE   the parts to print, a folder per keyboard (release/T420) and one for the parts every keyboard
              uses (release/universal: the adapter board's FFC guide, the folding leg); release/tools: the molds
    TESTS     test geometry, a folder per keyboard (tests/T420): fit gauges, crops of the case (each with the
              slicer's helpers, as the case)
Import them in the cell that exports: a module-level LIB of another file's cells (the Interactive Window shares
one console) can't send them elsewhere.
"""

from pathlib import Path

MODELS = Path(__file__).resolve().parents[2]  # ...\3D-models
RELEASE = MODELS / "release"
TESTS = MODELS / "tests"
