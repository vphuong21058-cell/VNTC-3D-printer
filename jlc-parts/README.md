# YUDX+ stage 1 parts to have made

These are for the tool changer head. You need one set, whether you build 2, 4 or 6 tools.

Prices seen 26 December 2026. 1 USD = 26,744 VND. "Live" was read on the site. "Estimate" was not quoted for these files.

## 1. Aluminum plates, 7 pieces: JLCCNC monthly offer
Page: https://jlccnc.com/events/monthly-cnc-prototyping-subsidy
Price: $2 to $7 each (live), so $14 to $49 for all 7. The limit is 10 pieces a month, one account per person.
Settings: the offer fixes them. Aluminum 6061, bead blasted and anodized, ISO 2768-m.

| File | Qty | Threads |
|---|---|---|
| 301_gear_plate | 2 | None at JLC. The 2.5 mm hole needs an M3 thread, and the plate is too thin for JLC's thread check. Tap both plates by hand. |
| 302_gear_plate_mirror | 2 | None |
| 303_base_plate | 1 | M3 in all eight 2.5 mm holes. Confirm them on the site |
| 304_front_plate_left_flat_back | 1 | None |
| 305_front_plate_right_flat_back | 1 | None |

- Do not upload the files from the YUDX "CNC Parts" folder for 301 and 302. They have modeled threads, which the offer refuses.
- Front plates: the original has pockets on both sides, which the offer refuses. I filled the back pockets. This adds 2.5 g per plate. In the YUDX extruder model the filled plates touch nothing new. Not tested on a real part.
- The gap behind the front plates is only about 0.4 mm. The back must be flat. Turn the mechanism by hand before you close the extruder, and check that nothing rubs.
- JLC checks each part by hand and can still cancel an offer order. A normal CNC order costs more: its 10 mm sample cube alone is $12.44 (live).
- The offer's tolerance is looser than a bearing seat needs. Test the 7 mm and 6 mm bearing holes when the plates arrive. If a hole is tight, sand it lightly. If it is loose, fix the bearing with bearing retaining glue.

## 2. Steel rack and two small gears: wire cut
- 601 rack: 1 piece, 2.5 mm thick, stainless 304 or 45# steel. Tolerance +/-0.05 mm on the teeth.
- 206 gear: 2 pieces, module 0.5, 10 teeth, 5 mm long, 3 mm D-shaped hole. A ready-made 10-tooth, 0.5 module motor gear with a 3 mm hole also works, glued to a round shaft, as the YUDX parts list allows.
- JLCCNC cuts these but quotes them by hand, so there is no price yet. Ask a local "cat day EDM" shop for the same quote and take the cheaper one.
- Do not have the rack printed in nylon or laser cut. The spring load is too high for nylon teeth this small, by my estimate, and the gaps between teeth are narrower than JLC's laser limit for this thickness.

## 3. Nylon gears, 4 pieces: JLC3DP
Page: https://jlc3dp.com/3d-printing-quote
Technology SLS, material 3201PA-F, no extra finish. About $1.05 each, $4.20 for 4. That is the live price of JLC's 1 cm3 sample. These gears are 1.5 and 2.8 cm3, and I expect the same minimum price.
JLC may warn about thin teeth. YUDX designed these gears for this process.

## 4. ABS parts: not in this package
All ABS parts for the 4-tool stage 1 are in filament/order-in-ABS-stage-1.zip. Order them from that zip only, at a local shop. JLC's lowest ABS price is $3.16 for each part (live), and a Vietnamese shop starts at 1,000 VND per gram.
Print part 410 lying down. One builder got bad results printing it upright.

## Shipping
JLC to Vietnam: UPS $9.39 up to 0.3 kg (live), 4 to 5 working days. Ask JLC support to send the aluminum, steel and nylon in one parcel. Import tax is extra.

These files come from YUDX by dumplinglab, or are changed from it, and keep its license.
