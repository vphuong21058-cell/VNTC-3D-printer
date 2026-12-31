#!/bin/bash
# Runs the VNTC config in Klipper's offline mode (no printer needed).
# usage: run_klipper_tests.sh KLIPPER_DIR PYTHON DICT
# DICT is klipper.dict from an STM32F446 (Octopus) firmware build.
set -u
K=$1; PY=$2; DICT=$3
HERE=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
run() { # name, frame, calibrated, gcode file, expected ("ok" or an error text)
  [[ $1 =~ ${ONLY:-.} ]] || return 0   # ONLY=regex runs just those tests
  local d=$T/$1; mkdir -p "$d"; cp -r "$HERE/../klipper/." "$d"
  sed -i "s#~/printer_data/config/variables.cfg#$d/variables.cfg#; s#~/printer_data/gcodes#$d#" "$d/vntc/base.cfg"
  case "$4" in
    *_1tool.gcode) "$HERE/../install/tools.sh" 1 "$d/printer.cfg" >/dev/null;;
    stage1.gcode|stage1_bad.gcode|setup*|swap_hand*) ;;
    stage1_2tools.gcode) "$HERE/../install/tools.sh" 2 "$d/printer.cfg" >/dev/null;;
    all.gcode) for u in board2 tool5 filter; do "$HERE/../install/enable.sh" $u "$d/printer.cfg" >/dev/null; done;;
    *) for u in board2 tool5; do "$HERE/../install/enable.sh" $u "$d/printer.cfg" >/dev/null; done;;
  esac
  case "$4" in touch*) "$HERE/../install/enable.sh" touch "$d/printer.cfg" >/dev/null;; esac
  [ "$4" = setup_acc.gcode ] && sed -i 's/^#\(\[include vntc\/accelerometer\)/\1/' "$d/printer.cfg"
  [ "$2" = trident ] && sed -i 's/^\[include vntc\/frame_voron24/#&/; s/^#\(\[include vntc\/frame_trident\)/\1/' "$d/printer.cfg"
  [ "$4" = no_filter.gcode ] && sed -i "s/^\[include vntc\/[a-z_]*dryer/#&/" "$d/printer.cfg"   # and no dryer
  case "$4" in tpu*) "$HERE/../install/enable.sh" tpu "$d/printer.cfg" >/dev/null;; esac
  case "$4" in tpu.gcode) h="v6 gears";; tpu_x1c*) h=x1c;; tpu_volcano*) h=volcano;; *) h=;; esac
  [ -z "$h" ] || "$HERE/../install/tpu-hotend.sh" $h "$d/printer.cfg" >/dev/null
  [ "$4" = all.gcode ] && sed -i -e 's/^\[include vntc\/limits_starter/#&/' -e 's/^#\(\[include vntc\/limits_full\)/\1/' "$d/printer.cfg"
  # offline Klipper never sees a filament switch close, so pretend the bays are full
  [ "$5" != "Bay 2 is empty" ] && sed -i 's/not printer\["filament_switch_sensor bay[^]]*\].filament_detected/false/' "$d/vntc/filament.cfg" "$d/vntc/swap.cfg" "$d/vntc/tpu_feed.cfg"
  case "$4" in station*|touch_station*) sed -i 's/purge_station:         False/purge_station:         True /; s/purge_on_change:       False/purge_on_change:       True /' "$d/vntc/settings.cfg";; esac
  [ "$4" = station_short.gcode ] && sed -i 's/wipe_from_y:           216/wipe_from_y:           240/' "$d/vntc/settings.cfg"
  # offline Klipper never warms up
  sed -i 's/{% if printer\[e\].temperature >= s.temp - 5 %}/{% if True %}/' "$d/vntc/swap.cfg"
  sed -i 's/{% set full = printer.*%}/{% set full = True %}/' "$d/vntc/refill.cfg"
  # and always looks busy
  sed -i 's/ or printer.idle_timeout.printing_time > 3//; s/{% elif printer.idle_timeout.state != "Printing" %}/{% else %}/' "$d/vntc/idle.cfg"
  # a finished first-run setup, except in the setup tests
  case "$4" in setup*) ;; *)
    { echo "[Variables]"; for v in ok_motors ok_switches ok_bed ok_chamber ok_dryer ok_height ok_t0 ok_t1 ok_t2 ok_t3 ok_t4 ok_t5 pid_heater_bed pid_extruder pid_extruder1 pid_extruder2 pid_extruder3 pid_extruder4 pid_extruder5; do echo "$v = 1"; done
      echo "rotation_distance = 10.0"; for t in 1 2 3 4 5; do for a in x y z; do echo "t${t}_offset_$a = 0.0"; done; done; } > "$d/variables.cfg";; esac
  [ "$3" = yes ] && sed -i 's/docks_calibrated:      False/docks_calibrated:      True /' "$d/vntc/settings.cfg"
  # Klipper's offline mode has no I2C replies, so the rack sensor becomes a thermistor here
  sed -i -e 's/^sensor_type: SHT3X.*/sensor_type: Generic 3950\nsensor_pin: aux:PC0/' -e '/^i2c_/d' "$d/vntc/dryer.cfg"
  cat "$HERE/asserts.cfg" >> "$d/printer.cfg"
  "$PY" "$K/klippy/klippy.py" "$d/printer.cfg" -i "$HERE/$4" -o "$d/out" -d "$DICT" -d aux="$DICT" -v -l "$d/log" >"$d/stdout" 2>&1
  local rc=$?
  # drop the copy of the config that Klipper writes to its log
  sed -i '/^===== Config file/,/^=======================/d' "$d/log"
  if [ "$5" = ok ]; then
    if [ $rc -eq 0 ] && ! grep -qE 'TEST FAILED|Error evaluating|Internal error|^!! ' "$d/log" "$d/stdout" && grep -q 'Exiting (print time' "$d/log" && grep -q 'SET_KINEMATIC_POSITION pos=11.500,12.500,13.500' "$d/log" "$d/stdout"; then echo "PASS $1"; else echo "FAIL $1"; grep -hE 'TEST FAILED|Error|error|!!' "$d/log" "$d/stdout" | tail -5; touch "$T/failed"; fi
  else
    if grep -qhF "$5" "$d/log" "$d/stdout"; then echo "PASS $1 (refused as expected)"; else echo "FAIL $1: expected \"$5\""; tail -5 "$d/log"; touch "$T/failed"; fi
  fi
}
run no_filter    v24     yes no_filter.gcode ok &
run touch        v24     yes touch.gcode ok &
run touch_tri    trident yes touch.gcode ok &
run touch_off    v24     yes touch_off.gcode "0.50 mm off its saved height" &
run touch_reach  v24     yes touch_reach.gcode "cannot reach the nozzle switch" &
run touch_station v24    yes touch_station.gcode ok &
run cold_start   v24     yes cold_start.gcode ok &
run camera       v24     yes camera.gcode ok &
run camera_bad   v24     yes camera_bad.gcode "WATCH must be 0, 1 or 2" &
run camera_tri   trident yes camera.gcode ok &
run v24_all      v24     yes all.gcode ok &
run trident_all  trident yes all.gcode ok &
run v24_tpu      v24     yes tpu.gcode ok &
run tpu_rack     v24     yes tpu_rack.gcode ok &
run stage1       v24     yes stage1.gcode ok &
run stage1_tri   trident yes stage1.gcode ok &
run stage1_2     v24     yes stage1_2tools.gcode "TOOL must be -1 to 1" &
run stage1_1     v24     yes stage1_1tool.gcode "TOOL must be -1 to 0" &
run setup_1      v24     no  setup_1tool.gcode ok &
run stage1_five  v24     yes stage1_bad.gcode "TOOL must be -1 to 3" &
run starter      v24     yes starter.gcode ok &
run starter_raw  v24     yes starter_raw.gcode "out of range" &
run station      v24     yes station.gcode ok &
run front        v24     yes front.gcode ok &
run front_print  trident yes front_print.gcode "CUBE starts at Y 20, but the parked tools hang there" &
run station_blob v24     yes station_blob.gcode ok &
run station_tri  trident yes station_blob.gcode "need a bed that stands still" &
run station_offs v24     yes station_offset.gcode "The offset of this tool is too large for the wiper" &
run station_wide v24     yes station_right.gcode "WIDE reaches X 246" &
run station_far  v24     yes station_short.gcode "The chute and wiper need" &
run station_off  v24     yes clean_off.gcode "The chute and wiper are off" &
run setup        v24     no  setup.gcode ok &
run setup_acc    v24     no  setup_acc.gcode ok &
run setup_home   v24     no  setup_home.gcode "Finish the setup first: motor and switch checks" &
run setup_print  v24     no  setup_print.gcode "heater checks, heater tuning, tool docks, nozzle height, extruder, tool offsets" &
run setup_offs   v24     no  setup_offs.gcode "Finish the setup first: tool offsets. See" &
run setup_cold   v24     no  setup_cold.gcode "Do the heater check of heater_bed first" &
run swap_full    v24     yes swap_full.gcode ok &
run resume_empty v24     yes resume_empty.gcode "Finish the filament swap of T0 first" &
run swap_hand    v24     yes swap_hand_stage1.gcode ok &
run swap_active  v24     yes swap_active.gcode "T1 is in use" &
run swap_busy    v24     yes swap_busy.gcode "T0 is being swapped" &
run refill       v24     yes refill.gcode ok &
run refill_none  v24     yes refill_none.gcode ok &
run paused_load  v24     yes paused_load.gcode "During a print, use Swap filament" &
run idle         v24     yes idle.gcode ok &
run power        v24     yes power.gcode ok &
run load_twice   v24     yes load_twice.gcode "T1 is being loaded" &
run load_hand    v24     yes feed.gcode ok &
run save_height  v24     yes save.gcode "z_offset: -3.000" &
run harness_self v24     yes wrong.gcode "TEST FAILED" &
run tpu_hand     v24     yes tpu_hand.gcode ok &
run tpu_cold     v24     yes tpu_hand_cold.gcode "The tip is close to the nozzle" &
run tpu_back     v24     yes tpu_x1c_back.gcode "The gears on the head open when they turn back" &
run tpu_partial  v24     yes tpu_hand_load.gcode "already 40 mm into the tube" &
run tpu_x1c      v24     yes tpu_x1c.gcode ok &
run tpu_volcano  v24     yes tpu_volcano.gcode ok &
run tpu_swapped  v24     yes tpu_x1c_swapped.gcode "Finish the setup first: heater checks, heater tuning, nozzle height, tool offsets" &
run no_tpu       v24     yes no_tpu.gcode "TOOL must be -1 to 4" &
run uncalibrated v24     no  uncalibrated.gcode "Tool change blocked" &
run unhomed      v24     yes unhomed.gcode "Home the printer before changing tools" &
run probe_tool   v24     yes probe_with_tool.gcode "Park the tool first" &
run mesh_tool    v24     yes mesh_with_tool.gcode "Park the tool first" &
run uncal_home   v24     no  home_with_tool.gcode "Take the tool off by hand" &
wait
echo "logs: $T"; [ ! -e "$T/failed" ]
