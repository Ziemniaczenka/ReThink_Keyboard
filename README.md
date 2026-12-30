 ![ReThink Keyboard logo](docs/assets/ReThink_keyboard_logo.svg)

### Adapting older ThinkPad laptop keyboard modules into standalone BT+wired keyboards using Framework Control Board.

<img src="docs/assets/photos/ReThink-41.jpg" width="100%" alt="Two ReThink keyboards side by side: E480 and T420">

**Keeping full functionality of keyboards:**
- **All keys**, including most Fn combinations
- **Pointing Stick** with its buttons, middle-button scrolling and press-to-select
- **Backlight** with two brightness levels on Fn+Space
- **Status LEDs**

<img src="docs/assets/photos/ReThink-51.jpg" width="70%" alt="E480 keyboard in its case with the backlight on">


## Hardware overview
- **Framework Control Board** - nRF54LM20A, Bluetooth/dongle/USB-C connection, nPM1300 power management IC.
- **ReThink Adapter Board** - bridge between Control Board and ThinkPad keyboards.
- **3D-Printed case** - housing for components, different for each keyboard type.
- **ThinkPad keyboard modules** - 6- and 7-row, classic and chiclet, with or without backlight, with integrated Pointing Stick (nub) and navigation keys. Full list TBD.
- **ZMK Firmware** - based on Zephyr RTOS, provides customizability. Each keyboard type type is its own shield. See [rethink-zmk-config](https://github.com/Ziemniaczenka/rethink-zmk-config).

> Note: This is preliminary information. Everything is subject to change and more information will follow.

> [!IMPORTANT]
> While there is a human behind this project, a lot of files were made with use of AI:
> - most of the text in files other than README
> - the code in `3D-models/build123d/`
> 
> Do with that information as you will.

## Status

- [x] **Adapter Board**:    V1.0 designed, parts arrived, first board assembled and tested.
- [x] **Firmware**:         first release: [rethink-zmk-config](https://github.com/Ziemniaczenka/rethink-zmk-config/releases) for T420 and E480. Keys working on T60, T420, L420, T480, E480 and E580.
- [x] **Case**:             T420 and E480: alpha. Each was printed once in full and works, the fixes from both prints are in the files but not printed yet. E580: an early proposal, don't print it.

## Reference pinouts

- [Framework Control Board FFC connectors](docs/pinouts/framework_ffc.md)
- [Mezzanine Connector (e.g. T60/T420)](docs/pinouts/mezzanine.md)
- [FFC1 (e.g. L420)](docs/pinouts/ffc1.md)
- [FFC2 (e.g. T480/T580/L14)](docs/pinouts/ffc2.md)
- [PCAL6416A IO expander](docs/pinouts/io_expander.md) - expander pins, solder jumpers

## Mechanical CAD

Parametric case generator built in [build123d](https://github.com/gumyr/build123d) (Python). Work in progress.  
- Each keyboard has a file with its measurements and a file with its case, using shared files for components like the boards, battery, panels or legs.
- Few screws:  ([SnapShroom](https://github.com/Ziemniaczenka/SnapShroom)) printed compliant joint whenever possible.
- Silicone nonslip strips and folding legs with overmolded caps.
- Testing on BambuLab H2D, using multimaterial supports, 2nd material for translucent windows for LEDs.

**Files to print:** STEP and 3MF files are attached to the [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases).

Files:
- [Parts](docs/parts.md): what to buy for each keyboard
- [Assembly](docs/assembly.md): step by step, with pictures
- [Printing the parts](docs/printing.md): slicer settings, supports, snap fits, silicone
- [build123d CAD](docs/build123d.md): setup, workflow, files
- `3D-models/build123d/rethink_case/`: the generator
- [3D-models/release/universal](3D-models/release/universal/): exported STEP and STL files of the FFC guide

Printed cases, E480 and T420:

<img src="docs/assets/photos/ReThink-22.jpg" width="49%" alt="E480 keyboard in its printed case"> <img src="docs/assets/photos/ReThink-25.jpg" width="49%" alt="T420 keyboard in its printed case">

USB-C and the wired/wireless switch at the rear, silicone strips and folding legs underneath:

<img src="docs/assets/photos/ReThink-44.jpg" width="49%" alt="Rear of the E480 case: USB-C port, switch and an open folding leg with a silicone cap"> <img src="docs/assets/photos/ReThink-47.jpg" width="49%" alt="Underside of the case: ReThink logo, seven silicone strips and two open folding legs">


##  <img src="docs/assets/ReThink_adapter_logo.svg" width="50%" alt="ReThink adapter">

Adapter board connects to Control Board using FFC cables, has connectors for different generations of ThinkPad keyboards, boost converters (for pointing stick, backlight) and I2C IO expander (the Control Board has too few pins for every key and LED).

<img src="docs/assets/photos/ReThink-19.jpg" width="50%" alt="Assembled ReThink adapter board v1.0">

Variants:
| Variant        | Connectors       | Backlight | Pointing stick voltage |
| -------------- | ---------------- | :-------: | :--------------------: |
| Full (Default) | Mezz, FFC1, FFC2 |     ✅     |       3V3 or 5V        |
| Mezz_no_BL     | Mezz             |     ❌     |       3V3 or 5V        |
| FFC1           | FFC1             |     ❌     |       3V3 or 5V        |
| FFC2           | FFC2             |     ✅     |          3V3           |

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
- Size: up to 85 × 35 × 6.5 mm (length × width × thickness) in both cases.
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

| Keyboards                                                                                               | Connector | Backlight <br> (optional) | Pointing Stick supply <br> (**default**) | Board support (tested) | Firmware config | Case  |
| ------------------------------------------------------------------------------------------------------- | --------- | ------------------------- | ---------------------------------------- | ---------------------- | --------------- | ----- |
| T60, T61, T400, R60, R61, R400, R500, W500, W700                                                        | Mezzanine | ❌                         | 5V                                       | ✅                      | rethink_t60     |       |
| T410, T420, T510, T520, W510, W520, X220                                                                | Mezzanine | ❌                         | 5V                                       | ✅                      | rethink_t420    | alpha |
| T430, T530, W530, X230                                                                                  | Mezzanine | ✅                         | 5V                                       | ✅                      | rethink_t430    |       |
| L410, L412, L420, L421, L510, L512,<br>L520, SL300, SL410, SL510                                        | FFC1      | ❌                         | 5V                                       | ✅                      | rethink_l420    |       |
| T470, T480, A475, A485                                                                                  | FFC2      | ✅                         | 3V3                                      | ✅                      | rethink_t480    |       |
| T570, T580, P51s, P52s                                                                                  | FFC2      | ✅                         | 3V3                                      |                        |                 |       |
| L14g1, L14g2                                                                                            | FFC2      | ✅                         | 3V3                                      |                        |                 |       |
| L15g1, L15g2                                                                                            | FFC2      | ✅                         | 3V3                                      |                        |                 |       |
| E480, E485, E490, E495, L380, L390, L480, L490, T480s,<br>T490, T14g1, T14g2, P43, P43s, P14sG1, P14sG2 | FFC2      | ✅                         | 3V3                                      | ✅                      | rethink_e480    | alpha |
| E580, E585, E590, E595, L580, L590,<br>T590, P52, P53, P53s, P72, P73                                   | FFC2      | ✅                         | 3V3                                      | ✅                      | rethink_e580    |       |
| T15g1, T15g2, P15sG1, P15sG2                                                                            | FFC2      | ✅                         | 3V3                                      |                        |                 |       |
| P15g1, P15g2, P17g1, P17g2                                                                              | FFC2      | ✅                         | 3V3                                      |                        |                 |       |


Full lists in the connector pinouts.

## License

ReThink keyboard by Ziemniaczenka is licensed under [CC BY-SA 4.0](LICENSE), except the code of the case generator.

The code in `3D-models/build123d/` is licensed under [GPL-3.0-or-later](3D-models/build123d/LICENSE). The cases and other models it makes, and the ReThink logo in `rethink_case/assets/`, are CC BY-SA 4.0 like the rest.

Firmware ([rethink-zmk-config](https://github.com/Ziemniaczenka/rethink-zmk-config)) is licensed under MIT.

Component 3D models located under `circuit/libraries/3dmodels/` are the intellectual property of their respective manufacturers and are provided for reference/visualization purposes only. They are not covered by the above license; all rights remain with their original owners.

The Framework Control Board and battery 3D models are not part of this repository and not covered by the above license: "Framework Wireless Touchpad Keyboard © 2026 by Framework Computer Inc", licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), from [FrameworkComputer/Framework-Wireless-Touchpad-Keyboard](https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard). The case generator downloads them from a fixed commit and checks each file (see External models in [build123d CAD](docs/build123d.md)); the cases it makes have room shaped after them.

## Disclaimers
> Framework Control Board was provided pre-release by Framework Computer Inc. through Control Board Developer Program.

> ThinkPad and TrackPoint are registered trademarks of Lenovo. ReThink is an independent open-source project and is not affiliated with, endorsed by, or certified by Lenovo Group Limited.

> Logo made in collaboration with [gowomb](https://www.instagram.com/gowomb/).

## References
1. https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard
2. https://github.com/badjeff/kb_zmk_ps2_mouse_trackpoint_driver
3. https://github.com/rampadc/zmk-thinkpad
4. https://github.com/delingren/thinkpad_keyboards
5. https://github.com/Shaedil/zmk-config-fw-cb
6. https://github.com/zmkfirmware/zmk/pull/3387
