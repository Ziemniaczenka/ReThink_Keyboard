# build123d CAD

The 3D-printed parts are written in Python with [build123d](https://github.com/gumyr/build123d).

You need this page only to change a part or build it yourself. To print: [Printing the parts](printing.md).

## Files

In `3D-models/build123d/`:

| Path | What |
| --- | --- |
| `rethink_case/keyboards/` | one file per keyboard: its measurements, pocket and fit gauge |
| `rethink_case/cases/` | one file per case: layout, walls, bars, panels, export |
| `rethink_case/legs.py` | silicone strips, folding legs and their molds |
| `rethink_case/socket_tool.py` | optional tool that opens the snap fit sockets before the first pin |
| `rethink_case/case.py` | builds the case from the files above |
| `rethink_case/features/` | shared features: bars, battery, panels, channels, hooks. Dimensions are in `dims.py` |
| `rethink_case/parts/` | parts that go into the case: boards, batteries, screws |
| `rethink_case/split.py` | cuts a case too long for the printer in two (not printed yet) |
| `ReThink_adapter/ffc_guide.py` | FFC cable guide, snaps onto the adapter board |
| `release.py` | builds all parts again and packs them into zips for a release |
| `cad_tools.py` | export to STEP, 3MF and STL |
| `templates/component.py` | template for a new part |
| `tests/` | tests, run `pytest` in `3D-models/build123d` |
| `requirements.lock.txt` | exact versions the parts were made with (`requirements.txt`: without pinning everything) |

`e580_keyboard.py` and `e580_case.py` are a proposal, not measured yet: don't print them. Each file starts with a description of what it does.

Output, in `3D-models/`:

| Path | What |
| --- | --- |
| `release/T420/`, `release/E480/` | case and its parts (not in git) |
| `release/universal/` | FFC guide (in git), folding leg |
| `release/tools/` | molds (not in git) |
| `release/zips/` | zips for a release (not in git) |
| `tests/` | fit gauges and test pieces of the case (not in git) |

### External models

The Framework Control Board and battery models are Framework's CAD: "Framework Wireless Touchpad Keyboard © 2026 by Framework Computer Inc, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)", from [FrameworkComputer/Framework-Wireless-Touchpad-Keyboard](https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard). They are not in this repository: the code downloads them on first use from a fixed commit and checks them (`rethink_case/sources.py`). After that it works offline.

The adapter board is the KiCad STEP export in `circuit/ReThink_adapter/`.

## Setup (once)

You need Python 3.11–3.14 (tested with 3.13) and VS Code.

1. Create a virtual environment and install the packages:

   Windows (PowerShell):
   ```powershell
   cd 3D-models/build123d
   py -3.13 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.lock.txt
   ```
   Linux / macOS:
   ```sh
   cd 3D-models/build123d
   python3.13 -m venv .venv
   .venv/bin/python -m pip install -r requirements.lock.txt
   ```
   If the lock file fails on your system, use `requirements.txt`.
2. Install the VS Code extensions **Python**, **Jupyter** and **OCP CAD Viewer**.
3. Open the repository folder in VS Code. `Ctrl+Shift+P` → **Python: Select Interpreter** → `3D-models/build123d/.venv`.

## Running a file

Files are split into cells by `# %%` lines. A comment under each says what it does.

- `Ctrl+Enter` runs a cell, `Shift+Enter` runs it and goes to the next one.
- Run **Setup** and the cells that define the part first, then any other: preview, checks, export.
- If the viewer doesn't open by itself: OCP CAD Viewer icon in the sidebar → **Open viewer**.
- After changing another file, restart the Interactive Window. It keeps the old version of imported files.
- Without VS Code: run the whole file, for example `.venv\Scripts\python rethink_case\cases\t420_case.py`.

## Changing a part

1. Change the values in the part's file and run it.
2. Check the output of the **Check** cell.
3. Run **Export**. A file is written only if its geometry changed. Set `EXPORT = False` while experimenting.
4. Print a test piece first (**Crops** cell of a case, fit gauge of a keyboard).

## Making a release

1. Commit everything and set `VERSION` in `release.py`.
2. Run `.venv\Scripts\python release.py` in a terminal. It builds all parts from the code, never from old exports.
3. Attach the zips from `3D-models/release/zips/` to the release on GitHub.

The adapter board files are copied from `circuit/`: after a change to the board, export them from KiCad first.

## Links

- [build123d documentation](https://build123d.readthedocs.io/)
- [OCP CAD Viewer](https://github.com/bernhard-42/vscode-ocp-cad-viewer)
