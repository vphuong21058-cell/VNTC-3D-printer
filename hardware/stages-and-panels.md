# Stages, panels and printed parts for the 250 mm build

Stage 1 is a working printer with four 1.75 mm tools (person, 2026-12-29: "Make 4 tools first"). Everything in later stages bolts on from outside or above.
Panel sizes marked "Voron" come from the Voron project's own 250 mm drawings (Drawing_DXFs/Panels). The others come from the 3D model.

## Buy these the right size in stage 1, so nothing is bought twice
- 24 V supply: LRS-350-24, not LRS-200-24.
- Printer mains inlet with its own T10A slow-blow fuse. The heater supply later gets its own.
- Roll-in or hammer-head 2020 T-nuts, which can be added to a finished frame.
- One controller board. The second board comes with tool 5, or with the rack.
- Tools and docks are separate units on one 2020 rail at the front, so tools 5 and 6 are added later, one at a time. The first four sit at X 15, 59, 103 and 147.
- Buy and test one hotend first, then the other three.
- Without the rack, the four spools need their own holders beside or above the printer.
- The dock rail probably rides on the gantry: YUDX's own Klipper example has `dock_fixed_to_gantry: True`, and the author's macros make no Z move. The 3D model now shows it so. How it is attached is not known, so ask the author before cutting it.
- Each dock comes off to the front with one knob: quick-docks/README.md. A block stays on the rail and keeps the position.
- Each tool gets a printed tube and wire holder, and stage 1 a tube guide on the rear top bar: tube-guides/README.md. Leave about 20 cm free above the printer.
- One Octopus board: four tools use all its heater, sensor and fan outputs, so an electronics fan connects straight to 24 V.
- Printable area: about X 0 to 240 and Y 25 to 235. The front limit is the parked tools, measured from the YUDX CAD. The back limit is an estimate.

## Power
| | Stage 1, 4 tools | Full build |
|---|---|---|
| Motors | 50 W | 50 W |
| Boards, fans, light | 50 W | 80 W |
| Tools heating from cold | 3 at a time, 144 W | 3 at a time, 144 W |
| Printer 24 V supply | about 245 W of 350 W | about 275 W of 350 W |
| Heater supply | none | about 275 W of 350 W |
| Mains at 230 V | about 4 A | about 9 A over two inlets |
Estimates, with a 400 W bed. Not measured.

## Stage 1 panels: cut once, kept for good
| Qty | Panel | Size, mm | Material | Cut-outs |
|---|---|---|---|---|
| 2 | Side (Voron) | 383 x 403 x 3 | Polycarbonate | None now. The right one gets the chute opening later, 62 x 35 plus 4 holes of 3.4: purge-station/right-side-panel_383x403x3-polycarbonate.dxf |
| 2 | Door (Voron) | 191.5 x 403 x 3 | Polycarbonate | None |
| 1 | Bottom (Voron) | 369.2 x 369.2 x 3 | Any stiff sheet | Use 250_Bottom_Panel.dxf |
| 1 | Deck (Voron) | 369 x 369 x 3 | ACM or polycarbonate | Use 250_Deck_Panel.dxf, it has cable openings |

## Stage 1: do not buy
| Panel | Why |
|---|---|
| Top, 383 x 383 (Voron) | The rack replaces it. PLA and PETG print fine with an open top. |
| Back, 383 x 403 (Voron) | The heated chamber uses a different, aluminum back. Until then use corrugated plastic or leave it open. |

