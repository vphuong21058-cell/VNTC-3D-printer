#!/bin/bash
# Run once, when the USB camera is plugged in:   bash install/camera.sh
# Installs the camera picture, the timelapse and the failed print watcher. Everything runs on this
# computer: no account, and no picture leaves the house. Needs the internet once, about 400 MB.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ "$(id -u)" != 0 ] || { echo "Run this without sudo."; exit 1; }
[ -d "$HOME/printer_data/config" ] || { echo "Install Klipper and Moonraker first (README)."; exit 1; }
[ "$(uname -m)" = x86_64 ] || [ "$(uname -m)" = aarch64 ] || { echo "This needs a 64-bit system."; exit 1; }
dir="$HOME/vntc-camera"
sudo apt-get update
sudo apt-get install -y ustreamer v4l-utils ffmpeg python3-venv curl
mkdir -p "$dir" "$HOME/printer_data/gcodes/Timelapse"
install -m 755 "$here/vntc-camera.sh" "$here/vntc-watch.py" "$dir/"
[ -x "$dir/env/bin/python" ] || python3 -m venv "$dir/env"
"$dir/env/bin/pip" install -q "websockets>=13" numpy pillow onnxruntime

# The failure model of Obico (The Spaghetti Detective), AGPL-3.0
sum=0a6ebd8e30dbf6a450c50f9c0a5406f04ba7eb1c99fd5996e888c78bb383b9aa
if ! echo "$sum  $dir/model.onnx" | sha256sum -c --status 2>/dev/null; then
  curl -fL -o "$dir/model.part" https://github.com/TheSpaghettiDetective/obico-server/releases/download/ml-models-2026-11-23/model-weights-5a6b1be1fa.onnx
  echo "$sum  $dir/model.part" | sha256sum -c --status || { rm -f "$dir/model.part"; echo "The download is damaged. Run this again."; exit 1; }
  mv "$dir/model.part" "$dir/model.onnx"
fi

units=vntc-watch
sudo usermod -aG video "$USER"
if systemctl is-active -q crowsnest 2>/dev/null; then echo "Crowsnest already shares a camera. Using that."; else units="$units vntc-camera"; fi
for u in $units; do
  sed "s|@USER@|$USER|; s|@DIR@|$dir|g" "$here/$u.service" | sudo tee "/etc/systemd/system/$u.service" >/dev/null
done
sudo systemctl daemon-reload
for u in $units; do sudo systemctl enable "$u"; sudo systemctl restart "$u"; done
echo "Timing one look at a picture on this computer:"
"$dir/env/bin/python" "$dir/vntc-watch.py" --test
echo "Done. Open Camera on the screen, turn the lens until the bed is sharp, then lock it."
