# Keyboard power

Battery current with each keyboard on the adapter. Two keyboards of the same model can differ by a factor of two, almost all of it in the pointing stick, so each one is listed by its FRU.

## Setup

- Control Board on battery (about 4.2 V), USB unplugged, multimeter's mA range in series with the battery.
- [Firmware](https://github.com/Ziemniaczenka/rethink-zmk-config) with the shell (`-Snippet rethink-usb-shell`), at the commit in the table. Connected over Bluetooth, idle, stick at 80 reports per second (default on battery).
- Stick off: with Fn+F8, which switches TP_3V3 and the charge pump off.
- 5 V sticks (Mezzanine, FFC1) run from the adapter's charge pump, so the battery pays about twice the stick's own current. 3.3 V sticks (FFC2) are supplied directly.

## Measurements

| Keyboard | FRU | Layout | Port | Stick off | Stick on | Lock LEDs | Firmware | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T420 | 45N2161 (P/N 45N2126, model C9-90N0) | Norwegian ISO | Mezzanine, TP1 5 V | 1.56 mA | 19.1 mA | Caps Lock +1.9 mA | 1396ae9, 42ded20 | 2026-11-08 |
| T420 | 45N2241 (P/N 45N2206, model C989) | US ANSI | Mezzanine, TP1 5 V | 1.5 mA | 25.5 mA | | 1396ae9, 42ded20 | 2026-11-11 |
| L420 | 45N2373 | Norwegian ISO | FFC1, TP1 5 V | 1.5 mA | 33 mA | | 42ded20 | 2026-11-11 |
| L420 | 45N2362 | Norwegian ISO | FFC1, TP1 5 V | 1.5 mA | 18 mA | | 42ded20 | 2026-11-11 |
| T480 | 01AX516 | UK ISO | FFC2, TP2 3.3 V | 1.6 mA | 4.5 mA | Caps Lock: 5.0 mA, 8.0 mA with the stick | 5796c7e | 2026-11-11 |
| E580 | 01YN773 | US ANSI (Thai legends) | FFC2, TP2 3.3 V | 1.5 mA | 2.1 mA | Caps Lock 3.2 mA, Num Lock 3.3 mA; both and the stick 4.8 mA | 5796c7e | 2026-11-11 |

T420: same readings with both commits. T480 and E580: Alt+Fn+F8 (press-to-select) was still bound, otherwise as in 5796c7e.

## Notes

- The stick adds 0.6 mA (E580) to 31.5 mA (L420 45N2373) to the board's 1.5 mA. The 3.3 V sticks of 2018 draw about a tenth of the 5 V sticks of 2011.
- Caps Lock LED adds 1.7 mA on the E580, 1.9 mA on the T420, 3.4 mA on the T480 (depends on the keyboard's resistor).
- When not used, the firmware switches the stick off after 10 minutes and, on battery, the whole board after 30 minutes (about 7 µA).
- T420 stick: ID 01, firmware 0e. Press-to-select doesn't work on the T480's and E580's sticks: newer generations dropped it.

## Backlight

Battery current at the firmware's two steps (Fn+Space): 51 % and 100 % of the duty cap (`CONFIG_RETHINK_BACKLIGHT_MAX_DUTY`, or `backlight max` in the shell). Same setup, stick on, with 100 µF across the battery input ([why](adapter_notes.md#pointing-stick-switch-on)). VLED_BL from BUCK1 (3.3 V), boosted to 5 V by U4.

| Keyboard | FRU | PWM | Cap | Off | Low | High | Firmware | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E580 | 01YN773 | 4096 Hz | 10 % | 2.2 mA | 28 mA | 53 mA | 1e4f733 | 2026-11-17 |
| E580 | 01YN773 | 25 kHz | 10 % | 2.3 mA | 27.5 mA | 50.5 mA | after 1e4f733 | 2026-11-17 |
| E580 | 01YN773 | 25 kHz | 15 % | | 38.7 mA | 75.9 mA | after 1e4f733 | 2026-11-17 |
| E580 | 01YN773 | 25 kHz | 20 % | | | 93-100 mA | after 1e4f733 | 2026-11-17 |

- About 5 mA per 1 % of duty. Full duty would draw about 0.5 A, more than BUCK1 delivers (200 mA at 3.3 V), so the firmware caps the E580 at 20 %.
- Coil whine: audible at 4096 Hz with the keyboard out of its case, faint at 25 kHz at the low step, silent at 50 kHz and 100 kHz. The firmware uses 50 kHz.
- Ripple at 4096 Hz: VLED_BL 610 mV p-p (dips of about 40 µs, one per PWM period), BL_5V 62 mV p-p, battery input 100 mV p-p (through the meter).
- On USB, the backlight lowered the charge current (450 mA): the nPM1300's USB input limit was 500 mA. The firmware now raises it to 1.5 A on USB-C sources that offer 1.5 A or 3 A: 440 mA into the cell with the backlight on (see the firmware's docs/power.md).
