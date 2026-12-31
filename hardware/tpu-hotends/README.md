# TPU tool (T5): which hotends fit

Every option bolts into the same YUDX tool body with the same two M3 x 16 screws, at the same place as a Bambu X1C hotend. To swap: undo two screws and the plugs, fit the new hotend, then run `install/tpu-hotend.sh v6`, `volcano` or `x1c` from the VNTC I software folder on the printer's computer. The printer then asks for the needed calibration steps before it prints. Check that the sensor type in the settings matches the sensor you bought.

| Option | Filament | What to buy | What to make | Status |
|---|---|---|---|---|
| V6 type | 2.85 mm | Heat break with M7 and M6 threads and any M6 nozzle for 2.85 or 3 mm filament | heat-sink-V6.step and heater-block-V6.step, both aluminum | Drawn in the 3D model |
| Volcano type | 2.85 mm | The same heat break, a stock Volcano heater block (20 x 20 x 11.5 mm) and a Volcano nozzle for 2.85 or 3 mm filament | heat-sink-Volcano.step only | Measure the block first, see below |
| Bambu X1C type | 1.75 mm | The same hotend as T0 to T4 and a PTFE tube, 3 mm outside and 2 mm inside, pushed into the tool front | Nothing | For normal 1.75 mm TPU |

## Volcano: measure the block before you order the sink
E3D does not publish the hole positions on the pages I found. The block fits if:
- it is 14 mm wide or less,
- the nozzle hole's center is 6.3 mm or less from the nearest long edge (the screws of the bed switch are behind it),
- nozzle tip to block top is about 26 mm. The sink starts 28.3 mm above the tip.
The heater must go in upright with its wires at the top.

## Do not fit
- A complete E3D V6: 22 mm wide, and the opening is 20.6 mm.
- Slice Mosquito 2.85 mm (27 x 18 x 41 mm): it would hit the bed switch screws and the fan mount.
- E3D Revo: I found no 2.85 mm version.

## For any other hotend
It must fit in 15 mm width, and nozzle tip to mount hole center must be 44.8 mm. The two mount holes are 7 mm apart.

Nothing here has been made or tested. Someone qualified should check it before you order.

## Cost (estimates from the shopping list, 2026-12-29, not quotes)
V6 type: about 141,000 to 408,000 VND. Volcano type: about 122,000 to 256,000 VND plus a stock block with no price found yet. No clear saving with the Volcano, so the shopping list uses the V6 type. The heat break's M7 and M6 threads still need confirming with the seller.
