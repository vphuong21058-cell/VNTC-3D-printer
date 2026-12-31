#!/bin/bash
# Installs VNTC I on a Raspberry Pi or a Debian computer that already runs Klipper, Moonraker and nginx
# (MainsailOS, or a KIAUH install with Mainsail).
#   ./install.sh            config and touchscreen page
#   ./install.sh --screen   also show the page on a display plugged into the Pi
#   ./install.sh --pc       for a Debian PC with the Xfce desktop: shows the page on its
#                           monitor, logs in by itself, and never sleeps
#   add --no-printer        page only, with a pretend printer; Klipper isn't needed yet
# It never overwrites your files: printer.cfg is backed up, and an existing vntc
# folder is left alone (the new one is put beside it as vntc.new).
set -euo pipefail
pc=0 screen=0 printer=1
for a in "$@"; do case $a in --pc) pc=1;; --screen) screen=1;; --no-printer) printer=0;; *) echo "Unknown option $a"; exit 1;; esac; done
if [ $pc = 1 ] && ! command -v lightdm >/dev/null && [ ! -x /usr/sbin/lightdm ]; then
  echo "This needs the Xfce desktop. Install it with: sudo apt install task-xfce-desktop"; exit 1
fi
here=$(cd "$(dirname "$0")/.." && pwd)
cfg="$HOME/printer_data/config"
[ "$(id -u)" -ne 0 ] || { echo "Run this as your normal user, not as root."; exit 1; }
if [ $printer = 0 ]; then sudo apt-get update; sudo apt-get install -y nginx git; fi
[ $printer = 0 ] || [ -d "$cfg" ] || { echo "$cfg not found. Install Klipper and Moonraker first."; exit 1; }
command -v nginx >/dev/null || [ -x /usr/sbin/nginx ] || { echo "nginx not found. Install Mainsail first."; exit 1; }

if [ $printer = 0 ]; then
  echo "No printer yet: installing the page only."
elif [ -e "$cfg/vntc" ]; then
  [ ! -e "$cfg/vntc.new" ] || mv "$cfg/vntc.new" "$cfg/vntc.new.$(date +%Y%m%d-%H%M%S)"
  cp -r "$here/klipper/vntc" "$cfg/vntc.new"
  echo "Your settings in $cfg/vntc were kept. New version: $cfg/vntc.new"
else
  cp -r "$here/klipper/vntc" "$cfg/vntc"
  if [ -e "$cfg/printer.cfg" ]; then
    b="$cfg/printer.cfg.before-vntc-$(date +%Y%m%d-%H%M%S)"; cp "$cfg/printer.cfg" "$b"; echo "Old printer.cfg saved as $b"
  fi
  cp "$here/klipper/printer.cfg" "$cfg/printer.cfg"
fi

if [ $printer = 1 ]; then
  # the nozzle touch needs one small Klipper module. It does nothing until it is switched on
  if [ -d "$HOME/klipper/klippy/extras" ]; then cp "$here/klipper/extras/vntc_touch.py" "$HOME/klipper/klippy/extras/"
  else echo "Klipper is not in ~/klipper. For the nozzle touch, copy klipper/extras/vntc_touch.py to its klippy/extras folder."; fi
fi

# earlier versions of this software used the name yudx: switch those copies off
sudo rm -f /etc/nginx/sites-enabled/yudx-touch /etc/lightdm/lightdm.conf.d/50-yudx.conf /etc/systemd/logind.conf.d/yudx.conf
rm -f "$HOME/.config/autostart/yudx-touch.desktop" "$HOME/.local/bin/yudx-pc.sh"
if [ -e /etc/systemd/system/yudx-screen.service ]; then sudo systemctl disable --now yudx-screen || true; sudo rm -f /etc/systemd/system/yudx-screen.service; fi
[ $printer = 0 ] || [ ! -e "$cfg/yudx" ] || echo "The settings of the earlier version are still in $cfg/yudx. Copy your own values from there to $cfg/vntc."

sudo mkdir -p /var/www/vntc-touch
sudo cp "$here/touch/index.html" /var/www/vntc-touch/
sudo cp "$here/install/vntc-touch.nginx" /etc/nginx/sites-available/vntc-touch
sudo ln -sf /etc/nginx/sites-available/vntc-touch /etc/nginx/sites-enabled/vntc-touch
sudo nginx -t
sudo systemctl reload nginx

if [ $screen = 1 ]; then
  sudo apt-get install -y cage
  chr=$(command -v chromium || command -v chromium-browser || true)
  [ -n "$chr" ] || { sudo apt-get install -y chromium; chr=$(command -v chromium); }
  sed -e "s#@USER@#$USER#" -e "s#@CHROMIUM@#$chr#" "$here/install/vntc-screen.service" | sudo tee /etc/systemd/system/vntc-screen.service >/dev/null
  sudo systemctl daemon-reload
  sudo systemctl enable --now vntc-screen
fi
if [ $pc = 1 ]; then
  sudo apt-get install -y chromium curl x11-xserver-utils xinput
  # stay awake: a sleeping computer ruins the print
  sudo mkdir -p /etc/systemd/logind.conf.d /etc/lightdm/lightdm.conf.d
  printf '[Login]\nHandleLidSwitch=ignore\nHandleLidSwitchExternalPower=ignore\nHandleLidSwitchDocked=ignore\nIdleAction=ignore\n' | sudo tee /etc/systemd/logind.conf.d/vntc.conf >/dev/null
  sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
  printf '[Seat:*]\nautologin-user=%s\n' "$USER" | sudo tee /etc/lightdm/lightdm.conf.d/50-vntc.conf >/dev/null
  mkdir -p "$HOME/.local/bin" "$HOME/.config/autostart"
  install -m 755 "$here/install/vntc-pc.sh" "$HOME/.local/bin/vntc-pc.sh"
  printf '[Desktop Entry]\nType=Application\nName=VNTC I Touch\nExec=%s\n' "$HOME/.local/bin/vntc-pc.sh" > "$HOME/.config/autostart/vntc-touch.desktop"
  # no lock screen over the printer page
  for a in light-locker xfce4-screensaver xscreensaver; do
    printf '[Desktop Entry]\nType=Application\nName=%s\nHidden=true\n' "$a" > "$HOME/.config/autostart/$a.desktop"
  done
  echo "Restart the PC to see the printer page on its monitor."
fi
if [ $printer = 1 ]; then
  # USB sticks: opened read-only in gcodes/USB, shown by the page under Print files
  usb="$HOME/printer_data/gcodes/USB"
  for n in 1 2 3 4; do mountpoint -q "$usb/$n" || mkdir -p "$usb/$n"; done
  sudo mkdir -p /usr/local/lib/vntc
  sudo install -m 755 "$here/install/vntc-usb.sh" /usr/local/lib/vntc/vntc-usb.sh
  sudo install -m 644 "$here/install/vntc-usb@.service" /etc/systemd/system/vntc-usb@.service
  sudo install -m 644 "$here/install/99-vntc-usb.rules" /etc/udev/rules.d/99-vntc-usb.rules
  printf 'OWNER=%s\nBASE=%q\n' "$USER" "$usb" | sudo tee /etc/vntc-usb.conf >/dev/null
  sudo systemctl daemon-reload
  sudo udevadm control --reload
fi
[ $printer = 1 ] || { echo "Done. The page shows a pretend printer until a real board is connected."; exit 0; }
echo "Done. Open http://$(hostname).local:8090 and follow the README before the first move."
