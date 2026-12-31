# Assembly

How a T420 or E480 case goes together. Orange: the part of the step, the arrow shows its way in.

What you need: [Parts](parts.md). How to print and cast it: [Printing the parts](printing.md).

## Before you start

- **Test the electronics on the table first**: [flash the firmware](https://github.com/Ziemniaczenka/rethink-zmk-config/blob/main/docs/flashing.md), connect everything, press every key. For a newly soldered adapter board: [Adapter bring-up](adapter_bringup.md).
- **Unplug USB and the battery** before you connect or disconnect a cable.
- **Battery plug**: check that its polarity matches the Control Board. Batteries with the same plug can be wired the other way round.
- **Snap fits:** the first push is harder than later ones. Push parts with two pins straight in, both at once. Optional: open the sockets with the socket tool first, see [Snap fits](printing.md#snap-fits).
- **E480:** press the two inserts into the holes under the pointing stick buttons with a soldering iron, straight, flush with the plastic round them.
- Snap fits click. If a part doesn't go in, take it out and look for leftover supports: don't force it.

## 1. Control Board and its panels

The same for both cases. Pictures: E480.

**Control Board:** down into the case, then back under the rear edge.

<img src="assets/assembly/E480_control_board.png" width="600" alt="Control Board going down into the case and back">

**Switch slider:** from the rear, its fork onto the knob of the switch. Then move it to the USB-C end, out of the way of the panel.

<img src="assets/assembly/E480_control_board_switch_slider.png" width="600" alt="Switch slider going in from the rear">

**Rear panel:** turned a little, the end with the tongue in first. Slide it so that the tongue goes under the case, then press the other end in until it clicks.

<img src="assets/assembly/E480_control_board_rear_panel.png" width="600" alt="Rear panel going into the rear of the case">

**Top panel:** tilted, the end with the tongue in first, then press the other end down until it clicks. Try the button: it clicks and comes back up.

<img src="assets/assembly/E480_control_board_top_panel.png" width="600" alt="Top panel going in tilted">

**Cables:** plug the FFC cables into the Control Board now, their other ends to the front. The T420 needs only the 34-pin one. Contacts on the same side or on opposite sides: both work, but the left edge of the cable has to end on the left at the adapter board too, so fold each cable an even number of times.

**Control Board bar:** over the front edge of the board and the cables, press it down on both ends. E480: put a `keyboard_bar_hook` into its right end first.

<img src="assets/assembly/E480_control_board_bar.png" width="600" alt="Control Board bar going down over the front edge of the board">

## 2. Battery

Put the battery into its envelope: `battery_envelope` for Framework's battery, `battery_envelope_for_503450` for a 503450 cell. Down into the case, then back. Lay its cable in the channel to the Control Board. Leave it unplugged for now.

<img src="assets/assembly/E480_battery.png" width="600" alt="Battery in its envelope going into the case">

## 3. Adapter board, E480

Snap the FFC guide onto the adapter board, over the 12-pin socket.

**Adapter board:** straight down, then forward under the two lips at its front corners.

<img src="assets/assembly/E480_adapter_board.png" width="600" alt="E480: adapter board going down and forward">

**Cables:** plug both into the adapter board. Fold them flat: to the right behind the adapter board, back again in front of the Control Board.

<img src="assets/assembly/E480_cable.png" width="600" alt="E480: the two FFC cables folded between the boards">

**Battery bar:** put two `keyboard_bar_hook` into it, then press it down over the cables. It holds the battery and the adapter board.

<img src="assets/assembly/E480_battery_bar.png" width="600" alt="E480: battery bar going down">

**Cover:** put the `keyboard_cover_hook` into its underside and press the cover down over the adapter board. The sockets for the cables of the keyboard stay open in front of it. The case also works without the cover.

<img src="assets/assembly/E480_adapter_board_cover.png" width="600" alt="E480: cover going down over the adapter board">

**Hooks:** five `keyboard_hook`, each down beside its place, then to the right until it clicks.

<img src="assets/assembly/E480_keyboard_hook.png" width="600" alt="E480: five hooks going into the case">

Continue with [the keyboard](#4-keyboard-e480).

## 3. Adapter board, T420

**Battery bar:** press it down in front of the battery.

<img src="assets/assembly/T420_battery_bar.png" width="600" alt="T420: battery bar going down">

**Adapter board:** its rear edge up, the front edge under the palm rest, then down and forward.

<img src="assets/assembly/T420_adapter_board.png" width="600" alt="T420: adapter board going in tilted">

**Cable:** plug it into the adapter board, fold what is too long flat.

**Adapter board bar:** press it down over the rear edge of the board and the cable.

<img src="assets/assembly/T420_adapter_board_bar.png" width="600" alt="T420: adapter board bar going down">

Continue with [the keyboard](#4-keyboard-t420).

## 4. Keyboard, E480

1. Plug the two cables of the keyboard into the adapter board, the 12-pin one through the guide. They fold back in front of the board.
2. Plug in the battery.
3. Check that no cable is pinched, then put the keyboard in: tilted, its rear edge under the rear edge of the case, down flat, then slide it forward onto the hooks.
4. Tighten the two screws under the pointing stick buttons, lightly: too tight pulls the inserts out.

<img src="assets/assembly/E480_keyboard.png" width="600" alt="E480: keyboard going in tilted, then flat and forward">

## 4. Keyboard, T420

1. Plug the cable of the keyboard into the Mezzanine connector of the adapter board.
2. Plug in the battery.
3. Check that no cable is pinched, then put the keyboard in: tilted, its rear edge under the rear edge of the case, down flat, then slide it forward.
4. Turn the case over and put in the two M2 x 5 screws. The first time each breaks through a thin layer in its hole.

<img src="assets/assembly/T420_keyboard.png" width="600" alt="T420: keyboard going in tilted, then flat and forward">

<img src="assets/assembly/T420_screw.png" width="600" alt="T420: two screws from below">

## 5. Strips and folding legs

The same for both cases, in the underside. Pictures: E480.

**Strips:** bend each one, put both ends into the slot, press it flat.

<img src="assets/assembly/E480_strip_front.png" width="600" alt="Silicone strips going into the underside">

**Folding legs:** at an angle, one peg into its hole first, then press the other side in. Fold it: it clicks.

<img src="assets/assembly/E480_leg.png" width="600" alt="Folding legs going into the underside">

## Taking it apart

In the reverse order. Beside the bars and panels there are notches and pits: lift each part there with a small screwdriver, at the end with the snap fit. Unplug the battery before anything else.
