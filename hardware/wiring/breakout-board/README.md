# VNTC I breakout board, v5 compact: nearly all low-voltage wires

Every wire from the printer plugs into this board. A short lead then goes from the board to the printer's control board. Not built or tested.

- Board: 100 x 68.7 x 1.6 mm, 2 layers, 1 oz copper.
- Four 3.2 mm holes for M3. From the top left corner, in mm: (50, 13.2), (44.8, 47.2), (3.6, 65), (96.4, 65). The bracket must also hold up the two top corners.
- All plugs go in from above. Keep about 45 mm of height free.
- No electronics on it, only straight connections.
- UPPER socket of each pair: wire from the printer. LOWER socket: lead to the control board.
- It takes: all 6 tools, 7 motors, 8 fans, 4 switches, the optional filter's fan, bed sensor, bed relay signal, and the dryer's signal, fan, sensor and humidity sensor.
- Tools 5 and 6 (T4 and T5), the dryer and the filter still need the second control board, because the first one has no free outputs. Leave their sockets empty until then.
- Not on this board: 230 V, the 24 V supply wires, USB and HDMI, the dryer heater's own power wires, the dryer vent and filter servos, the chamber heater and its sensors, the filament switches and the TPU extruder motor.

## Wiring (BTT Octopus v1.1 names)

If the kit has another control board, the names on the right change and the plugs may differ.

| On the breakout | Wire from the printer | Lead goes to |
| --- | --- | --- |
| T0 to T3: S H H S | Sensor, heater, heater, sensor of one tool | H and H to HE0 to HE3, S and S to T0 to T3 |
| B LEFT, A RIGHT | B motor, A motor | MOTOR0, MOTOR1 |
| Z FRONT L, Z REAR L | Z motors on the left | MOTOR2, MOTOR3 |
| Z REAR R, Z FRONT R | Z motors on the right | MOTOR4, MOTOR5 |
| HEAD | Head motor | MOTOR6 |
| DOOR | Door switch | STOP_6 |
| X, Y | X switch, Y switch | STOP_0, STOP_1 |
| NOZZLE | Nozzle bed switch | STOP_5 |
| BED TEMP | Bed sensor | TB |
| HOTEND, PART | Hotend fan, part fan | FAN0, FAN1 |
| DOCK 0 to DOCK 3 | Dock fans of T0 to T3 | FAN2 to FAN5 |
| SSR | Control side of the bed relay | BED OUT |
| T4: S H H S | Tool 5: sensor, heater, heater, sensor | Second board: H and H to HE2, S and S to T2 |
| T5: S H H S | Tool 6: sensor, heater, heater, sensor | Second board: H and H to HE3, S and S to T3 |
| DOCK 4, DOCK 5 | Dock fans of T4 and T5 | Second board: FAN3, FAN4 |
| FILTER | Fan of the optional HEPA filter, 24 V | Second board: FAN1 |
| DRY SIG | Input of the dryer's heater switch (MOSFET) | Second board: HE1 |
| DRY FAN | Dryer fan, 80 mm, 24 V | Second board: FAN2 |
| DRY TMP | Dryer outlet sensor | Second board: TB |
| HUMIDITY | Humidity sensor SHT31, 4 wires | Second board: I2C header |

## Rules that prevent damage

- Pull the mains plug before you plug or unplug anything. Unplugging a motor with power on can destroy its driver.
- Many plugs look the same. A fan lead in a sensor socket can destroy the control board. Label both ends of every lead.
- Tool plugs: the two H wires can swap, and so can the two S wires. Never mix H and S: that puts 24 V on the sensor input.
- Before a tool plug goes in, measure it: H to H is about 12 ohm for a 48 W heater, S to S is usually about 100 kohm at room temperature, H to S must show no connection.
- Ready-made XH leads come in two kinds: same order at both ends, or reversed. Buy the same-order kind and check each lead with a meter.
- Fans and SSR: + is the left pin. Check the control board's + with a meter. BTT's manual says some early Octopus boards had the fan + and - printed the wrong way round.
- DRY SIG carries only the control signal. Never connect the dryer heater itself or its supply here; that current is too high for the board.
- DRY SIG has a plus and a minus: + is the left pin, as for the fans.
- HUMIDITY: keep the same order of 3.3 V, GND, SDA and SCL from the sensor to the second board. Check it with a meter, because a wrong order can destroy the sensor.
- Switches: the lower socket has three pins. The left pin is not connected, the middle is GND, the right is the signal, as on Voron's Octopus drawing. Check this on your own board.
- Motors: keep the wire order of the motor's own cable.

## Leads and plugs to buy, for one board

| Quantity | Part |
| --- | --- |
| 12 | Screw plug KF2EDGK-3.5-4P (LCSC C440849), two per tool |
| 6 pairs | 0.5 mm2 wire with ferrules, for the heaters to the control boards |
| 6 | XH 2.5 mm lead, 2 pins, plug at ONE end, bare wires at the other, for the tool sensors |
| 14 | XH 2.5 mm lead, 2 pins, plug at both ends, same order. For DRY SIG the far end is bare, for a screw terminal |
| 4 | XH 2.5 mm lead, 3 pins, plug at both ends, same order |
| 8 | XH 2.5 mm lead, 4 pins, plug at both ends, same order. Check the plug of the I2C header first |

For the first 4 tools you need 8 screw plugs, 4 sensor leads, 8 two-pin, 4 three-pin and 7 four-pin leads.

Shops often call XH "XH2.54". Wires from the printer also need XH plugs, unless they already have them.

## Order at JLCPCB, assembled (no soldering)

1. Upload 1-gerbers-for-JLC.zip. Set 2 layers, 1.6 mm, 1 oz, quantity 5. Black matches the picture; pick green if black costs more.
2. Turn on PCB Assembly: Economic if it is offered, top side, 2 boards (the smallest number).
3. Upload 2-parts-list-BOM.csv and 3-positions-CPL.csv.
4. In the preview, pins must sit on the pads and each socket must match its printed outline. All sockets of one type must face the same way. Rotate any that are wrong. If unsure, send a screenshot before paying.

## Cost estimate, 2 assembled boards (fees and prices read 2026-12-28 and 2026-12-29)

| Item | US$ |
| --- | --- |
| 5 bare boards, offer price (second-hand source) | 2.00 |
| Setup, stencil, 4 part types, hand-soldering fee | 25.57 |
| 376 solder joints | 6.17 |
| Sockets | 7.18 |
| Total before shipping and tax | about 40.90 |

Plus about $3.90 for the 12 screw plugs. The XH leads are not priced yet.
The bare board price is the same up to 100 x 100 mm, so size does not change it.
Without this board, the same wires plug straight into the control board at no extra cost.

## Where it goes

Planned: in the electronics bay under the bed, beside the control board, rear left. Keep it at least 10 mm from the mains inlet, relay and 230 V wires. Before ordering, measure a free area of about 110 x 80 mm and 45 mm high. It needs a small printed bracket, not drawn yet.

## Checks

- KiCad 7 layout check: no electrical errors, no unconnected pads.
- Heater tracks are 2.5 mm wide on both sides. A 48 W heater draws 2 A; the board is marked 3 A.
- Socket sizes come from the makers' drawings (Kefa) and KiCad's library (JST XH). Sockets sit 0.3 mm or more apart.

Earlier versions: old-v3-4-tools/, old-v2-100x100/ and old-tools-only-v1/. Source: source/.