## Later panels
| Stage | Qty | Panel | Size, mm | Material |
|---|---|---|---|---|
| Rack | 3 | Riser front and sides | 406 x 114 x 3 | Polycarbonate, 4 holes of 3.4. The left one also gets a notch for the tool cables at its lower edge: 22 wide, 29 high, its middle 43 mm from the rear end |
| Rack | 1 | Riser back | 406 x 112 x 3 | Polycarbonate, 4 holes of 3.4: drybox-sheets/riser-back_QTY1.dxf |
| Rack | 1 | Ceiling | 408 x 408 x 2 | Aluminum, 8 holes of 14.6 and notched corners |
| Rack | 1 | Rack floor | 409 x 499 x 3 | Aluminum, 8 holes of 14.6 |
| Rack | 1 | Lid | 438 x 528 x 3 | Polycarbonate, 6 holes of 4.4 |
| Rack | 1 | Hood front | 430 x 146 x 3 | Acrylic or polycarbonate |
| Rack | 2 | Hood sides | 504 x 146 x 3 | Acrylic or polycarbonate |
| Chute or chamber | 1 | Back panel | 383 x 403 x 2 | Aluminum, air openings only. The chute no longer goes through it |
| Dryer | 1 | Dryer lid | 167 x 457 x 3 | Polycarbonate only, it gets warm |
## Drybox: polycarbonate sheets
All flat, 3 mm clear polycarbonate. Files: hardware/drybox-sheets. Saw or router the sheets. Laser cutting scorches polycarbonate.
| Qty | Sheet | Size, mm | Holes |
|---|---|---|---|
| 1 | Rack front | 416 x 126.5 | 7 of 3.8, 4 of 3.4 for the screen |
| 2 | Rack side | 500 x 126.5 | 7 of 3.8 |
| 1 | Rack back | 432 x 270.5 | 13 of 3.8, 4 of 4.8, 1 of 22, 2 of 14 for cables |
| 1 | Dryer floor | 150.5 x 442 | 2 of 14.6 |
| 1 | Dryer side | 442 x 213 | none |
| 1 | Dryer front end | 147.5 x 213 | none |
| 1 | Dryer back end | 147.5 x 213 | 1 of 20.6, 1 of 5, 1 of 14 for cables |

The dryer sheets have no screw holes in the files. Drill them 3.8 mm through sheet and angle together, about 100 mm apart. Keep holes at least 6 mm from an edge.
Every sheet is a rectangle with round holes, so straight saw cuts and holes drilled at home also work.
Sheets sold as 3 mm can really be 2.5 to 3 mm. By the drawing that still fits: no sheet sits in a slot, and the trims have a lip on one side only. Fill the small gap behind the lip with neutral-cure silicone. Do not use sheet thicker than 3 mm without checking.
Join the sheets with aluminum angle, M3 screws, nuts and wide washers. Tighten gently. No thread locker, acetone or acetic silicone: they can crack polycarbonate.

## Cutting the polycarbonate
All 17 pieces of the rack, dryer, hood and riser fit on one 1220 x 1100 mm sheet: hardware/polycarbonate-cutting-layout.png, with 5 mm per cut. The layout needs only straight edge-to-edge saw cuts. It uses 1218 x 1070 mm, so 30 mm is spare. Ask the shop for its cut width first.

## Air filter: an extra
Since 30 December 2026 the filter is an extra, not part of the normal build. A plain riser back panel, 406 x 112 mm, closes its opening. Without the filter, open the doors for PLA and air the room for PETG. Add it before printing ABS or ASA.
Files and steps: extras/hepa-filter/README.md. The front USB ports are an extra too: extras/usb-ports/README.md.

## Camera and light (stage 2)
The camera sits in a printed pocket in the front riser panel, at the front right corner under the rack. The pocket is open to the room and closed to the chamber, so the camera stays cooler than the chamber. Its temperature is not measured or calculated.
The lens is at X 143, Y -163, Z 481 mm in the 3D model, turned 45 degrees to the left and 56 degrees down. In the model it sees about 96 % of the print area at the start and 93 % at 210 mm height, with 4 tools parked and the head at X 235, Y 200. Cables and tubes were not counted.
The front riser panel needs a 71 x 64 mm opening and 2 extra 3.4 mm holes: wiring/camera/front-riser-panel_406x114x3-polycarbonate.dxf. Cut the clear window, 42 x 42 mm with 3 holes of 2.8 mm, from the piece that falls out.
Light: two 250 mm strips under the left and right top bars, 24 V straight from the supply through a 2 A fuse, always on. They are 60 mm below the lens and face down.
The housing is PETG. Print it again in ASA with the other hot-zone parts before 65 or 70 C.

