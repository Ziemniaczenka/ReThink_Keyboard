# Parts

<!-- Made by `python bom/bom.py docs` from the lists in bom/: change those, not this file. -->

What to buy or make for one keyboard. How it goes together: [Assembly](assembly.md).

| Part | E480 | T420 | Notes |
| --- | :---: | :---: | --- |
| ThinkPad T420 keyboard module |  | 1 | The case was tried with a T420 one. Others with the same connector: the table in the README |
| ThinkPad E480 keyboard module | 1 |  | Its two captive screws under the TrackPoint buttons are used |
| [Framework Control Board](https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard) | 1 | 1 |  |
| ReThink adapter board, Mezz_no_BL variant |  | 1 | The Full variant works too |
| ReThink adapter board, FFC2 variant | 1 |  | For pointing sticks on 3.3 V, the default on this connector. The Full variant works too |
| Li-ion cell with a 3-pin PicoBlade plug (1.25 mm) and NTC | 1 | 1 | Framework's battery, or INC503450 (1000 mAh). Up to 85 x 35 x 6.5 mm. Check the plug's polarity against the Control Board first |
| FFC cable, 34-pin, 0.5 mm pitch, 150 mm | 1 | 1 | Adapter board to Control Board. Contacts on the same side or on opposite sides: both work |
| FFC cable, 6-pin, 0.5 mm pitch, 150 mm | 1 |  | Backlight power. Contacts as on the 34-pin one: both work |
| Screw M2 x 5, pan head (ISO 7045) |  | 2 | Holds the keyboard from below |
| Heat-set insert M2 x 4, outer diameter 3.5 mm | 2 |  | For the keyboard's own screws. Pressed in with a soldering iron |
| Two-part casting silicone, Shore 50A | 12 g | 12 g | 7 strips and 2 leg caps, with 30 % to spare |
| [Printed parts of the T420 case](https://github.com/Ziemniaczenka/ReThink_keyboard/releases) |  | 1 | T420 and common zips, their README lists the parts |
| [Printed parts of the E480 case](https://github.com/Ziemniaczenka/ReThink_keyboard/releases) | 1 |  | E480 and common zips, their README lists the parts |

You also need: PETG, a little translucent filament for the LED windows, a small Phillips screwdriver. For the E480 also a soldering iron, for the inserts.

## Adapter board

Gerbers, BOMs and placement for each variant are in the `adapter` zip of the [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases).

| Variant | Components | BOM |
| --- | :---: | --- |
| Full | 58 | [ReThink_adapter_default.csv](../circuit/ReThink_adapter/bom/ReThink_adapter_default.csv) |
| Mezz_no_BL | 32 | [ReThink_adapter_Mezz_no_BL.csv](../circuit/ReThink_adapter/bom/ReThink_adapter_Mezz_no_BL.csv) |
| FFC2 | 34 | [ReThink_adapter_FFC2.csv](../circuit/ReThink_adapter/bom/ReThink_adapter_FFC2.csv) |

## For several keyboards

`python bom/bom.py need E480 T420=2` adds the parts up, with `--boards` down to the adapter board's components. See [bom.py](../bom/bom.py).
