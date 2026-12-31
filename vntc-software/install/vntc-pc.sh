#!/bin/bash
# Started at login on a PC: keeps the screen on and shows VNTC I Touch full screen.
# Alt+F4 closes the page. The printer keeps running without it.
#
# With one screen there is nothing to set. With two, the page goes to the smallest one, and
# every touchscreen is tied to that screen. To choose another, write its name (see: xrandr) in
#   ~/.config/vntc-screen
xset s off s noblank -dpms 2>/dev/null || true

screens=$(xrandr --query 2>/dev/null | sed -nE 's/^([^ ]+) connected (primary )?([0-9]+)x([0-9]+)\+([0-9]+)\+([0-9]+).*/\1 \3 \4 \5 \6/p')
want=$(cat "$HOME/.config/vntc-screen" 2>/dev/null || true)
line=$(awk -v w="$want" 'w != "" && $1 == w' <<<"$screens")
[ -n "$line" ] || line=$(awk '{print $2 * $3, $0}' <<<"$screens" | sort -n | head -1 | cut -d" " -f2-)
read -r name w h x y <<<"$line" || true

if [ -n "${name:-}" ] && [ "$(wc -l <<<"$screens")" -gt 1 ]; then
  for id in $(xinput list --id-only 2>/dev/null); do
    node=$(xinput list-props "$id" 2>/dev/null | sed -n 's/.*Device Node.*"\(.*\)"/\1/p')
    if [ -n "$node" ] && udevadm info -q property -n "$node" 2>/dev/null | grep -q '^ID_INPUT_TOUCHSCREEN=1'; then
      xinput map-to-output "$id" "$name" || true
    fi
  done
fi

until curl -fso /dev/null http://localhost:8090/; do sleep 2; done
exec chromium --kiosk --window-position="${x:-0},${y:-0}" --no-first-run --noerrdialogs --disable-session-crashed-bubble \
  --disable-pinch --overscroll-history-navigation=0 --touch-events=enabled --password-store=basic "http://localhost:8090/?kiosk"
