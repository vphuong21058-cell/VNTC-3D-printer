# Nozzle height switch

The first tool presses this at the start of a print, so the printer knows the height of its nozzle. It stands beside the bed plate on the right, behind the wiper. It belongs to stage 3, because it needs the bed plate moved 9 mm to the left.

Position: **nozzle at X 250, Y 225. Top of the pin 1 mm above the bed plate** with its steel sheet on (Z = 1).

![Nozzle height switch](nozzle-switch.png)

## How it works
The spring pushes a green arm up against the switch, so the switch is pressed all the time. The nozzle pushes the pin down, the arm leaves the switch, and the switch lets go. A nozzle that comes too low only pushes the pin further down. The pin has 6.5 mm of room, 5.5 mm of it checked in the 3D model, and nothing presses on the switch.

Pressed from above in the usual way, this switch size has only 0.25 mm of safe travel after its click ([Omron D2F data sheet](https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf)). The software may go up to 2 mm lower, and that could break it.

## What you need
| Count | Part |
|---|---|
| 1 | Printed holder, 14 g PETG: nozzle-switch-holder.stl, Strong setting, no supports |
| 1 | Printed arm, 1.4 g PETG: nozzle-switch-arm.stl, Strong setting |
| 1 | Micro switch, D2F size, button type without a lever, wires on. The fourth one of the limit switch set |
| 1 | Steel dowel pin, 5 x 30 mm |
| 1 | Compression spring, 0.6 mm wire, 7 mm outside, 20 mm long. The inside must be wider than 5 mm |
| 1 | M3 x 10 socket head screw |
| 2 | M3 screws with washers and nuts, for the deck |

No soldering, and no plastic near the hot nozzle: it touches only the steel pin.

## Fit it
1. If the pin is tight in the holder, open the hole with a 5 mm drill. The pin must fall through by its own weight.
2. Slide the switch into its pocket from behind, button down, wires out at the top. Hold it with a small drop of glue.
3. Stand the spring in the holder and slide the green arm in over it.
4. Push the pin down through the top, the arm and into the spring.
5. Stand the holder on the deck beside the plate, with the pin under the nozzle at X 250, Y 225. It must not touch the bed plate. Mark the two holes, drill 3.4 mm through the deck, and screw it down. First look below the deck for cables.
6. Put the steel sheet on the bed. Set the top of the pin 1 mm above it and tighten the screw from behind.
7. Press the pin with a finger. It must go down about 4 mm and spring back, and the switch must click.

## Wire it, with the plug out
Use the switch's **C and NO** wires. They go to **STOP_2 (PG10)** on the main board: signal and GND. Leave the 5 V pin empty. Lead them down beside the bed's own cable. This cable does not go through the breakout board.

At rest the circuit is closed. It opens when the nozzle touches the pin, and also if a wire comes loose or the spring breaks.

## Before you use it
- Turn it on in the software, then run its first save (TOUCH_SAVE) with the bed as warm as in a print. The plastic holder grows a little in a warm chamber: by estimate 0.05 mm for 20 degrees.
- Stay beside the printer for the first save, with a hand on the emergency stop.
- Print the holder and arm again in ASA before you raise the chamber above 45 C.

Drawn and checked for collisions in the 3D model only. Nothing has been printed or tested. The Y reach of the head is an estimate, so check by hand that the nozzle gets to Y 225.
