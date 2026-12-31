#!/bin/bash
# Shares the USB camera on this computer. The page and the watcher take their pictures from here.
# The camera makes the JPEG pictures itself, so this costs the computer almost nothing.
set -u
size=1920x1080; fps=15; device=
[ -r "$HOME/.config/vntc-camera.conf" ] && . "$HOME/.config/vntc-camera.conf"   # device=, size=, fps= if you want others
for d in ${device:-/dev/v4l/by-id/*-index0}; do
  if [ -e "$d" ] && v4l2-ctl -d "$d" --list-formats 2>/dev/null | grep -q MJPG; then
    exec ustreamer --device "$d" --format MJPEG --encoder HW --resolution "$size" --desired-fps "$fps" --persistent --host 127.0.0.1 --port 8080
  fi
done
echo "No USB camera with MJPEG found"; exit 1
