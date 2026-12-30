# Printing the parts

What else you need: [Parts](parts.md). Putting it together: [Assembly](assembly.md).

Download the zips from [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases): the one for your keyboard and `common`. How many to print of each: [Printed parts](parts.md#printed-parts), also in the README of each zip.

Tested on a Bambu Lab H2D: 0.4 mm nozzle, 0.2 mm layers, PETG.

> [!NOTE]
> Alpha: both cases were printed once in full and work. The files have fixes from those prints that are not printed yet.

- **3MF**: for the slicer. Made for Bambu Studio and OrcaSlicer, parts are already turned for printing.
- **STEP**: exact geometry, for CAD.

## Case

The 3MF is one object with up to four parts:

| Part | What it does |
| --- | --- |
| `case` | the case |
| `fuzzy skin` | modifier: fuzzy skin on the outside, not where panels fit |
| `supports` | support enforcers under ceilings that can't bridge |
| `logo bridges` | modifier: direction of the bridges over the logo |

1. Open the 3MF. If the slicer imported geometry only, turn fuzzy skin on again for the `fuzzy skin` part.
2. Turn supports on with a **manual** type. Automatic supports also go into the snap fit sockets and are hard to remove. Support style: **Snug**, the default joins supports that stand apart.
3. Check the preview: supports should stand only under the enforcers. If one is in a socket, paint a support blocker over it.

## Control Board panels

Two materials: the windows over the LEDs are translucent. They are a separate part in the 3MF: give it the second filament.

## Snap fits

The sockets that face up hold the bars of the battery, Control Board and adapter board (T420), the top panel and the adapter board cover (E480).

The first push is harder than later ones: it breaks the arms in the socket off the small posts they were printed on.

Optional: `socket_tool` from `common` opens these sockets more gently, once each before any pin. On test plates they also survived without it.

1. End 1 in up to the shoulder, and out.
2. End 2 in up to the shoulder, and out.

The wide side of the tool goes along the slots of the socket. If it touches a wall, turn it by 180°.

## Folding legs

Supports on, **manual** type: the 3MF has enforcers under the foot and under the two pegs.

## Silicone parts

The strips under the case and the caps of the folding legs are cast in silicone. Print the molds from `common`: `strip_mold_x7` for the strips of one case, and `folding_leg_cap_mold_x2` (one case) or `_x6` (three cases) for the caps.

Recommended: two-part casting silicone, hardness **Shore 50A**.

| | Volume | Weight |
| --- | --- | --- |
| 1 strip | 0.96 ml | 1.2 g |
| 1 folding leg cap | 0.30 ml | 0.4 g |
| One case: 7 strips, 2 caps | 7.3 ml | 8.8 g |
| 7 strips, 6 caps | 8.5 ml | 10.2 g |

Mix about 30 % more, some stays in the cup: 9.5 ml (11.5 g) for one case, 11 ml (13 g) with the mold for 6 caps. Weights are for 1.2 g/ml; silicones differ (about 1.1 to 1.25), see the datasheet of yours.

1. You can try a drop on a piece of the same PETG first. Some platinum-cure silicones stay sticky on it.
2. Press each leg into the cap mold, its outer face up, until it clicks. The foot points into the cavity.
3. Strips: pour slowly from one end of each cavity, up to the brim. Caps: fill the slot in the foot first, then round it.
4. Draw a blade over the top of the mold and let it cure.
5. Pull the strips out. Push each leg out through the hole under it.
