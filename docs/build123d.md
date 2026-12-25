# build123d CAD

The 3D-printed parts are written in Python with [build123d](https://github.com/gumyr/build123d). Every dimension is a parameter: change a number, rerun the file, and it exports a new STEP file.

The exported parts go into [3D-models/release](../3D-models/release/): a folder per keyboard (`T420/`, `E480/`: the case and the parts that go on it), `universal/` for the parts every ReThink uses (the FFC guide, the folding leg) and `tools/` for the molds that cast the silicone parts. While the cases are prereleases, the keyboards' folders are not kept in git: run the case's file to export them. You only need the steps below to change a part.

## Files

| Path | What |
| --- | --- |
| `3D-models/build123d/` | Python sources: split into folders, one file per part |
| `3D-models/build123d/ReThink_adapter/ffc_guide.py` | FFC cable guide, snaps onto the adapter board |
| `3D-models/build123d/cad_tools.py` | helpers shared by the part files (export) |
| `3D-models/build123d/templates/component.py` | template for a new part file: copy it and replace the TODOs |
| `3D-models/build123d/rethink_case/` | the case generator (WIP): frames, models of existing parts, cache, checks, removal moves (`moves.py`), gaps by print direction (`clearance.py`) |
| `3D-models/build123d/rethink_case/parts/` | the parts that go into the case: Control Board, adapter board, batteries, screws. Each board file shows the board, its keepout and datums when you run it |
| `3D-models/build123d/rethink_case/keyboard.py` | a ThinkPad keyboard as a few blocks: its pocket in the case (swept along the way it goes in) and a fit gauge |
| `3D-models/build123d/rethink_case/keyboards/` | one file per keyboard (`t420_keyboard.py`, `e480_keyboard.py`; `e580_keyboard.py` is a stand-in, not measured yet): its numbers. Run it to see the keyboard and its pocket, export its fit gauge (into `3D-models/tests/`, not kept in git) and watch it go in |
| `3D-models/build123d/rethink_case/case.py` | the case: the parts' bays and their ways out, the stack-up (the bottom from the lowest part, parallel to the desk), the outline from the wall thicknesses, the body, its checks; the bars and panels that hold the parts (separate prints with snap fits), cable channels, the feet (front rubber, rear legs per angle), the top's profile in front of the keyboard |
| `3D-models/build123d/rethink_case/cases/` | one file per case (`t420_case.py`, `e480_case.py`; `e580_case.py` is a proposal, don't print it): where the parts sit, the walls, the angle (0 for now: the rear legs will tilt the case), the bars, panels, feet and profile. Run it to see the case, its stack-up and checks, a table of keyboard angles × print directions, test crops, and watch it go together (Assembly), and export the case with its slicer helpers, each bar and panel (into the keyboard's folder in `3D-models/release/`) and the crops (into `3D-models/tests/`, not kept in git) |
| `3D-models/build123d/rethink_case/features/` | the features every case shares: the bars, the battery's hole and envelopes, the Control Board's panels, the cable channels, the keyboard's hooks, the palm rest. Their dimensions are in `dims.py`, each with its reason |
| `3D-models/build123d/rethink_case/bench.py` | what the cells of the case files do: views, checks, crops, export |
| `3D-models/build123d/rethink_case/corners.py` | rounds for the corners inside the case |
| `3D-models/build123d/rethink_case/split.py` | cuts a case that is too long for the printer in two and makes the joint (for keyboards with a numpad; not printed yet) |
| `3D-models/build123d/rethink_case/legs.py` | the silicone strips and the folding legs with their silicone caps, the same for every keyboard, and their molds. Run it to see them, set how many a mold casts (`LEGS_IN_MOLD`, `STRIPS_IN_MOLD`), read how much silicone to mix, and export the leg (`3D-models/release/universal/`), the molds (`3D-models/release/tools/`) and a test coupon (`3D-models/tests/legs/`) |
| `3D-models/build123d/tests/` | tests of the case generator: run `pytest` in `3D-models/build123d` |
| `3D-models/build123d/.cache/` | not in git: STEP files read once, sweeps, downloads. Delete it to clear it |
| `3D-models/build123d/requirements.txt` | packages to install |
| `3D-models/build123d/requirements.lock.txt` | the exact versions the parts were made with |
| `3D-models/build123d/rethink_case/assembly.py` | the assembly as an animation in the viewer: the parts go in one step after another |
| `3D-models/build123d/rethink_case/logo.py` | the ReThink logo as a shallow groove in a face that prints on the bed (the case's underside, as big as on the prototype; the CB's top panel) |
| `3D-models/build123d/rethink_case/assets/` | the logo's SVG: a copy of `docs/assets/ReThink_logo.svg`, so each can change on its own |
| `3D-models/build123d/rethink_case/printing.py` | what the slicer needs besides the case: a fuzzy skin modifier for its outside, support enforcers where a ceiling can't bridge, the bridges' direction over the logo |
| `3D-models/release/` | exported STEP files to print (for CAD and for slicers): a folder per keyboard (not in git while they're prereleases), `universal/` for the FFC guide and the folding leg, `tools/` for the molds |
| `3D-models/tests/` | not in git: test prints (fit gauges, crops of the case), a folder per keyboard |

The board the parts are fitted to is the KiCad STEP export in `circuit/ReThink_adapter/`.

### External models

The Framework Control Board and battery models are Framework's CAD: "Framework Wireless Touchpad Keyboard © 2026 by Framework Computer Inc, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)", from [FrameworkComputer/Framework-Wireless-Touchpad-Keyboard](https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard). They are not stored in this repository. The case code downloads them on first use, from a fixed commit, and checks each file's SHA-256 (`rethink_case/sources.py`). After that it works offline.

## Setup (once)

You need Python 3.11–3.14 (the parts were made with 3.13) and VS Code.

1. Create a virtual environment (venv) in `3D-models/build123d` and install the packages into it:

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
   If the lock file fails on your system, install `requirements.txt` instead. It lists the same packages, without pinning every dependency.
   `.venv/` is in `.gitignore`: every clone makes its own.
2. Install the VS Code extensions **Python**, **Jupyter** and **OCP CAD Viewer**.
3. Open the repository folder in VS Code. Run `Ctrl+Shift+P` → **Python: Select Interpreter** → `3D-models/build123d/.venv`.

The repository's `.vscode/settings.json` already makes all files share one Interactive Window, so a loaded PCB stays loaded when you switch files.

## Running a part

A part file is split into cells by `# %%` lines:

| Cell | Does |
| --- | --- |
| Setup | imports |
| The component | the part as a class, its parameters with their default values |
| Reference | loads the PCB STEP (~10 s the first time, then kept in the console) |
| Preview | shows the part on the board in the OCP CAD Viewer |
| Check | lists the board components the part collides with |
| Export | writes the STEP file |

- **Run Cell** (`Ctrl+Enter`, or the link above a `# %%` line) runs one cell in the Interactive Window. `Shift+Enter` runs it and moves to the next one. **Run Below** runs the rest of the file.
- The viewer opens by itself when you open a file that imports `ocp_vscode`. If it doesn't, use the OCP CAD Viewer icon in the sidebar → **Open viewer**.
- After you change a part's code, rerun **The component** and the cells below it. The PCB stays loaded.
- Strange results? Restart the Interactive Window (button at its top) and run the whole file again.
- Without VS Code: `.venv\Scripts\python ReThink_adapter\ffc_guide.py` runs every cell and exports. Without a viewer, the Preview only prints a warning.

## Changing a part

1. Change the **default values** of the class parameters, for example `width: float = 24.5`. The defaults are the released part: the Export cell builds it with them.
2. Run the whole file and check that the Check cell prints `collisions: none`.
3. With `EXPORT = True` in the Export cell, the files in `3D-models/release/universal/` are updated. A file is rewritten only when its geometry changed, so git shows only real changes. Set `EXPORT = False` while experimenting.
4. Commit the `.py` file together with the exported files.

## Printing

Only STEP files are committed. They hold the exact geometry, and PrusaSlicer (2.5+), Bambu Studio and OrcaSlicer import them directly and turn them into a mesh. In Bambu Studio and OrcaSlicer, enable the STEP mesh settings dialog in the preferences to choose how fine that mesh is.

Parts in two materials (the CB's panels: translucent caps on their windows) are exported with the second material as a body of its own. In Bambu Studio or OrcaSlicer, split the object into parts and give those bodies the second filament.

The strips under the case and the folding legs' caps are silicone: print the molds from `3D-models/release/tools/` and cast them.

For now the cases are exported at one keyboard angle, 0° (the folding legs tilt the case). With more angles in `ANGLES`, the angle goes into the file names (`T420_case_3deg`), and a part that is the same at every angle is exported once, without it.

The case and each test crop come with helpers for the slicer, in the same file and already in place (`T420_case.3mf`). The file is one object with up to four parts: `case`, `fuzzy skin`, `supports` and `logo bridges` (a modifier that turns the bridges over the logo's grooves). Use the 3MF for these. The STEP file holds the same bodies, but it can't store what each part is for.

1. Open the 3MF in Bambu Studio or OrcaSlicer. The part list shows `fuzzy skin` as a modifier with fuzzy skin on for the outer walls. It covers the case's outside, but not where a panel or the slider fits. If Bambu Studio imported the file as geometry only, it resets that setting: turn fuzzy skin on again for that part.
2. `supports` is a support enforcer. Turn supports on with a manual type, so supports go only where the enforcers are: under the ceilings that can't bridge. The slicer's automatic supports also go under ceilings that bridge and into the snap fits' sockets, and they are hard to remove.
3. Check the support preview: the supports stand on the floor under those ceilings. If one lands in a snap fit's socket, paint a support blocker over it.

If your slicer needs a mesh, export one: `export(FfcGuide(), OUT / "ffc_guide", formats=("step", "3mf"))`. 3MF is smaller than STL and stores the unit (mm). `export()` meshes to 0.01 mm by default, far finer than a printer can show.

## Links

- [build123d documentation](https://build123d.readthedocs.io/)
- [OCP CAD Viewer](https://github.com/bernhard-42/vscode-ocp-cad-viewer)
