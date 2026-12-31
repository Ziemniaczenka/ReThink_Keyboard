# Adapter v1.0 notes

Measurements on the first assembled adapter, troubleshooting, and changes for a next revision. Test procedure: [Adapter bring-up](adapter_bringup.md).

## Measured

First adapter (Full variant) on the Control Board, no keyboard unless stated.

| What | Result | Verdict |
| --- | --- | --- |
| I2C rise time (30-70 %), 400 kHz, R1/R2 10 kΩ | SCL 300 ns, SDA 270 ns. The high level reaches about 3.1 V before the next edge | Works, at the Fast-mode limit (300 ns). Scope: ZOYI ZT-703S, 10× probe |
| Charge pump U2, 220 Ω on TP_5V (23 mA) | 5.0 V, ripple under 6 mV | Good |
| Boost U4 start on BUCK1, no load | VIN swings between 3.3 V and 1.7 V for about 1 ms (U4 precharges BL_5V), then steady. The board keeps running | Works, BUCK1 briefly overloaded |
| Boost U4 from a 3.3 V bench supply, 33 Ω on BL_5V (about 150 mA) | 5.0 V steady, ripple about 40 mV | Good: U4 itself delivers 150 mA |
| Boost U4 on BUCK1, 100 Ω on BL_5V (50 mA) | Steady. Ripple: VIN about 240 mV, BL_5V about 50 mV | Good |
| Boost U4 on BUCK1, 47 Ω on BL_5V (about 106 mA) | VIN drops to 2.1 V in frequent spikes, BL_5V is a 2.9-3.6 V sawtooth, coil whine | Fails: the VLED_BL path can't supply the ~0.19 A U4 needs (BUCK1's 200 mA limit, or the drop across Q3 and the cable) |
| System OFF, wired power-off on battery | 0.000 mA on the multimeter's mA range, as the bare board | Good, with every idle U1 pin on a pull (`idle-gpios`). Floating, U1 drew about 0.5 mA, TP2_RST alone about 100 µA |
| Stick switched on from a weak source | The board resets | See [Pointing stick switch-on](#pointing-stick-switch-on) |
| Two Norwegian L420 keyboards on FFC1, `rethink_scanner` | First: no key on SENSE6/SENSE7 (J4 pins 28/29) on either keyboard. After reworking all J4 pins: all 85 keys on one keyboard, all but Enter (SENSE6 × DRV10) on the other | J4 joints were open. The pinout matches the L420 schematic (CN5) |

Current with each keyboard, by FRU: [Keyboard power](keyboard_power.md).

Still to measure:
- The largest BL_5V load on BUCK1, between 50 mA (works) and 106 mA (fails): 68 Ω (74 mA), with VBL on the Control Board and VIN on the adapter measured together to split BUCK1's sag from the drop across Q3 and the cable.
- Backlight current of the T430 and T480 at full brightness and at the PWM duty limit (E580: [Keyboard power](keyboard_power.md#backlight)).
- How worn a cell can be before the stick's switch-on resets the board: scope VBAT and the 3.3 V rail at Fn+F8, with the E580 and the T420.

## Pointing stick switch-on

Control Board Q2 switches TP_3V3 on within tens of nanoseconds, so C3 and the stick's capacitors (about 10-20 µF) charge at once: a surge of a few hundred mA. If the source can't deliver it, the board resets, or keeps resetting in a boot loop.

| Source | Stick | Result |
| --- | --- | --- |
| Good 1000 mAh cell, 3.15 V | T420 (5 V) | Works. Through a multimeter: resets on the mA range, works on the 10 A range |
| Worn 400 mAh cell (about 350 mΩ), 3.45 V | T420 (5 V) | Resets |
| Bench supply through a multimeter's mA range | E580 (3.3 V) | Boot loop below 3.8 V. With 100 µF across the battery input: works down to 3.2 V |
| EFM32 kit, 3.3 V | E580 (3.3 V) | Boot loop |
| EFM32 kit, 3.3 V | T420 (5 V) | Needs 1000 µF across the battery input |

- **Worn cell:** replace it.
- **Bench:** use the multimeter's 10 A range or bridge it, or add a low leakage capacitor across the battery input at the board (values above). Not on LED_3V3 (BUCK2's output): with 100 µF there the board doesn't start.
- **Firmware:** can't soften the surge. After such a reset it leaves the stick off until USB power or Fn+F8. After 3 resets in a row on battery it goes to ship mode.
- **Early Control Boards:** the prerelease bootloader also switches TP_3V3 on at every power-up, so a weak source can loop before the firmware runs, until the bootloader is updated.

Details: [Pointing stick switch-on surge](https://github.com/Ziemniaczenka/rethink-zmk-config/blob/main/docs/power.md#pointing-stick-switch-on-surge) in the firmware repository.

## If something doesn't work

| Symptom | Check |
| --- | --- |
| Expander not found, or I2C errors now and then | Rise time is at the limit: run i2c22 at 100 kHz (`clock-frequency = <I2C_BITRATE_STANDARD>`) or fit 4.7 kΩ for R1/R2 |
| Board resets or the backlight flickers when it switches on | U4's precharge pulls VLED_BL down. Lower the load, or feed VLED_BL from VSYS (Control Board resistor option, `CONFIG_RETHINK_BACKLIGHT_SUPPLY_VSYS`) |
| Backlight dim or whining at high brightness | VLED_BL overloaded: lower `CONFIG_RETHINK_BACKLIGHT_MAX_DUTY`, or VSYS as above |
| System OFF current above a few µA | A U1 pin between the rails: a keyboard pin not covered by its shield's `idle-gpios`, or firmware without them. Ground candidates one at a time and watch the current |
| HOTKEY, PWRSWITCH, DRV15-17 dead or acting together | U1 pins 3-7: bridges or opens at the HVQFN24 (bring-up 4.4, 4.5, 4.12, 4.15) |
| A whole SENSE row missing on every keyboard of one connector | An open joint on that connector's SENSE pin: see bring-up 5.7 |
| Board resets when the stick switches on (boot loop, or at Fn+F8) | Worn cell, or a multimeter or bench supply in the way: [Pointing stick switch-on](#pointing-stick-switch-on) |
| Pointing stick doesn't start | TP_3V3 is off from boot; PUMP_EN only with TP_3V3 on; TP1/TP2_RST rest on pull-downs until the pointing stick driver drives them |

## For a next revision

- **I2C pull-ups:** 4.7 kΩ for R1/R2 gives margin at 400 kHz.
- **PUMP_EN across resets:** when the Control Board resets, U1 keeps PUMP_EN high while TP_3V3 may drop. Until the firmware rewrites U1, the LM2775's EN is above its supply (rating: VIN + 0.3 V). Add about 10 kΩ between U1 P0_0 and U2 EN; with R25 (100 kΩ) EN still reaches about 3 V.
- **Boost input:** U4 precharges BL_5V's 64 µF at up to ~1 A, more than BUCK1 delivers. Best: more input capacitance on VIN (C9 is 10 µF), which also lowers the ripple. Or less capacitance on BL_5V, or a boost with a gentler start.
- **TP_3V3 switch-on:** a load switch with a set rise time of about 1 ms (e.g. TPS22917 or TPS22918, SOT-23-6) in front of the stick and the pump, switched on by TP_3V3 itself. C3 behind it, about 1 µF in front: about 70 mA at switch-on. For 5 V sticks also less capacitance on TP_5V, or a 5 V boost with a set soft start instead of the pump. Decide after the measurement above.
- **VLED_BL source:** BUCK1 or VSYS, decide once real backlight currents are known.
- **U1 package:** the HVQFN24 bridged on two sides at hand assembly and is hard to inspect. Use the TSSOP24 version (PCAL6416APW, 0.65 mm pitch), or smaller stencil apertures.
- **Test pads:** add pads for SCL, SDA and INT. J9-J11 and the jumper pads worked well.
