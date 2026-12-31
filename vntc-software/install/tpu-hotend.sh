#!/bin/bash
# Tells the printer which hotend is on the TPU tool, T5.
#   ./tpu-hotend.sh v6|volcano|x1c [gears] [printer.cfg]
#   v6, volcano  2.85 mm filament, driven by T5's own extruder at the rack.
#                Add "gears" if the YUDX gears in the head drive it instead.
#   x1c          1.75 mm filament, always driven by the YUDX gears
set -euo pipefail
case "${1:-}" in v6|volcano|x1c) h=$1; shift;; *) sed -n '2,6p' "$0"; exit 1;; esac
rack=1; [ $h != x1c ] || rack=0
if [ "${1:-}" = gears ]; then rack=0; shift; fi
f=${1:-$HOME/printer_data/config/printer.cfg}
[ -f "$f" ] || { echo "$f not found"; exit 1; }
if grep -q '^#TPU ' "$f"; then echo "Switch the TPU tool on first: install/enable.sh tpu"; exit 1; fi
for x in tpu_hotend_v6 tpu_hotend_volcano tpu_hotend_x1c tpu_rack_drive; do
  grep -q "^#*\[include vntc/$x\.cfg\]" "$f" || { echo "The line for vntc/$x.cfg is missing in $f"; exit 1; }
done
cp "$f" "$f.before-$h-$(date +%Y%m%d-%H%M%S)"
sed -i -E "s%^#*(\[include vntc/tpu_(hotend_[a-z0-9]+|rack_drive)\.cfg\])%#\1%; s%^#(\[include vntc/tpu_hotend_$h\.cfg\])%\1%" "$f"
[ $rack = 0 ] || sed -i -E 's%^#(\[include vntc/tpu_rack_drive\.cfg\])%\1%' "$f"
echo "T5 has the $h hotend, driven by $([ $rack = 1 ] && echo 'its own extruder at the rack' || echo 'the YUDX gears')."
echo "Next: check the EDIT lines in vntc/tpu_hotend_$h.cfg, above all the temperature sensor type."
echo "Then restart the firmware and redo T5 under Control, Calibrate. Printing stays locked until then."
