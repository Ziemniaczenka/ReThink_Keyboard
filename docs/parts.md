# Parts

What to buy or make for one keyboard. How it goes together: [Assembly](assembly.md).

| Part | E480 | T420 | Notes |
| --- | :---: | :---: | --- |
| ThinkPad T420 keyboard module |  | 1 | The case was tried with a T420 one. Others with the same connector: the table in the README |
| ThinkPad E480 keyboard module | 1 |  | Its two captive screws under the pointing stick buttons are used |
| [Framework Control Board](https://github.com/FrameworkComputer/Framework-Wireless-Touchpad-Keyboard) | 1 | 1 |  |
| ReThink adapter board, Mezz_no_BL variant |  | 1 | The Full variant works too |
| ReThink adapter board, FFC2 variant | 1 |  | For pointing sticks on 3.3 V, the default on this connector. The Full variant works too |
| Li-ion cell with a 3-pin PicoBlade plug (1.25 mm) and NTC | 1 | 1 | Framework's battery, or INC503450 (1000 mAh). Up to 85 x 35 x 6.5 mm. Check the plug's polarity against the Control Board first |
| FFC cable, 34-pin, 0.5 mm pitch, 150 mm | 1 | 1 | Adapter board to Control Board. Contacts on the same side or on opposite sides: both work |
| FFC cable, 6-pin, 0.5 mm pitch, 150 mm | 1 |  | Backlight power. Contacts as on the 34-pin one: both work |
| Screw M2 x 5, pan head (ISO 7045) |  | 2 | Holds the keyboard from below |
| Heat-set insert M2 x 4, outer diameter 3.5 mm | 2 |  | For the keyboard's own screws. Pressed in with a soldering iron |
| Two-part casting silicone, Shore 50A | 12 g | 12 g | 7 strips and 2 leg caps, with 30 % to spare |
| [Printed parts of the T420 case](https://github.com/Ziemniaczenka/ReThink_keyboard/releases) |  | 1 | T420 and common zips: [Printed parts](#printed-parts) |
| [Printed parts of the E480 case](https://github.com/Ziemniaczenka/ReThink_keyboard/releases) | 1 |  | E480 and common zips: [Printed parts](#printed-parts) |

You also need: PETG, a little translucent filament for the LED windows, a small Phillips screwdriver. For the E480 also a soldering iron, for the inserts.

## Printed parts

How many to print for one keyboard. The zips are in the [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases). In the zip of a keyboard the file names start with its name: `E480_case`. How to print them: [Printing the parts](printing.md).

| Part | Zip | E480 | T420 | Notes |
| --- | --- | :---: | :---: | --- |
| `case` | keyboard | 1 | 1 |  |
| `control_board_top_panel` | keyboard | 1 | 1 | Two materials: the windows for the LEDs are translucent |
| `control_board_rear_panel` | keyboard | 1 | 1 | USB-C and the switch |
| `control_board_switch_slider` | keyboard | 1 | 1 |  |
| `control_board_bar` | keyboard | 1 | 1 | Holds the Control Board |
| `battery_envelope` or `battery_envelope_for_503450` | keyboard | 1 | 1 | For Framework's battery or for a 503450 cell |
| `battery_bar` | keyboard | 1 | 1 | Holds the battery, on the E480 also the adapter board |
| `adapter_board_bar` | keyboard |  | 1 | Holds the adapter board |
| `adapter_board_cover` | keyboard | 1 |  | Over the adapter board. The case also works without it |
| `keyboard_hook` | keyboard | 5 |  | Hold the keyboard, snapped into the case |
| `keyboard_bar_hook` | keyboard | 3 |  | The same, one held by the bar of the Control Board, two by the bar of the battery |
| `keyboard_cover_hook` | keyboard | 1 |  | The same, held by the adapter board cover |
| `folding_leg` | common | 2 | 2 |  |
| `ffc_guide` | common | 1 |  | Guides the 12-pin cable of the keyboard into the adapter board |
| `strip_mold_x7` | common | 1 | 1 | Mold for the silicone strips, all 7 at once. Can be used again |
| `folding_leg_cap_mold_x2` or `folding_leg_cap_mold_x6` | common | 1 | 1 | Mold for the silicone caps of the legs, for one case or for three. Can be used again |
| `socket_tool` | common | 1 | 1 | Optional, see [Snap fits](printing.md#snap-fits) |

## Adapter board

Gerbers, BOMs and placement for each variant are in the `adapter` zip of the [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases).

| Variant | Components | BOM |
| --- | :---: | --- |
| Full | 58 | [ReThink_adapter_default.csv](../circuit/ReThink_adapter/bom/ReThink_adapter_default.csv) |
| Mezz_no_BL | 32 | [ReThink_adapter_Mezz_no_BL.csv](../circuit/ReThink_adapter/bom/ReThink_adapter_Mezz_no_BL.csv) |
| FFC2 | 34 | [ReThink_adapter_FFC2.csv](../circuit/ReThink_adapter/bom/ReThink_adapter_FFC2.csv) |
