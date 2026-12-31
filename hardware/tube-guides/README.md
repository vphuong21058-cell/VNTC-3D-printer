# PTFE tube holders and guides

## What the YUDX already has
The tool front (part 410) has a 25 mm deep seat for a 4 mm tube, and a pocket at the top, 8.5 mm wide and 5.5 mm deep. The YUDX parts list names no tube, no coupler and nothing that holds the tube or the wires above the tool.
The pocket suits an ECAS04 press-in coupler, which needs a hole of 8.3 mm and at least 5 mm deep (https://infinityflow3d.com/products/bowden-tube-press-fit-fitting-ecas04). It may sit slightly loose, so test one. Glue its outer ring if it turns, and keep glue off the clip.

## New parts, all PETG
| Part | Stage 1 | Stage 6 | Grams each |
|---|---|---|---|
| upgrade_tube_holder | 4 | 2 | 4.2 |
| upgrade_stage1_tube_guide | 1 | 0 | 22.8 |

- Tube holder: screws to the back of the tool with the tool's two upper screws, which become M3 x 8 instead of M3 x 6. The tube clicks in 8 mm above the tool. One zip tie holds the tube, another holds the wires.
- Stage 1 tube guide: sits on the rear top bar with two M5 x 10 screws and T-nuts. Four ECAS04 couplers press into it. Take it off when the rack goes on, because the rack's own passages replace it.

## Buy
| Item | Stage 1 | Stage 6 |
|---|---|---|
| ECAS04 coupler for 4 mm tube | 8 | 2, or reuse the four from the tube guide |
| PTFE tube, 2 mm bore, 4 mm outside | 4 m | 1 m |
| PTFE tube, 3 mm bore, 4 mm outside, for the TPU tool | 0 | 1.5 m |
| M3 x 8 button head screws | 8 | 4 |
| M5 x 10 screws and 2020 T-nuts | 2 | 0 |
| Small zip ties, 2.5 mm | about 20 | about 10 |

## Fit the tube
1. Cut the end square. Press the coupler into the tool and push the tube in 25 mm, until it stops.
2. Click the tube into the holder and close a zip tie lightly, so that the tube is not squeezed.
3. Leave 510 mm of free tube between the guide and the holder. With the rack on, leave 540 mm between the ceiling passage and the holder. The first bays need the most, and nearer ones can be up to 90 mm shorter.
4. Tie the wires loosely to the tube every 100 mm.
5. With the power off, move the head by hand to all four corners, low and high. No tube may pull tight, fold or touch the bed.

Stage 1 needs about 20 cm of free space above the printer for the arcs.

## What was checked
A bending calculation with one tube at a time, at three heights, in the four corners, parked, and right under the passage:
- Stage 1 guide: tightest bend 56 mm radius.
- Rack: tightest bend 35 mm radius, with the head high and right under its own passage. Loops hang up to 97 mm below the tool top, which stays above the nozzle.
- One data sheet for a 4 mm PTFE tube gives 32 mm as the minimum (https://docs.rs-online.com/d3d0/A700000014444617.pdf). That tube has a 2.9 mm bore, so this is only a guide.

Not checked: tubes catching on each other, the pull of the wires, and wear. Nothing has been printed.
In PETG these are for the 45 C chamber. Reprint the holders in ASA before 65 C.
