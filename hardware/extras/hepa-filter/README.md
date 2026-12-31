# Extra: HEPA and carbon filter

A clear box behind the riser, under the rack. A fan pulls chamber air through a HEPA and carbon filter and back into the chamber, or out into the room when the flap opens.

Without it: open the doors for PLA, and air the room for PETG. Add it before you print ABS or ASA.

## What you need
| Count | Part |
|---|---|
| 1 | H13 HEPA filter with a carbon layer, about 134 x 92 x 38 mm. Buy it first and measure it |
| 1 | Fan, 24 V, 80 x 80 x 38 mm |
| 1 | Micro servo, metal gears, 5 V |
| 1 | Printed air flap, 37 g PETG: air-flap.stl, Light setting |
| 1 | 5 mm steel pin, 40 mm |
| 0.7 m | Aluminum angle, 15 x 15 x 1.5 mm: 2 x 218, 2 x 70 and 2 x 60 |
| 1 | Clear polycarbonate, 3 mm, 400 x 400 mm, for the 7 box pieces |
| 1 | Riser back panel with air slots, 406 x 112 mm, cut from sheets/riser-back-with-air-slots_QTY1.dxf |
| | M3 screws, nuts and washers, foam strip, neutral-cure silicone, a drop of epoxy |

The 5 V converter of the dryer also feeds this servo, so you don't need a second one.
Drawings for the 7 pieces are in sheets/. From a 400 x 400 mm sheet, cut these rows, 5 mm per cut:
- top 380 x 87
- bottom 380 x 87
- box back 233 x 96 and fan plate 84 x 96
- door 175 x 102 and two ends 87 x 96

## Fit it
1. Unplug the printer. Take the plain panel off the back of the riser: four screws.
2. Have a new panel cut with 17 air slots, from sheets/riser-back-with-air-slots_QTY1.dxf (406 x 112 mm, 3 mm polycarbonate or 2 mm aluminum, by a CNC router). The bars between the slots are only 3 mm wide, so do not saw them by hand. Screw it on in place of the plain one.
3. Hold the box pieces square with tape and run silicone along the joints. Let it cure for a day.
4. Add the angles with M3 screws, nuts and washers. Tighten gently. Fix the fan on its plate.
5. Put the flap in and push the pin up through the bottom into it, with a drop of epoxy. Fit the servo below, its horn on the pin.
6. Screw the box to the riser panel with the two short angles. Seal the front edge with foam strip.
7. Move the stick-on cable clip from the riser panel to the back of the filter box, and lead the dryer's cable through it.
8. Slide the filter in, HEPA side to the fan, with foam strip around it. Close the door with four M3 screws.

## Wires, second control board
- Fan to FAN1, 24 V.
- Servo signal to PB6 on the BLTouch header. Plus and minus to the 5 V converter, not to the board.

Then turn the filter on: on the screen, Settings > Extras. The printer restarts when you switch it. You can also run `install/enable.sh filter` on the Dell. It needs the second control board.

The complete printer with the filter was checked in the 3D model for collisions before the filter became an extra. Nothing has been built or tested, and nobody has measured how well it filters. Have someone experienced check the wiring.
