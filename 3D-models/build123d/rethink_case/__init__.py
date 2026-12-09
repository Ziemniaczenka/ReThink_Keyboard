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
    cases/        one file per case (layout, walls, angles)

EXPORTS: where a variant's file writes its STEP and 3MF files (3D-models/ReThink_case). Import it in the cell
that exports: a module-level LIB of another file's cells (the Interactive Window shares one console) can't
send them elsewhere.
"""

from pathlib import Path

EXPORTS = Path(__file__).resolve().parents[2] / "ReThink_case"
