#!/bin/bash
# Sets up VNTC I Touch on a Debian PC with the Xfce desktop. Run it from the USB stick:
#   bash START.sh
# It needs the internet, but no printer: the page shows a pretend printer until a real
# control board is connected.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
to="$HOME/vntc-software"
[ "$(id -u)" -ne 0 ] || { echo "Run this as your normal user, not as root."; exit 1; }
id -nG | grep -qw sudo || { echo "Your user may not install programs. Run this, enter the root password, then restart the PC and try again:"; echo "  su -c '/usr/sbin/usermod -aG sudo $USER'"; exit 1; }
if [ "$here" != "$to" ]; then
  [ ! -e "$to" ] || mv "$to" "$to.old-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$to"; cp -r "$here/." "$to/"
fi
chmod +x "$to"/START.sh "$to"/install/*.sh "$to"/tests/*.sh
bash "$to/install/install.sh" --pc --no-printer
