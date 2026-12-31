# Tool docks that come off with one knob

The original YUDX dock wraps around the rail and slides on from the end, held by two screws. To take out a middle dock, you first have to slide off the ones beside it.
This version hangs on from the front. A small black block stays screwed to the rail and marks the position, and one green knob holds the dock.

The front carries the engraved name VNTC I, 0.6 mm deep, between the knob and the vents. It changes no size.

The vents over the dock fan are a honeycomb of 19 holes since 29 December 2026. Their open area is about the same as the old slots (415 against 412 mm2, calculated; airflow is not measured). The fan, its screws and the inside are unchanged. Picture: dock-vents.png.

Print it with the front face down, so the front is smooth and the vents need no bridging. Use supports only in the two small gaps at the feet. This replaces the earlier advice to print it on its back, which left far more overhang.

## For each dock
| Part | Qty |
|---|---|
| yudx_412_quick_dock, PETG, 51.3 g (replaces YUDX part 412) | 1 |
| upgrade_dock_block, PETG, 2.3 g | 1 |
| upgrade_dock_knob, PETG, 1.2 g | 1 |
| M3 x 8 button head screw and M3 T-nut for 2020 (6 mm slot) | 2 each |
| M3 x 12 socket head screw, pressed into the knob | 1 |
| M3 nut, pressed into the back of the block | 1 |

The two screws and T-nuts that held the original dock are not needed.

## Fit it
1. Press the nut into the back of the block. Screw the block to the front of the rail, with its rib in the slot. Blocks sit 44 mm apart, centre to centre.
2. Hang the dock over the rail and the block, and turn the knob finger tight.
3. Line up the head with the dock, then tighten the block's two screws. After that they stay tight.

## Swap a dock
Switch the printer off and let the tool cool. Click the tool out of the dock, unplug the dock fan, undo the knob and pull the dock toward you.

## Swap a tool
A tool was already held by its latches only. Its wires and filament tube are what slow a swap down, so give each tool one 6-pin plug near the dock (heater 2, sensor 2, fan 2) rated for at least 3 A per pin.
Only unplug with the power off. After a different tool goes in, set its offsets again from the screen.

## Limits
- Not printed or tried. By calculation the block has 0.15 mm of play on each side.
- Print one dock, block and knob first and check them on a short piece of 2020 rail.
- In PETG these are for the 45 C chamber. Reprint them in ASA before 65 C.
- It works whether the rail sits on the frame or on the gantry. YUDX's Klipper example has dock_fixed_to_gantry set to True, so the model now shows the rail on the gantry. How it is attached there is still a question for the author.
- The dock is a changed YUDX part, under GPL-3.0.