## Purge station
No servo. It copies the idea of Bambu's A1 purge wiper: a springy steel flap sits about 3 mm under the nozzle, the blob cools on it, and the head moves left and shakes the blob off against a fixed fork. Then the nozzle crosses the silicone wiper.
Printed: chute, base, flap clamp, bin rail and bin. Metal: the flap, 0.5 mm stainless, 66 x 12.7 mm, in hardware/purge-station/. Clamp it with two M3 x 16 screws.
The chute floor needs aluminum tape and PTFE film. In PETG the chamber limit of 45 C applies.
On the right side of the printer (person, 2026-12-29). The bin sits outside the right side panel and sticks out 85 mm. It needs 150 mm more to pull out.
A 250 mm Voron moves X from 0 to 250, and the plate is 255 mm wide, so the plate is moved 9 mm to the left. Its right edge is then at X 243.5. This costs about 10 mm of print width.
Positions with the nozzle at X 250: blob at Y 145, starting at Z 2. Shake at Y 162 to 173. Fork at Y 176 to 179, top at Z 1, so that the hotend sleeve passes about 1.5 mm above it while wiping at Z 0.3 (from the CAD, not measured). Wiper Y 179 to 209. Straight drop into the chute at Y 165.

Nozzle height switch: nozzle at X 250, Y 225, top of the pin at Z 1. It stands on the deck behind the wiper, 3 mm from the purge base and 1 mm from the plate. Wires to STOP_2 on the main board. Files and steps: nozzle-switch/README.md.
The nozzle must reach X 250, which stands 6.5 mm past the plate. Check this and that the plate can move 9 mm before printing the parts.

## Other drybox parts
| Other part | Made from | Why |
|---|---|---|
| Trims on the top edges | PETG at home, 12 pieces, 133 g | They carry the seals. Reprint the 4 dryer trims in ASA before 70 C |
| Wall and floor beside the dryer heater | Aluminum 1.5 mm, bent, drybox-metal/dryer-heater-wall.step | The heater surface reaches about 120 C |
| Air wall and heater shelf | Aluminum 1.5 mm | They touch or face the heater |
| Rack floor | Aluminum 3 mm | Carries all spools |
| Chamber ceiling | Aluminum 2 mm | Above the hot chamber |

The earlier printed walls are in hardware/drybox-sheets/old-printed-version.zip. They do not fit together with these sheets.

Bent and slotted parts must be cut from the files in the 3D model, not from this table.
The chute goes through the right side panel, so cut that opening when you fit the chute.

## YUDX printed parts
YUDX does not state a plastic. This is my judgment from where each part sits.
| Part | Stage 1 | With a heated chamber |
|---|---|---|
| Tool front 410, part-cooling duct mount 404, dock air guide 413, dock nozzle cleaner 414 | Buy in ABS or ASA | Same parts stay |
| Tool back 411, dock 412 (quick version with block and knob, see quick-docks), hotend fan mount 405, carriage mount 401 | PETG | Reprint in ASA |
| Covers 402 and 403, extruder housing 406, spacers 407 to 409 | PETG | Reprint in ASA |
For four tools, that is four each of 410, 413 and 414, and one 404, to buy.

## Cheaper ways to make the YUDX metal and SLS parts
| Part | Size, mm | Suggestion |
|---|---|---|
| Base plate 303, lightweight file | 56 x 60 x 3 | Ask for a laser-cut quote in 3 mm aluminum. Drill, tap and countersink the holes yourself. May work, not tested: check the bearing holes for size. |
| Front plates 304 and 305 | 24.5 x 60 x 4 | Keep CNC. They have steps and countersinks. |
| Gear plates 301 and 302 | 12 x 38 x 2 | Keep CNC. Bearing seats need accuracy. |
| Gear rack 601 | 56 x 14.7 x 2.5 | Keep wire cut, as YUDX says. |
| Gears 501 and 502 | small | Keep SLS. Teeth this fine do not print well with a 0.4 mm nozzle. |
All of these are needed once, not once per tool. Order them together from one maker to pay for shipping once.

