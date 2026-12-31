# VNTC I breakout board, v2: nearly all low-voltage wires

Every wire from the printer plugs into this board. A short lead then goes from the board to the printer's control board. Not built or tested.

- Board: 100 x 100 x 1.6 mm, 2 layers, 1 oz copper. Four 3.2 mm holes for M3, 92 x 92 mm apart.
- No electronics on it, only straight connections.
- UPPER plug of each pair: wire from the printer. LOWER plug: lead to the control board.
- Not on this board: 230 V, the 24 V supply wires, USB and HDMI, servos and the humidity sensor.

## Wiring, main board (BTT Octopus v1.1 names)

If the kit has another control board, the breakout still works, but the names on the right change and the plugs may differ.

| On the breakout | Wire from the printer | Lead goes to |
| --- | --- | --- |
| T0 to T3, tool plug: S H H S | Sensor, heater, heater, sensor of one tool | HEAT to HE0 to HE3, SENS to T0 to T3 |
| TB | Bed sensor | TB |
| F0, F1 | Hotend fan, part fan | FAN0, FAN1 |
| F2 to F5 | Dock fans of T0 to T3 | FAN2 to FAN5 |
| BED | Control side of the bed relay (SSR) | BED OUT |
| S0, S1 | X switch, Y switch | STOP_0, STOP_1 |
| S5, S6 | Nozzle bed switch, door switch | STOP_5, STOP_6 |
| S2, S3, S4, S7 | Spare | not used |
| M0, M1 | B motor (left), A motor (right) | MOTOR0, MOTOR1 |
| M2 to M5 | Z front left, rear left, rear right, front right | MOTOR2 to MOTOR5 |
| M6 | Head motor | MOTOR6 |

A second copy can serve the second control board later. Its list is printed on the back.

## Rules that prevent damage

- Pull the mains plug before you plug or unplug anything. Unplugging a motor with power on can destroy its driver.
- Many plugs look the same. A fan lead in a sensor socket can destroy the control board. Label both ends of every lead.
- Ready-made XH leads come in two kinds: same order at both ends, or reversed. Buy the same-order kind and check each lead with a meter.
- Fans and BED: the wire on the + pin must reach + on the control board. Check the control board's + with a meter. BTT's manual says some early Octopus boards had the fan + and - printed the wrong way round.
- Switches: the lower plug has three pins. The left pin is not connected, the middle is GND, the right is the signal, as on Voron's Octopus drawing. Check this on your own board.
- Tool plugs: the two H wires can swap, and so can the two S wires. Never mix H and S.
- Motors: keep the wire order of the motor's own cable.

## Leads and plugs to buy, for one board

| Quantity | Part |
| --- | --- |
| 4 | Screw plug KF2EDGK-3.5-4P (LCSC C440849), one per tool |
| 4 | Screw plug KF2EDGK-3.5-2P (LCSC C440847), for HEAT |
| 4 pairs | 0.5 mm2 wire with ferrules, HEAT to the control board |
| 12 | XH 2.5 mm lead, 2 pins, plug at both ends, same order |
| 4 | XH 2.5 mm lead, 3 pins, plug at both ends, same order |
| 7 | XH 2.5 mm lead, 4 pins, plug at both ends, same order |

Shops often call XH "XH2.54". Wires from the printer also need XH plugs, unless they already have them.

## Order at JLCPCB, assembled (no soldering)

1. Upload 1-gerbers-for-JLC.zip. Set 2 layers, 1.6 mm, 1 oz, quantity 5. Black matches the picture; pick green if black costs more.
2. Turn on PCB Assembly: Economic if it is offered, top side, 2 boards (the smallest number).
3. Upload 2-parts-list-BOM.csv and 3-positions-CPL.csv.
4. In the preview, pins must sit on the pads and each connector must match its printed outline. The open side of the four tool connectors faces the top edge. Rotate any that are wrong. If unsure, send a screenshot before paying.

## Cost estimate, 2 assembled boards (fees and prices read 2026-12-28 and 2026-12-29)

| Item | US$ |
| --- | --- |
| 5 bare boards, offer price (second-hand source) | 2.00 |
| Setup, stencil, 5 part types, hand-soldering fee | 28.64 |
| 320 solder joints | 5.25 |
| Connectors | 5.77 |
| Total before shipping and tax | about 41.70 |

Plus about $2.80 for the screw plugs of one board. The XH leads are not priced yet.
Without this board, the same wires plug straight into the control board at no extra cost.

## Checks

- KiCad 7 layout check: no electrical errors, no unconnected pads.
- Heater tracks are 2 mm wide. A 48 W heater draws 2 A; the board is marked 3 A.
- Connector sizes come from the makers' drawings (Kefa) and KiCad's library (JST XH).

The smaller first version, for tools only, is in old-tools-only-v1/. Source: source/.

## Where it goes

Planned: in the electronics bay under the bed, beside the control board, rear left. Keep it at least 10 mm from the mains inlet, relay and 230 V wires. Before ordering, measure a free area of 100 x 120 mm and 45 mm high there. It needs a small printed bracket for its 92 x 92 mm holes, not drawn yet.
