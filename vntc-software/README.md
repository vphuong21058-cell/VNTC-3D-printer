# VNTC I software

Klipper config and touchscreen for VNTC I: a 250 mm Voron with the YUDX tool changer, a heated chamber, an 8-bay spool rack with a 2-bay dryer, and automatic bed leveling. An air filter can be added later.

**Not yet run on a real printer.** The config passes Klipper's own offline mode, and the screen passes against a simulated Moonraker. Pins, dock positions and heater limits must be checked on your machine.

| Folder | What it is |
|---|---|
| `klipper/` | `printer.cfg` and the `vntc/` files it includes |
| `touch/` | The touchscreen, one web page |
| `install/` | Installer, nginx site, screen service |
| `tests/` | Offline tests for the config |

## What it assumes

- Voron 2.4, 250 mm. For a Trident, swap the two frame lines in `printer.cfg`.
- **Stage 1, the default:** one BTT Octopus v1.1 (STM32F446), four 1.75 mm tools (T0 to T3), no chamber heater, filter, dryer or bay switches. Different board: change `vntc/pins.cfg`.
- **Later:** see "Upgrades". Nothing from stage 1 is thrown away.
- A Raspberry Pi (a Zero 2 W is enough without a camera) or an old Linux computer, with Klipper, Moonraker and Mainsail (for example MainsailOS). If your printer runs RepRapFirmware on a Duet board, it must move to Klipper first.

## Four tools on one board

Four tools fill the Octopus: all 4 heater outputs, all 5 thermistor inputs (4 tools and the bed) and all 6 fan outputs (part fan, hotend fan and 4 dock fans). One motor socket stays free. A fan for the electronics must be wired straight to 24 V, because no switched output is left.

At most 3 hotends heat from cold at once on the 350 W supply; the fourth waits until one is nearly warm.

The setup asks for every fitted tool before the first print. A tool that is set up but not plugged in stops the printer, because its temperature sensor is missing. So tell the printer how many tools are fitted:

| Command | Tools |
|---|---|
| `install/tools.sh 1` | T0 only, for testing the first hotend |
| `install/tools.sh 2` | T0 and T1 |
| `install/tools.sh 4` | T0 to T3, the default |

It saves a copy of `printer.cfg` first and keeps your heater tuning. Restart the firmware afterwards.

**Check the thermistor type before heating anything.** `sensor_type` in the tool files is a guess until the seller of your hotend confirms it. A wrong type shows a wrong temperature, and the hotend can overheat.

## Upgrades

Fit the parts, then run one line on the printer's computer, from this folder. It keeps your settings and saves a copy of `printer.cfg` first.

| Command | Adds | Board |
|---|---|---|
| `install/enable.sh board2` | Chamber heater, dryer, 8-bay rack | Second Octopus v1.1 |
| `install/enable.sh tool5` | Tool 5 | Second, after `board2` |
| `install/enable.sh tpu` | TPU tool, experimental | Second, after tool 5 |
| `install/enable.sh touch` | Nozzle touch, a small switch beside the bed | Main |
| `install/enable.sh filter` | Extra: air filter with its flap | Second, after `board2` |

### Extras

Both can be added at any time and neither is needed to print. The parts and steps are in the project files, under `hardware/extras`.

- **HEPA and carbon filter:** needs the second board. Fan on FAN1, flap servo signal on PB6. When it is fitted, open **Settings > Extras** on the screen and switch it on, or run `install/enable.sh filter`. The screen keeps a copy of `printer.cfg` and restarts the printer. The same switch turns it off again.
- **USB ports at the front:** two extension cables to the computer. There is nothing to switch on. The computer needs three USB ports for the normal build and five with this extra.

**Without the air filter** fumes and fine dust stay in the room. Air the room when you print ABS or ASA, or add the filter first. The chamber has no air outlet either, so open the doors for PLA. The screen reminds you of both when a print starts.

The touchscreen shows only what is fitted. Without the chamber heater, chamber commands in a print file are ignored.

## Try it without a printer

On a Debian PC with the Xfce desktop, run `bash START.sh`. The page then shows a pretend printer until a real board answers.

## Install

1. Build the firmware with `install/make-firmware.sh` and flash each board from an SD card. Settings used: STM32F446, 32 KiB bootloader, 12 MHz crystal, USB on PA11/PA12.
2. Copy this folder to the Pi and run `install/install.sh`. Add `--screen` for a touch display on a Pi, or `--pc` for a Debian PC.
3. In `printer.cfg`, fill in the board address (`ls /dev/serial/by-id/*`).
4. Search the `vntc/` files for `EDIT` and go through each one.
5. Open `http://<printer>.local:8090`.

