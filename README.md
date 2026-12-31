# VNTC I

A 250 mm Voron 2.4 with the YUDX tool changer, up to six tools, a heated chamber and a top rack that stores and dries filament.

**This is a design. It has not been built, printed or measured yet.** Someone qualified should check it, above all the mains wiring and the heaters, before parts are made from it.

![VNTC I](cad/VNTC-I.png)

| Folder | What it holds |
|---|---|
| `cad/` | The whole machine as one STEP file, for Fusion and other CAD |
| `filament/` | Printed parts sorted by material and build stage, one 3MF with all non-ABS parts, weights |
| `hardware/` | Docks, slim head, rack, dryer, screen holder, wiring, breakout board, TPU feed, optional extras |
| `jlc-parts/` | Metal and nylon parts to have made |
| `voron-printed-parts/` | Voron 2.4 printed parts for this size |
| `vntc-software/` | Klipper config, touchscreen, installer and tests |
| `simulation/` | Moving 3D simulation and the build and calibration video |
| `shopping/` | Parts list with prices |
| `logo/` | Logo files |

Start with `hardware/stages-and-panels.md` and `hardware/upgrade-parts.md`. Folders whose names begin with `old-` hold earlier versions. Some scripts contain fixed paths from the computer they were written on, so edit those before running them. Some guides link to private claude.ai pages.

## Credits and licenses

This project is licensed under GPL-3.0, see `LICENSE`. It builds on:

- [YUDX tool changer](https://github.com/dumplinglab/YUDX-tool-changer) by dumplinglab, GPL-3.0. Files named `yudx_*` are its parts, some of them changed for this printer. The README files beside them say what was changed.
- [Voron 2.4](https://github.com/VoronDesign/Voron-2) by VoronDesign, GPL-3.0. Files named `voron_*` are its parts.
- [three.js](https://github.com/mrdoob/three.js), MIT, in `simulation/video/source/lib/`.
- [Saira](https://github.com/Omnibus-Type/Saira) font, SIL Open Font License 1.1, in `simulation/video/source/lib/`.
