 ![ReThink Keyboard logo](docs/assets/ReThink_keyboard_logo.svg)

### Adapting older ThinkPad laptop keyboard modules into standalone BT+wired keyboards using Framework Control Board.
**Keeping full functionality of keyboards:**
- **All keys**, including most Fn combinations
- **Pointing Stick** with its buttons, middle-button scrolling and press-to-select
- **Backlight** with two brightness levels on Fn+Space
- **Status LEDs**


## Hardware overview
- **Framework Control Board** - nRF54LM20A, Bluetooth/dongle/USB-C connection, nPM1300 power management IC.
- **ReThink Adapter Board** - bridge between Control Board and ThinkPad keyboards.
- **3D-Printed case** - housing for components, different for each keyboard type.
- **ThinkPad keyboard modules** - 6- and 7-row, classic and chiclet, with or without backlight, with integrated Pointing Stick (nub) and navigation keys. Full list TBD.
- **ZMK Firmware** - based on Zephyr RTOS, provides customizability. Each keyboard type type is its own shield. See [rethink-zmk-config](https://github.com/Ziemniaczenka/rethink-zmk-config).

> Note: This is preliminary information. Everything is subject to change and more information will follow.

> [!IMPORTANT]
> While most of this repository is human-written, some of it was written by AI:
> - text, mostly in [Adapter bring-up](docs/adapter_bringup.md) and [Adapter v1.0 notes](docs/adapter_notes.md),
> - the case generator code in `3D-models/build123d/rethink_case/`, its tests and parts of [build123d CAD](docs/build123d.md): written by AI (Claude Code) from the author's plan and decisions, then reviewed, checked in CAD and printed by the author.
>
> Do with that information as you will.

## Status

- [x] **Adapter Board**:    V1.0 designed, parts arrived, first board assembled and tested.
- [ ] **Firmware**:         keys working on T60, T420, L420, T480 and E580; TrackPoint on T420, T480 and E580; backlight on E580; battery life WIP.
- [ ] **Case**:             first T420 prototype printed (Fusion 360); parametric generator for all keyboards in build123d WIP: board and battery models done, T420 case next.

## Reference pinouts

- [Framework Control Board FFC connectors](docs/pinouts/framework_ffc.md)
- [Mezzanine Connector (e.g. T60/T420)](docs/pinouts/mezzanine.md)
- [FFC1 (e.g. L420)](docs/pinouts/ffc1.md)
- [FFC2 (e.g. T480/T580/L14)](docs/pinouts/ffc2.md)
- [PCAL6416A IO expander](docs/pinouts/io_expander.md) - expander pins, solder jumpers

## Mechanical CAD

One parametric case generator for all supported keyboards, in [build123d](https://github.com/gumyr/build123d) (Python). Work in progress.
- Each keyboard is a variant: a row in a table, or its own file for the complex ones.
- The keyboard's angle and the print orientation are parameters: the gaps around the boards follow the print orientation.
- Few screws: snap fits wherever they can hold.
- Made for the Bambu Lab H2D. Panels with light windows print in two materials: translucent windows, opaque tunnels around each LED. Numpad keyboards are wider than the bed: their cases will be split in three, joined with long snap pins.

What to run for which model (in `3D-models/build123d/`, setup in [build123d CAD](docs/build123d.md)): open the file in VS Code and run its cells, or run the whole file with the venv's Python. Output goes to `3D-models/`:

| Model | Run | Cells | Output |
| --- | --- | --- | --- |
| T420 case, bars, panels, slider, battery envelopes | `rethink_case/cases/t420_case.py` | Setup, The case, Export | `release/T420/` |
| Test prints of parts of the T420 case | the same file | Setup, The case, Export | `tests/T420/` |
| T420 fit gauge (does the keyboard fit?) | `rethink_case/keyboards/t420_keyboard.py` | Setup, The keyboard, Fit gauge | `tests/T420/` |
| Folding leg (every keyboard, 2 per case) | `rethink_case/legs.py` | all | `release/universal/` |
| Molds for the silicone: the legs' caps, the strips under the case | the same file | all; `LEGS_IN_MOLD` and `STRIPS_IN_MOLD` in Molds set how many each casts, the console shows how much silicone to mix | `release/tools/` |
| Legs coupon (test print), leg and strip in TPU | the same file | all | `tests/legs/` |
| FFC cable guide (every keyboard) | `ReThink_adapter/ffc_guide.py` | all | `release/universal/` |

Files:
- [build123d CAD](docs/build123d.md): setup, workflow, files (WIP)
- `3D-models/build123d/rethink_case/`: the generator. Done: Control Board, adapter board and batteries with their keepouts and connector datums. Next: the T420 keyboard and its case.
- [3D-models/ReThink_adapter](3D-models/ReThink_adapter/): exported STEP and STL files of the FFC guide

First case prototype (T420), 3D printed:

<img src="docs/assets/photos/ReThink-5.jpg" width="50%" alt="T420 keyboard in the first ReThink case prototype"> <img src="docs/assets/photos/ReThink-20.jpg" width="45%" align="right" alt="T420 keyboard lifted out of the case: battery, Framework Control Board, FFC cables and adapter board inside">


##  <img src="docs/assets/ReThink_adapter_logo.svg" width="50%" alt="ReThink adapter">

Adapter board connects to Control Board using FFC cables, has connectors for different generations of ThinkPad keyboards, boost converters (for pointing stick, backlight) and I2C IO expander (the Control Board has too few pins for every key and LED).

<img src="docs/assets/photos/ReThink-19.jpg" width="50%" alt="Assembled ReThink adapter board v1.0">

Variants:
| Variant        | Connectors       | Backlight |        Pointing stick voltage         |
| -------------- | ---------------- | :-------: | :-----------------------------------: |
| Full (Default) | Mezz, FFC1, FFC2 |     ✅     |               3V3 or 5V               |
| Mezz_no_BL     | Mezz             |     ❌     |               3V3 or 5V               |
| FFC1           | FFC1             |     ❌     |               3V3 or 5V               |
| FFC2           | FFC2             |     ✅     | 3V3 or 5V (to be changed to 3V3 only) |

Solder jumpers change the defaults if needed:
- Pointing Stick supply 5V or 3V3, separately for Mezzanine/FFC1 and FFC2 (with level shifter bypass).
- IO expander supply: always on LED_3V3 (default) or switched TP_3V3.
- Charge pump and backlight boost always on, instead of controlled by the IO expander.
- 5V for T430 backlight on the Mezzanine connector (JP3, **only** for T430-like keyboards).

Defaults, jumper positions and the matching firmware options are in [IO expander](docs/pinouts/io_expander.md).

- [Schematic](circuit/ReThink_adapter_Schematic.pdf)
- [PCB](circuit/ReThink_adapter_PCB.pdf)
- [BOM](circuit/ReThink_adapter/bom/ReThink_adapter_default.csv)
- [Adapter bring-up](docs/adapter_bringup.md): checks for a freshly assembled board (WIP)
- [Adapter v1.0 notes](docs/adapter_notes.md): measurements, troubleshooting, next revision (WIP)

### Known Issues
- Pointing stick not working on low battery/poor (high ISR) cell. <br>
  The issue stems from high inrush current when switching on the pointing stick <br>
  Possible solutions:
  - use high quality high capacity cell (1000mAh INC503450 works fine)
  - reduce capacitance of TP_3V3 line - remove C3 if charge pump unused (untested)
  - add capacitor parallel to the battery (value not determined, 100uF electrolytic should help)
  - future revision: add soft-start load switch to adapter board

## Battery

- Connector: PicoBlade 3-pin (1.25 mm pitch) with NTC thermistor. It plugs into the Control Board from the side.
- Size: up to 85 × 35 × 6.5 mm (length × width × thickness) in the T420 prototype case. For the new cases: per keyboard, TBD.
- Known good: INC503450 1000 mAh (50 × 34 × 5 mm), see Known Issues. Framework's battery (78.4 × 21.2 × 6.5 mm) also fits.
- Pouch cells grow with age: the cases leave 0.6 mm above the cell.

## Firmware and Bootloader

- ZMK configuration: [rethink-zmk-config](https://github.com/Ziemniaczenka/rethink-zmk-config) (MIT), work in progress.
- Builds in Docker, the same way locally and on GitHub Actions. No Zephyr SDK needed on the PC.
- Control Board comes with MCUboot, so no programmer is needed. Flashing over USB:
  - hold the pairing button while plugging in USB,
  - or, with battery connected, hold the pairing button for 10s.
- Adapter jumpers and Control Board options (e.g. backlight power source) are set in one file: `config/rethink.conf`.

## Compatibility Table

| Keyboards                                                                                               | Connector | Backlight <br> (optional) | Pointing Stick supply <br> (**default**) | Board support (tested) | Firmware config | Case |
| ------------------------------------------------------------------------------------------------------- | --------- | ------------------------- | ---------------------------------------- | ---------------------- | --------------- | ---- |
| T60, T61, T400, R60, R61, R400, R500, W500, W700                                                        | Mezzanine | ❌                         | 5V                                       | ✅                      | rethink_t60     |      |
| T410, T420, T510, T520, W510, W520, X220                                                                | Mezzanine | ❌                         | 5V                                       | ✅                      | rethink_t420    | WIP  |
| T430, T530, W530, X230                                                                                  | Mezzanine | ✅                         | 5V                                       | ✅                      | rethink_t430    |      |
| L410, L412, L420, L421, L510, L512,<br>L520, SL300, SL410, SL510                                        | FFC1      | ❌                         | 5V                                       | ✅                      | rethink_l420    |      |
| T470, T480, A475, A485                                                                                  | FFC2      | ✅                         | 3V3                                      | ✅                      | rethink_t480    |      |
| T570, T580, P51s, P52s                                                                                  | FFC2      | ✅                         | 3V3                                      |                        |                 |      |
| L14g1, L14g2                                                                                            | FFC2      | ✅                         | 3V3                                      |                        |                 |      |
| L15g1, L15g2                                                                                            | FFC2      | ✅                         | 3V3                                      |                        |                 |      |
| E480, E485, E490, E495, L380, L390, L480, L490, T480s,<br>T490, T14g1, T14g2, P43, P43s, P14sG1, P14sG2 | FFC2      | ✅                         | 3V3                                      |                        |                 |      |
| E580, E585, E590, E595, L580, L590,<br>T590, P52, P53, P53s, P72, P73                                   | FFC2      | ✅                         | 3V3                                      | ✅                      | rethink_e580    |      |
| T15g1, T15g2, P15sG1, P15sG2                                                                            | FFC2      | ✅                         | 3V3                                      |                        |                 |      |
| P15g1, P15g2, P17g1, P17g2                                                                              | FFC2      | ✅                         | 3V3                                      |                        |                 |      |


Full lists in the connector pinouts.

## License

ReThink keyboard by Ziemniaczenka is licensed under CC BY-SA 4.0.
To view a copy of this license, visit https://creativecommons.org/licenses/by-sa/4.0/

Firmware ([rethink-zmk-config](https://github.com/Ziemniaczenka/rethink-zmk-config)) is licensed under MIT.

Component 3D models located under `circuit/libraries/3dmodels/` are the intellectual property of their respective manufacturers and are provided for reference/visualization purposes only. They are not covered by the above license; all rights remain with their original owners.

The Framework Control Board and battery 3D models are not part of this repository and not covered by the above license: "Framework Wireless Touchpad Keyboard © 2026 by Framework Computer Inc", licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), from [FrameworkComputer/Framework-Wireless-Touchpad-Keyboard](https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard). The case generator downloads them from a fixed commit and checks each file (see External models in [build123d CAD](docs/build123d.md)); the cases it makes have room shaped after them.

## Disclaimers
> Framework Control Board was provided pre-release by Framework Computer Inc. through Control Board Developer Program.

> ThinkPad and TrackPoint are registered trademarks of Lenovo. ReThink is an independent open-source project and is not affiliated with, endorsed by, or certified by Lenovo Group Limited.

## References
1. https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard
2. https://github.com/badjeff/kb_zmk_ps2_mouse_trackpoint_driver
3. https://github.com/rampadc/zmk-thinkpad
4. https://github.com/delingren/thinkpad_keyboards
5. https://github.com/Shaedil/zmk-config-fw-cb
6. https://github.com/zmkfirmware/zmk/pull/3387