## A small touchscreen on the PC

A 5 inch screen with 800 × 480 pixels works. Connect HDMI for the picture and USB for touch. Debian needs no driver if the seller says that touch works as a normal USB touchscreen (HID).

- **One screen:** nothing to set. If the picture is stretched or cut off, choose 800x480 under Settings, Display in Xfce.
- **Two screens:** the page opens on the smaller one, and touch follows it. To choose the other one, write its name (run `xrandr` to see it) into the file `~/.config/vntc-screen` and log in again.
- **Typing an address:** a keyboard appears when you tap the field. The mouse pointer is hidden until you move a mouse.
- **Emergency stop** is the red sign at the top right of every page. It asks once, then stops everything.

## Printing from a USB stick

Plug the stick into the computer, or into the front ports if you added them. On the screen open **Print files**, then **USB stick**, tap a file, and choose **Copy and print** or **Copy only**. Files are always copied to the computer first, so the stick isn't needed while the print runs.

- The stick may be FAT32, exFAT, NTFS or ext4. Files ending in `.gcode`, `.g` or `.gco` are shown, also in folders.
- The stick is opened read-only. Pull it out at any time, except while a file is being copied.
- On this computer a stick no longer opens on the desktop. Its files are in `~/printer_data/gcodes/USB/1`, so you can start an update from there too: `bash ~/printer_data/gcodes/USB/1/vntc-software/START.sh`.

## Camera

Any USB camera that sends MJPEG works; 1080p with a manual lens is best. Plug it straight into the computer, then run once: `bash install/camera.sh`. On the screen, open **Camera** on the home page, tap the picture to enlarge it, turn the lens until the bed is sharp, and lock the lens.

