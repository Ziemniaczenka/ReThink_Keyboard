# Printing the parts

Download the zips from [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases): the one for your keyboard and `common`. The README in each zip lists the parts and how many to print.

Tested on a Bambu Lab H2D: 0.4 mm nozzle, 0.2 mm layers, PETG.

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
2. Turn supports on with a **manual** type. Automatic supports also go into the snap fit sockets and are hard to remove.
3. Check the preview: supports should stand only under the enforcers. If one is in a socket, paint a support blocker over it.

## Control Board panels

Two materials: the windows over the LEDs are translucent. They are a separate part in the 3MF: give it the second filament.

## Snap fits

Pushed straight in, the first pin can break an arm in a socket that opens upwards. Open each of these once with `socket_tool` from `common`, before any pin:

1. End 1 in up to the shoulder, and out.
2. End 2 in up to the shoulder, and out.

The wide side of the tool goes along the slots of the socket. If it touches a wall, turn it by 180°.

They hold the bars of the battery, Control Board and adapter board (T420), the top panel and the adapter board cover (E480).

## Silicone parts

The strips under the case and the caps of the folding legs are cast in silicone. Print the molds from `common`. One casting makes 7 strips (one case) and 6 caps (three cases).

<!-- to write: which silicone, how to cast, assembly order, screws and inserts -->
