#!/bin/bash
# Switches on an upgrade in printer.cfg.   ./enable.sh board2|tool5|tpu|filter|touch [printer.cfg]
#   board2  second Octopus: chamber heater, dryer and 8-bay rack
#   tool5   tool 5 (needs board2)
#   tpu     TPU tool, experimental (needs tool5)
#   filter  air filter fan and flap (needs board2)
#   touch   nozzle touch switch beside the bed
set -euo pipefail
f=${2:-$HOME/printer_data/config/printer.cfg}
# tools4 is only for a printer.cfg made before 2026-12-29; newer ones start with four tools
case "${1:-}" in tools4|board2|tool5|tpu|filter|touch) tag="#${1^^}";; *) sed -n '2,7p' "$0"; exit 1;; esac
[ -f "$f" ] || { echo "$f not found"; exit 1; }
grep -q "^$tag " "$f" || { echo "$1 is already on, or its lines are missing."; exit 1; }
if [ "$1" = tool5 ] && grep -qE '^#(TOOLS4|BOARD2) ' "$f"; then echo "Switch on board2 first (and tools4, if this printer.cfg still lists it)."; exit 1; fi
if [ "$1" = filter ] && grep -q '^#BOARD2 ' "$f"; then echo "Switch on board2 first."; exit 1; fi
if [ "$1" = tpu ] && grep -q '^#TOOL5 ' "$f"; then echo "Switch on tool5 first."; exit 1; fi
cp "$f" "$f.before-$1-$(date +%Y%m%d-%H%M%S)"
sed -i "s/^$tag //" "$f"
echo "$1 is on. Fill in the lines marked EDIT, then restart the firmware."
