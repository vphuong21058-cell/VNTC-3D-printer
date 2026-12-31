# VNTC breakout board, v1

One plug per tool for the tool cables, inside the cable box. Not built or tested. Low voltage (24 V) only.

- Board: 100 x 38 x 1.6 mm, 2 layers, 1 oz copper. Four 3.2 mm holes at 94 x 11 mm, for M3 screws.
- Tools: T0 to T5. The first build uses T0 to T3.
- Top row: cable from the tool. Bottom row: cable to the printer's control board.
- It is wires only, with no electronics, so it works with any control board that runs the hotends on 24 V.

## Wiring

Each plug has four screws, in this order: S, H, H, S.

| Tool | H and H (heater, 0.5 mm2) go to | S and S (sensor, 0.25 mm2) go to |
| --- | --- | --- |
| T0 | HE0 | T0 |
| T1 | HE1 | T1 |
| T2 | HE2 | T2 |
| T3 | HE3 | T3 |
| T4 (stage 6) | second board HE2 | second board T2 |
| T5 (stage 6) | second board HE3 | second board T3 |

Connector names are for a BTT Octopus v1.1. If the kit has another board, use its hotend heater and sensor connectors.

- The two H wires can swap places, and so can the two S wires. Never mix an H with an S: that puts 24 V on the sensor input.
- The order reads the same from both ends, so a tool plug in the bottom row cannot send heater power to a sensor.
- Put ferrules on the wires. The plug takes up to 1.5 mm2.
- Label each plug with its tool. A plug in another tool's place would heat the wrong tool.
- Before the plugs go in, measure each one: H to H is about 12 ohm for a 48 W heater; S to S is usually about 100 kohm at room temperature; H to S must show no connection.
- Dock fans stay on their own cables in the chains, as in the wiring guide.

## Order at JLCPCB, assembled (no soldering)

1. Upload 1-gerbers-for-JLC.zip. Set: 2 layers, 1.6 mm, 1 oz, quantity 5. Black matches the picture; pick green if black costs more.
2. Turn on PCB Assembly: Economic if it is offered, top side, 2 boards (the smallest number).
3. Upload 2-parts-list-BOM.csv and 3-positions-CPL.csv.
4. In the preview, every connector's open side must face the nearest long edge of the board, with its pins on the pads. If one is turned, rotate it there. If you are unsure, send a screenshot before paying.
5. The plugs are not part of the assembly. Buy 8 for four tools (12 for six): KF2EDGK-3.5-4P, LCSC C440849. Other brands sell the same type as 15EDGK-3.5-4P.

## Cost (prices read 2026-12-28 and 2026-12-29)

| Item | US$ |
| --- | --- |
| 5 bare boards up to 100 x 100 mm (offer price, second-hand source) | 2.00 |
| Assembly setup, stencil, part loading, hand-soldering fee | 16.36 |
| 96 solder joints | 1.57 |
| 24 board connectors, C441173 | 2.67 |
| 12 plugs, C440849 | 3.94 |
| Total before shipping and tax | about 26.50 |

Bare boards with 12 connectors and 12 plugs are about 7.30 before shipping, but somebody must solder 48 pins.

## Checks

- Layout check in KiCad 7: no electrical errors, no unconnected pads.
- Heater track: 2.5 mm wide on both sides. A 48 W heater draws 2 A; the plug maker rates it at 7 to 10 A depending on the standard. The board is marked 4 A to leave margin.
- Connector size and holes follow the maker's drawing (KF2EDGR-3.5).

Source: source/ (KiCad file, script, STEP with plugs; plug height is an estimate).
