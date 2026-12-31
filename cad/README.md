# VNTC I in Autodesk Fusion

VNTC-I.step is the whole machine, 337 parts in 19 named groups, in mm, from the 3D model as saved on 31 December 2026 (version 1798680029-ec82). It is the M version, hand loading.

## Make the F3D file
1. In Fusion: File > Open > Open from my computer, and pick VNTC-I.step.
2. File > Export, type "Autodesk Fusion Archive Files (*.f3d)".

A STEP has no sketches or timeline. To change a part, use direct edits such as Press Pull.

## Exact and simplified parts
Every part that only stands in for a real one has "(simplified)" in its name.

- Exact, as drawn for making: the printed parts of this project, the sheets and panels for the rack, dryer, lid and chamber, the slim head covers 401 to 404, the tool parts 410 and 411, the docks.
- Simplified: the Voron base, bed, gantry, frame bars, doors and left side panel, bought parts such as motors, fans, heaters, supply, screen, camera, hotends, screws and spools.
- Not drawn: the metal plates, gears, motors and fans inside the head, the Voron's own printed parts, belts, tubes, wires, boards, the breakout board and the optional HEPA filter.
- The gantry is placed as in the machine simulation so that the exact head fits it. Its real position is not measured. How the dock rail is fixed to it is not known.

Nothing has been built or measured. Someone qualified should check the design before parts are made from it.

YUDX parts and changes to them: GPL-3.0, github.com/dumplinglab/YUDX-tool-changer.

source/build_step.py makes the STEP again from a 3D Builds export (STEP, its box list and the project files).
