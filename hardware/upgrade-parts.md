# VNTC I upgrade parts, bought one by one

For the 250 mm Voron 2.4 with the YUDX changer. Every item is a standard part. No kits.
Prices are not in here. "Final" means the design depends on it as written. "May change" means measure or decide first.
Not included: the Voron itself, the YUDX parts (its BOM.xlsx with N = 6 tools), and the controller boards (see the software's pins.cfg).

## Order to buy in
See stages-and-panels.md. Stage 1 is the printer, the changer and four tools. Everything below except four X1C hotends and the LRS-350-24 comes later.

## Hotends
| Qty | Part | Status |
|---|---|---|
| 5 | Bambu X1C / P1 type hotend, 0.4 mm hardened, with ceramic heater and thermistor (T0 to T4). Not the A1 type: it does not fit the YUDX tool. | Final. Buy 1 to test, then 3 more for stage 1 |
| 1 | TPU tool for 2.85 mm (T5). A complete E3D V6 does not fit the YUDX opening. See "TPU tool" below | Test first |

## Frame and rack
| Qty | Part | Status |
|---|---|---|
| 4 | 2020 extrusion, 6 mm slot, 500 mm (2 base rails, 2 rack rails) | Final |
| 4 | 2020 extrusion, 370 mm | Final |
| 4 | 2020 extrusion, 100 mm | Final |
| 24 | 2020 corner bracket with M5 x 10 screws and T-nuts | Final |
| 32 | M3 x 8 button head screw with 2020 T-nut | Final |
| 4 | Rubber foot, 38 mm, M5 | Final |
| 4 | 8 mm smooth steel rod, 228 mm | Final |
| 4 | 8 mm smooth steel rod, 82 mm | Final |
| 2 | 5 mm steel pin, 46 mm (lid hinges) | Final |
| 4.3 m | Aluminum angle, 15 x 15 x 1.5 mm: rack corners 2 x 104 and 4 x 236; dryer box 2 x 189, 2 x 211, 445 and 2 x 133; hood 390, 2 x 470 and 2 x 126 | Final |
| 1 sheet, 1220 x 1100 mm | Clear polycarbonate sheet, 3 mm, for all 17 pieces, 1.22 m2 of parts. Layout: polycarbonate-cutting-layout.png, straight saw cuts only, 5 mm per cut | Final |
| 1 set | Aluminum sheet parts, laser cut, some bent: 1, 1.5, 2 and 3 mm. Files are under Build it in the 3D model. The rack walls and dryer box are no longer in this set: they are polycarbonate sheets. | May change after the heaters are measured |
| 1 | Screw set for the sheets: about 60 x M3 x 10 with nuts and wide washers, 12 x M3 x 8 with T-nuts for the frame, neutral-cure silicone. No thread locker or acetone on polycarbonate. The count is an estimate | Final |
| 1 m2 | Melamine foam, 12 mm; and about 0.5 m2 of 20 mm | Final |
| 5 m | Silicone foam strip, self-adhesive, 10 x 3 mm | Final |
| 1 | Furniture wall strap | Final, safety |

## Chamber heater and dryer
| Qty | Part | Status |
|---|---|---|
| 1 | PTC fin heater, insulated, 24 V, 150 W, about 140 x 46 x 26 mm (chamber) | Measure first |
| 1 | PTC fin heater, insulated, 24 V, 100 W (dryer). The model assumes 98 x 32 x 26 mm, from one listing, not checked; up to 140 x 46 x 26 mm fits too with a larger window in its shelf. Not 150 W: the supply is sized for 100 W | Measure first |
| 1 | Fan 24 V, 120 x 120 x 25 mm, ball bearing, 70 C or more (a 38 mm thick one also fits) | Final |
| 1 | Fan 24 V, 80 x 80 x 38 mm, ball bearing, 70 C or more, for the dryer (25 mm thick is enough here). | Final |
| 1 | 24 V 350 W enclosed supply, Mean Well LRS-350-24, genuine (chamber and dryer heaters). Same type as the printer's supply | Final, safety |
| 1 | Steel box for it, with its own switched IEC inlet and T10A slow-blow fuse | Final, safety |
| 2 | KSD301 manual-reset thermostat, normally closed, 70 C | Final, safety |
| 2 | KSD301 manual-reset thermostat, normally closed, 90 C (after the ASA reprint) | Later, safety |
| 2 | One-shot thermal fuse, 84 C, 10 A, DC rated (plus spares) | Final, safety |
| 2 | One-shot thermal fuse, 110 C, 10 A, DC rated | Later, safety |
| 2 | 24 V relay with 40 A DC contacts, and a socket with screw terminals or push-on terminals already crimped | Final, safety |
| 2 | DC MOSFET module, 24 V, 30 A, with heatsink and screw terminals | Final |
| 3 | DC fuse holder with 7.5 A, 7.5 A and 5 A fuses | Final, safety |
| 4 | NTC 100k thermistor, 3950 or matching the firmware | Final |
| 1 | SHT30 or SHT31 temperature and humidity sensor in a small shell (for example SHT30-68), cable already on | Final |
| 1 | Micro servo, metal gears, 5 V (dryer vent) | Final |
| 1 | 24 V to 5 V converter, 3 A, with screw terminals or wires already on | Final |
| 500 g | Orange silica gel | Final |
| 1 | Smoke alarm | Final, safety |

## Printer power supply
| Qty | Part | Status |
|---|---|---|
| 1 | 24 V 350 W, Mean Well LRS-350-24, genuine. Replaces the LRS-200-24 | Final, safety |
| 1 | T10A slow-blow fuse for the printer's own mains inlet | Final, safety |

### Power budget (24 V side, estimates unless marked)
| Load | Watts |
|---|---|
| Motors | 50 |
| Boards, fans and light | 80 |
| X1C hotend, cold (reported by users, about 30 W once hot) | 48 each |
| E3D 2.85 mm hotend | 40 |
| All six tools heating from cold | 410 total |
| Three tools heating from cold | 274 total, 78 % of 350 W |

So the software must heat at most three tools from cold at the same time.
Second supply: chamber heater 150 W, dryer heater 100 W, fans and servo about 25 W. Together about 275 W, 79 % of 350 W, with everything on at once.
A PTC heater can draw more for a moment when it is cold. If that overloads the supply, Mean Well says it restarts by itself (hiccup mode, 110 to 140 % of its power). Check this on the bench.
Before 30 December 2026 the design had two 150 W chamber heaters, a 150 W dryer heater and an LRS-600-24. Do not fit those heaters on the 350 W supply.

### Mains at 230 V
| Inlet | Worst case |
|---|---|
| Printer: bed 400 W (assumed; check the label), LRS-350, RS-25 | about 5.7 A |
| Heater box: LRS-350 | about 3.4 A (Mean Well's figure for 230 V) |

Together about 9 A. They still must not share one 10 A fuse. Each has its own inlet and fuse.
The wall circuit must carry both. Have someone qualified check the fuses, cables, earth and circuit.

## Chute and wiper
| Qty | Part | Status |
|---|---|---|
| 1 | Nozzle wiper, silicone or brass, base about 30 x 8 x 6 mm | Measure first |
| 1 | PTFE film, self-adhesive, 100 x 100 mm, for the chute floor | Final |
| 1 | Aluminum tape, 60 x 100 mm, under the film on the chute floor | Final |
| 1 | Purge flap, 0.5 mm stainless steel strip, 66 x 12.7 mm, two 3.4 mm holes. Cut by hand or from purge-station/ | Final |

## Tubes, glue and plastic
| Qty | Part | Status |
|---|---|---|
| 6 m (4 m of it in stage 1) | PTFE tube, 2 mm bore, 4 mm outside | Final |
| 1.5 m | PTFE tube, 3 mm bore, 4 mm outside | Final |
| 8 | Tube fitting, M10 x 1 thread, 4 mm tube | Final |
| 10 (8 in stage 1) | ECAS04 press-in coupler, 4 mm tube, for the tools and the stage 1 guide | Final |
| 1 | Epoxy rated 120 C, instead of instant glue on the YUDX magnets and balls | Final |
| 3 kg | PETG for all printed parts of the whole build, bought as you need it | Calculated |
| 1 kg | ASA for the second set of hot-zone parts | Later |
| 15 m | Silicone wire: 1.5 and 0.5 mm2 | Final |
| 3 m | Green-yellow earth wire, 1.5 mm2, with 6 ring terminals | Final |
| 1 | Silicone grommet for an 18 mm hole, for the heater duct | Final |
| 0.5 m | Double-sided foam tape, 12 mm wide, for the 5 stick-on cable clips and the 3 front cable trays | Final |
| 1 set | Crimp terminals: ferrules, rings and forks, 6.3 mm push-on, insulated butt connectors, JST-XH plugs | Final |
| 1 set | Bare metal crimp sleeves and glass-fibre sleeving, for the thermal fuses and heater leads | Final, safety |
| 10 | Lever connector, Wago 221 type, for the cool electronics bay only | Final |
| 1 | Crimp pliers for these: ferrules, insulated terminals and JST plugs. Often sold as one set with changeable jaws | Final |
| 1 | USB 2.0 camera board, 1080p, 38 x 38 mm, holes 28 or 34 mm apart, M12 lens with manual focus, about 83 degrees diagonal (stage 2) | Measure before printing its housing |
| 1 | USB 2.0 cable for the camera, 2 to 3 m, straight to the Dell | Final |
| 3 | M2.5 x 35 button head bolt with nut, for the camera and its window | Depends on lens height |
| 4 | M3 x 12 button head screw, for the camera housing, with 2 T-nuts and 2 plain nuts | Final |
| 0.5 m | 24 V white LED strip, 4000 K, COB, 10 mm wide, about 10 W per metre, with wires on or clip-on connectors. Two pieces of 250 mm | Final |
| 1 | Inline fuse holder with 2 A fuse, for the LED strips | Final |
| 2 | M3 x 8 screw with 2020 T-nut, for the cable box (stage 1) | Final |
| 2 | M3 x 10 screw, for its lid | Final |
| 50 | Small zip tie, 2.5 mm | Final |
| 2 | Steel P-clip, for the hot wires at the dryer | Final |

No soldering (person, 29 December 2026). KSD301 thermostats: take the type with 6.3 mm tabs. Leave out the optional hall sensor 226 of the YUDX: it is a bare part that needs solder. The YUDX bed switch 216 (Omron D2F-01) only has solder or circuit board pins: buy it with wires on, or have a repair shop add them.

The wiring guide with every cable: https://claude.ai/artifact/Wcjy2LJ4RCpKaTArUVkgir. Picture and clip files: wiring/.

## Bed leveling
Nothing extra. YUDX already includes its probe, an Omron D2F-01 microswitch (its part 216).

## Hand loading, bays 1 to 5 (replaces the motorized feeders)
Push the filament into the funnel by hand until it stops. The YUDX's own gears take over at the next pickup.
| Qty | Part | Status |
|---|---|---|
| 7 | Micro switch, D2F size, wires already on: bays 1 to 5, and dryer bays 7 and 8 | Final |
| 3 | Printed loading guide for two spools each, PETG | In the 3D model |
| 6 | M3 x 10 screw | Final |

Dropped from the list: 5 NEMA14 motors, 5 TMC2209 drivers for them, 5 drive gears, 5 bearings, 5 springs and 31 screws.

## Belt adjustment
Nothing to buy except one long 2.5 mm hex key with a ball end.

## TPU tool, T5, 2.85 mm (last stage)
A whole E3D V6 is 22 mm wide and too long. The YUDX opening is 20.6 mm. So the hotend is a bolt-in unit: two M3 x 16 screws hold it, and other types can take its place. Options, limits and STEP files: tpu-hotends/README.md. The V6 type below is the one in the 3D model. A Volcano type needs only one custom part instead of two.
| Qty | Part | Status |
|---|---|---|
| 1 | V6-type heat break for 2.85 or 3 mm filament, M7 and M6 threads | Measure before the sink is made |
| 1 | V6-type nozzle for 2.85 or 3 mm filament, 0.6 mm | Final |
| 1 | Aluminum heat sink, 15 x 25 x 27.5 mm, from the 3D model | Test first |
| 1 | Aluminum heater block, 14 x 19.5 x 11.5 mm, from the 3D model | Test first |
| 1 | Cartridge heater, 6 x 20 mm, 24 V 40 W | Final |
| 1 | Cartridge thermistor, 3 mm, and one M3 x 3 grub screw | Final |
| 1 | Titan-type 3:1 extruder, version for 3.00 mm filament | Buy only if the test below fails |
| 1 | MK8 type drive gear, 5 mm bore, 9 mm outside, for the hand wheel | Final, measure it before printing |
| 1 | 623ZZ bearing with M3 x 12 screw, for the pressure lever | Final |
| 1 each | M5 x 35 hex bolt, M5 washer, M5 lock nut, M3 x 25 screw | Final |
| 1 | Slim NEMA17 motor, 25 mm long or less, and one TMC2209 driver | Buy only if the test below fails |
| 1 | Printed tool front, tool back, extruder bracket, hand wheel and pressure lever: PETG now, ASA later | In the 3D model |

Test first: with its gears open, the YUDX head leaves a 4.0 mm gap at the filament groove (measured in its CAD file). So its own gears may grip 2.85 mm TPU. If they do, the separate extruder and motor are not needed. Hand feeding, distances and the tool front: tpu-feed/README.md.

## Unloading: heat and pull, no cutter to buy
The YUDX gears cannot pull filament back a long way: the author's Klipper settings say that about 5 mm of reverse opens them. So for T0 to T4 the tool parks and stays hot, and you pull the filament out by hand at the rack in one smooth pull. A parked tool leaves the gears behind in the head, so nothing holds its filament. Then cut off the thin tip at an angle.
Only the extra TPU extruder, if fitted, can pull filament back by motor.
From the CAD, the drive gears are about 68 mm above the nozzle tip and the guides beside them are 2.3 mm wide. Not tested on real parts.

## Filament amounts
See /mnt/project-files/filament/filament-weights.md

## Screen holder
Top left of the front, above the door, like the Bambu Lab H3C. It holds a bare 5 inch HDMI touchscreen and tilts up by 0 to 35 degrees. Measure the screen before you print the frames. Guide: screen-holder/README.md.
| Qty | Item |
|---|---|
| 1 | Screen bracket, PETG, 20 g |
| 1 | Back frame, PETG, 27 g |
| 1 | Front frame, PETG, 21 g |
| 4 | Spacer, PETG, 0.4 g each |
| 1 | Hand knob, PETG, 3.5 g |
| 1 | M4 x 40 hex head bolt and nut |
| 4 | M3 x 20 screws and nuts |
| 4 | M3 x 10 screws and nuts |
The rack front wall has four 3.4 mm holes for it, unchanged.

## Extras, only if you want them
Front USB ports and the HEPA and carbon filter. Parts and steps: extras/usb-ports/README.md and extras/hepa-filter/README.md.
Custom upgrades: automatic feeding and automatic calibration, see extras/README.md.
