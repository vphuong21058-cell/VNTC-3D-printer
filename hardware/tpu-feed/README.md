# Hand feeding 2.85 mm TPU (tool T5, stages 5 and 6)

![Labelled diagram: the path, the support parts and tool T5](tpu-feed-diagram.png)

Full parts list and assembly steps: https://claude.ai/artifact/FzE79rLgrmXLjL7RFCHsgi

## The path, from the rack to the nozzle
| Point | Distance to the nozzle tip |
|---|---|
| Switch in the dryer loading funnel, bay 8 | 673 mm |
| Gears of the extra extruder, if fitted | 561 mm |
| Bottom of the PTFE tube, inside the tool | 73 mm |
| YUDX gears in the head | 68 mm |
All from the 3D model, not measured. The 561 mm is for a 465 mm tube: the rule is tube length + 96.

## The hand wheel (new)
![Before and after](tpu-hand-wheel.png)
- You push the TPU into the front funnel, push the green tab forward and turn the green wheel. A toothed gear moves the filament about 22 mm per turn, so you no longer push short strokes by hand.
- Let go of the tab and the lever falls open, so the wheel does not brake the filament while it prints.
- The bearing and gear sit right at the filament, with the wall closed above and below them.
- One uncut tube, 3 mm bore, now runs from the funnel block down to the extra extruder, about 74 mm. Before, the hole in the passage was 5 mm wide and 14 mm were open above the extruder. Soft filament could fold in both places.
- Without the extra extruder, take one tube from the funnel block all the way to the tool.
- The front dryer passage needs no tube fitting any more. The tube is held at both ends.
- The TPU switch is at the same height as before, so the distances above and the software stay the same. Its slot is now in front of the hole.
- All of it is PETG printed at home. The ABS order does not change.

## One TPU tool front for both drives
tpu_tool_front fits the YUDX gears and the extra extruder. It is also the one in the ABS folder. It has a rib behind the filament only. A rib in front would support the filament better, but a spring closes the gears there whenever their motor loses power, for example in a power cut.
Print it standing up.

## Feed by hand
1. Cut the tip at an angle and straighten the first 10 cm.
2. Push it into the front funnel until it meets the gear. Push the tab forward and turn the wheel.
3. With the extra extruder: after about 5 turns past the switch its gears grab the tip. Let go of the tab and feed on from the screen.
4. Without it: about 28 turns past the switch, until the YUDX gears stop the tip. Turn slowly near the end.

Suggested speeds, estimates: 5 mm/s at most while the tip is cold in the tube, 0.5 mm/s in the last 50 mm and at the hot nozzle.

## To buy
- MK8 type drive gear, 5 mm bore, 9 mm outside, with grub screw. Measure it first: the housing has a 10.2 mm hole, and the groove must line up with the filament.
- 623ZZ bearing (3 x 10 x 4 mm) with an M3 x 12 screw, one M3 x 25 screw, one M5 x 35 hex bolt with washer and lock nut.
- Two more D2F micro switches with wires on, for bays 7 and 8, so 7 in all.

## Checked and not checked
The 3D model shows no collisions, also with the lever open and a full spool beside it. By calculation the tube to the tool bends no tighter than 46 mm at the positions I tried, with 403 mm free between the extruder and the tool's tube holder.
In the YUDX CAD file the rib in the tool sits about 0.2 mm clear of the gears. Nothing has been printed, and nobody has pushed TPU through it. Very soft TPU may slip on the gear. Have someone experienced check the parts.
Older changes: the tube goes 12 mm deeper into the tool, and every loading guide's switch slot opens into the filament hole.