**Failed prints.** The computer looks at a picture every 10 seconds or more and pauses the print when it sees loose or tangled filament for a while (**Settings > Camera**: Pause, Warn me, or Don't watch). It uses the free model of [Obico](https://github.com/TheSpaghettiDetective/obico-server) on this computer, so there is no account, no fee, and no picture leaves the house. It needs about 0.7 GB of memory while printing, runs only when the printer has nothing to do, and takes at most a fifth of one processor core. The first 30 looks of a print are only for getting used to it. It can miss failures and it can be wrong, so it does not replace looking at the printer, and it is no fire alarm.

**Timelapse.** One full HD picture for each layer, made into a video after the print. **Smooth** moves the head aside for every picture: about 1 to 2 seconds a layer, and it can leave small marks on the print. Videos are under **Print files > Timelapse**, or in `~/printer_data/gcodes/Timelapse`. If the slicer line above is missing, a picture is taken every 30 seconds instead.

Other size or speed: write `size=1280x720` or `fps=10` into `~/.config/vntc-camera.conf` and restart the computer.

## First start

The touchscreen leads you through it: Control, Calibrate. The printer refuses to home, change tools or print until the required steps are done. You can stop partway and continue later. A tool added later needs only its own steps.

| Step | Needed to print | How |
|---|---|---|
| 1. Safety checks | Yes | Each motor, each switch, then each heater to 40 °C |
| 2. Belts | Recommended | Pluck and read a phone app |
| 3. Heater tuning | Yes | Automatic |
| 4. Tool docks | Yes | Jog the head onto each tool and save |
| 5. Nozzle height | Yes | Sheet of paper, for each tool |
| 6. Bed leveling | Runs by itself | Before every print |
| 7. Extruder | Yes | Push 100 mm, measure |
| 8. Tool offsets | Yes, with 2 or more tools | Printed combs |
| 9. Pressure | Recommended | Printed lines |
| 10. Vibration | Recommended | Printed tower and a ruler, or an optional ADXL345 (`accelerometer.cfg`) |

**Safety hardware first.** The bed needs its thermal fuse. The chamber and dryer heaters, once fitted, each need their own thermal fuse and manual-reset thermostat in the supply wire. Test that each opens the circuit. For the first tool change, set `docking_speed` and `travel_speed` to 10 in `settings.cfg`.

Results are saved in `variables.cfg` and win over the numbers in `tools.cfg`. Experts can switch the checks off with `setup_required: False`.

## Temperature limits: start low, raise later

This applies once the second board is on. The config ships with starter limits for PETG printed parts: chamber 45 °C, dryer 50 °C, and a shutdown at 65 °C at either heater outlet. For the dryer that is too cool to dry PETG, TPU, ABS or nylon properly. These are design estimates, so check the parts after the first hours.

To raise them to 65 °C and 70 °C:

1. Print every hot-zone part in ASA or ABS. The hardware parts list marks which ones.
2. Fit all of them. One PETG part left in the hot zone is enough to fail. Change the thermostats from 70 °C to 90 °C and the thermal fuses from 84 °C to 110 °C.
3. In `printer.cfg`, put a `#` before the `limits_starter_petg.cfg` line and remove it from the `limits_full_abs.cfg` line. Do the same with the two `_dryer.cfg` limit lines. Restart the firmware.
4. Heat the chamber to 50 °C, then 60 °C, and check the parts each time.

## Nozzle height

The YUDX bed switch sits under the fan duct, above the tip of a mounted nozzle. So the printer probes **without** a tool, and Klipper's normal `PROBE_CALIBRATE` can't be used. Homing parks the tool by itself, and probing with a tool mounted is refused.

With the shipped `z_offset: -6`, the first nozzle stops higher above the bed than the screen says. That is on purpose. Expect to go about 3 mm below zero. If the nozzle gets close to the bed long before that, stop and make `z_offset` more negative.

## Nozzle touch

With this on, a print starts like this: the bed is mapped with **no tool**, then the first tool is picked up and purged, and its nozzle presses a small switch beside the bed three times. That corrects the height of all tools for this print. It is off until the switch is fitted; until then every print uses the paper heights.

The bed itself can't feel the nozzle, and the switch in the head sits above the nozzle tip, so one extra switch is needed. The fourth limit switch on the parts list is left over and fits.

1. Print the holder and fit the switch at the back right, beside the bed plate. The drawings and steps are in the project files, under `hardware/nozzle-switch`. The bed plate must already sit 9 mm to the left.
2. Wire it to **PG10** (STOP on the main board), contacts **C and NO**. A spring keeps the switch pressed, and the nozzle lets it go, so a loose wire stops the print.
3. Set `variable_x`, `variable_y` and `variable_z` in `nozzle_touch.cfg` to the middle and height of the pin. The numbers in the file, X 250, Y 225 and Z 1, come from the drawing.
4. Switch it on in **Settings > Extras**, or run `install/enable.sh touch`. Keep a hand on the power switch during the first touch.
5. Set all nozzle heights with paper, clean the nozzles, then tap **Save the nozzle touch** under Control, Calibrate, Nozzle height (or run `TOUCH_SAVE`). If you print with a warm chamber, run `TOUCH_SAVE BED=75 CHAMBER=45` with your own temperatures instead, because the holder grows a little with heat.

The nozzle goes at most 0.5 mm below its saved touch. The print stops if the switch does not click, is already open, the three touches differ by more than 0.02 mm, or the height is more than 0.5 mm off. With leveling before each print switched off, the touch is skipped, because the switch stands at the edge. After a new paper height, save the touch again.

## Poop chute and wiper

Off by default. The station stands on the right, beside the bed, and the bed plate sits 9 mm further left to make room. The nozzle works on one line, X 250: steel flap at Y 88 to 154, open chute at Y 165, fork at Y 176 to 179, wiper at Y 179 to 209. It needs a bed that stands still, so it is for the Voron 2.4 only.

1. With the motors off and the bed clear, push the head to the right by hand. The nozzle must reach X 250 and pass the right edge of the bed plate (X 243.5) without touching anything.
2. Set the slicer's printable area to X 0 to 240.
3. Set `purge_station: True` in `settings.cfg`. Mount a hot tool and run `CLEAN_NOZZLE` with a hand on the power switch.

The printer then purges and wipes before every print. `purge_on_change: True` also purges at each tool change. It never wipes during a print, because the wipe goes down to the bed and could hit the part. If the head can't reach, the print is refused before anything heats.

**How it purges.** Nothing at the station moves; it works like Bambu's purge wiper. With a clear bed (before a print, and with `CLEAN_NOZZLE`) the filament grows into one blob on a springy steel flap and cools for 4 seconds. The head then drags it against a fixed fork, shakes it off into the chute, and wipes the nozzle. At a tool change something may stand on the bed, so the head stays up and the filament falls straight into the open part of the chute. If blobs stick, raise `blob_cool_time` or `shakes` in `settings.cfg`.

## The TPU tool (experimental)

T5 has not been built, so every number in the `tpu` files is a starting value. Three hotends fit:

| Command | Filament | Driven by |
|---|---|---|
| `install/tpu-hotend.sh v6` (the default) | 2.85 mm | Its own extruder |
| `install/tpu-hotend.sh volcano` | 2.85 mm | Its own extruder |
| `install/tpu-hotend.sh x1c` | 1.75 mm | The YUDX gears |

To swap: unload T5, let it cool, switch the printer off, and change the hotend. Then switch on, run the command, and check the `EDIT` lines in `tpu_hotend_<name>.cfg`. A wrong temperature sensor type makes the nozzle hotter than shown. Restart the firmware. The printer forgets T5's old heater check, heater tuning, nozzle height, offsets and pressure value, and refuses to print until you redo the required ones under Control, Calibrate. Your slicer needs the new nozzle size and filament diameter too.

There are two ways to drive 2.85 mm filament. Add `gears` to the command for the second one:

- **Its own extruder at the rack** (`tpu_rack_drive.cfg` on, the default). The YUDX gears open before T5 is picked up and stay open, and the shared motor rests while T5 is on. Only magnets then hold the tool, so speed and acceleration are limited (60 mm/s and 1000 mm/s2 to start with), whatever the slicer asks. A spring closes the gears, so the shared motor stays on and holds them open while T5 is mounted. If it loses power, a print pauses and the rack extruder stops until the gears have been opened again. Before the first T5 print, check two things on the real printer:
  1. With T5 mounted and the motor holding, the filament still slides freely through the head. If it doesn't, the motor is too weak against the spring.
  2. After an hour of holding in a warm chamber, the shared motor is not too hot. If it is, set a lower `hold_current` for `[tmc2209 extruder]` in `tools.cfg`, then repeat check 1.
- **The YUDX gears** (`install/tpu-hotend.sh v6 gears`). No extra motor is needed. Nobody has tested whether the gears grip 2.85 mm, so try this first with a short piece of filament, before you buy the extruder. Loading is by hand.

### Feeding T5 by hand

This is for T5 with its own extruder at the rack. On the Filament page, tap the TPU spool, then **Feed by hand**. T5 stays cold in its dock until the last step.

1. Put the filament into the funnel, tap **Turn until it grips**, and push gently. Tap **It grips** when the extruder pulls. It stops by itself after 150 mm if you don't.
2. Tap **Feed to T5**. It runs at 5 mm/s and stops by itself 50 mm before the nozzle. **Stop** works within about a second.
3. Tap **Heat and pick up T5**, then push in steps until TPU comes out. This part runs at 0.5 mm/s. Tap **Done, park T5**.

**Push** and **Pull** move 1, 5 or 20 mm at any time, except while printing. **Take it out** brings the filament back out of a cold tube; once it is in the nozzle, use **Unload**.

The position on the screen is counted, not measured, and soft filament can slip. The distances are in `tpu_rack_drive.cfg`, from the 3D model: 561 mm from the extruder to the nozzle, which is your cut tube plus 96 mm. Measure yours before the first use. Also check with one 5 mm push that the motor turns the right way; if not, add or remove the `!` in `dir_pin`.

## Loading and unloading by hand

There are no feeder motors. The screen guides you, much like on Bambu's P3C. On the Filament page, tap a spool:

- **Load:** the printer picks the tool up and heats it. Cut the filament tip at an angle, straighten the last 10 cm, and push it into the bay until you feel the gears pull it. Tap **The gears pull it**. If nothing comes out of the nozzle, tap **Push 20 mm more**.
- **Unload:** the tool warms up in its dock, where its filament is free. When the screen says so, pull the filament out at the bay in one steady pull, then tap **Done**. With the bay switches the screen moves on by itself. Cut off the thin tip before you use that spool again. The motor on the head cannot do this: the YUDX gears open when they turn back about 5 mm.
- **Unload several:** choose the tools first. They warm up one after the other, and the screen tells you which filament to pull.

If a spool runs out during a print, the print pauses and the tool goes to its dock and stays warm. Pull the rest out when the screen says so, push the new filament in until it stops, tap **Done**, then **Resume**. To change the filament of the tool that is printing, pause the print and tap **Swap filament**: the same steps follow.

## Changing filament during a print

On the Filament page, tap the spool of a tool that is in its dock, then **Swap filament**. The other tool goes on printing. The nozzle warms up, you pull the old filament out, push the new one in until it stops, and tap Done. With the bay switches of the 8-bay rack the screen moves on by itself once the old filament is out. The new color is purged when that tool is used next: into the chute, or at the front if there is no chute (the print then pauses so that you can take it away). The tool that is printing is locked, on the screen and in the printer (`SWAP_START` refuses it). If the print needs the tool being swapped, it pauses until you finish and tap Resume.

**Auto refill** (needs the bay switches of the 8-bay rack): when a spool runs out, another tool that holds the same material and color takes over for the rest of the print. Its nozzle must be the same size. The end of the old filament stays in the empty tool. Tap its spool, then **Swap filament**, to take it out and put a new spool in while the print goes on.

## Chamber and dryer heat

By estimate the 150 W chamber heater needs about 15 minutes to reach 45 C and 40 minutes to reach 65 C, with a hot bed in a 28 C room. A print waits for it. The chamber and the dryer never start from cold in the same minute, because cold heaters draw more current: the second one follows a minute later.

## Idle and sleep

After 10 minutes without use the tools, bed and chamber cool down and the light dims (idle). After 30 minutes the motors and the screen go off too (sleep); the printer homes again before it next moves. Neither starts during a print, a pause, a swap or a calibration, and a running dryer or filter finishes before sleep. Set the times under Settings, or with `POWER_TIMES IDLE=10 SLEEP=30` (0 = never).

## Belts

Control, Calibrate, Belts on the screen moves the head so that 150 mm of belt is free, then compares the tone of each belt with the Voron target (110 Hz for the front belts, 140 Hz for the lift belts). A free phone app measures the tone. The first time, check the 150 mm with a ruler and tap Save. The "lift belts" part is for the Voron 2.4 only.

## The parked tools at the front

The docks are at the front, and the head pushes toward the front (Y-) to reach them. The dock position Y -13 comes from the YUDX author's own tool files. Parked tools hang along the whole front, so with a tool on, the head stays at Y 25 or more. It goes further forward only in a straight line at the tool's own, empty dock. Old filament is dropped there, in front of the prints.

By the author's CAD files a mounted tool touches the parked ones at Y 19.8. To check yours: motors off, all tools but one parked, that one on the head. Slide the head sideways by hand along the parked tools, a little closer each time, and note the last Y without contact. If it is more than 20, add 5 mm, enter that as `front_clear_y` in `settings.cfg`, and set `dock_clearance` to the same number plus 13.

**The back end is an estimate too.** The frame file says that the nozzle is at Y 237 when the Y switch clicks. Measure it from the front edge of the bed plate and correct `position_endstop` and `position_max` of `[stepper_y]`.

Before the first tool change, check by hand that the head really reaches Y -14 (`position_min` of `[stepper_y]` in the frame file). When you jog by hand near the front, move straight back first, then sideways.

In the slicer, set the printable area to `0x30, 240x30, 240x235, 0x235`. A print that starts further forward is refused before anything heats, if "Label objects" is on.

## Slicer (OrcaSlicer)

Machine start:

```
PRINT_START BED=[bed_temperature_initial_layer_single] TEMP=[nozzle_temperature_initial_layer] TOOL=[initial_tool] CHAMBER=[chamber_temperature]
```

After layer change (for the layer count and the timelapse):

```
VNTC_LAYER N={layer_num + 1} ALL=[total_layer_count]
```

Machine end: `PRINT_END`. Tool change: `T[next_extruder]`. Turn on "Label objects" so leveling probes only the printed area. Check the first exported file by eye: these names come from Orca's placeholders and can differ between versions.

## Useful commands

| Command | Does |
|---|---|
| `T0` … `T4`, `PARK_TOOL` | Change or park a tool |
| `BED_LEVEL` | Home, level the frame, map the bed |
| `M141 S45`, `CHAMBER_OFF` | Chamber heat |
| `AIR_MODE MODE=HEAT\|COOL\|FILTER\|OFF` | Air and filter, with the filter fitted |
| `DRY_START TEMP=45 HOURS=6`, `DRY_STOP` | Dry bays 7 and 8 |
| `CLEAN_NOZZLE` | Purge and wipe, once the chute is switched on |
| `LOAD_FILAMENT TOOL=1 TEMP=220`, `UNLOAD_FILAMENT …` | Filament |

## Tests

`tests/run_klipper_tests.sh KLIPPER_DIR PYTHON KLIPPER_DICT` runs both frames, stage 1 and the upgrades, the TPU option and the refusals (uncalibrated docks, not homed, probing with a tool mounted). The rack's humidity sensor is swapped for a thermistor there, because offline Klipper has no I2C.

## Credits and licence

GPL-3.0. The failure model is downloaded from Obico and is AGPL-3.0. VNTC I is based on the [YUDX tool changer](https://github.com/dumplinglab/YUDX-tool-changer) and its Klipper example by dumplinglab, and on the Voron Design Octopus configs. The touchscreen grew out of the owner's Kobra X Touch panel.
