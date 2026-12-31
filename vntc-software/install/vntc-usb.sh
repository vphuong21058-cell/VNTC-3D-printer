#!/bin/bash
# Opens a USB stick for the printer. The system calls it, nobody has to:
#   vntc-usb.sh add sdb1       when a stick is plugged in
#   vntc-usb.sh remove sdb1    when it is pulled out
# The stick is opened read-only, so nothing on it can change or break, and it may be pulled out
# at any time except while a file is being copied. Its files appear in gcodes/USB/1 to 4.
set -euo pipefail
. "${VNTC_USB_CONF:-/etc/vntc-usb.conf}"          # OWNER= and BASE=, written by install.sh
dev=/dev/${2:?}
exec 9>/run/vntc-usb.lock; flock 9

case $1 in
add)
  [ -b "$dev" ] || exit 0
  if findmnt -n -S "$dev" >/dev/null; then echo "$dev is in use already"; exit 0; fi
  opt=ro,nosuid,nodev,noexec
  kind=$(blkid -o value -s TYPE "$dev" || true)
  own="uid=$(id -u "$OWNER"),gid=$(id -g "$OWNER"),umask=022"
  case $kind in
    vfat) opt=$opt,$own,utf8;;
    exfat) opt=$opt,$own;;
    ntfs) kind=ntfs3; opt=$opt,$own;;
    ext2|ext3|ext4) ;;
    *) echo "$dev: file system '$kind' is not supported"; exit 0;;
  esac
  for n in 1 2 3 4; do
    mountpoint -q "$BASE/$n" && continue
    mount -t "$kind" -o "$opt" "$dev" "$BASE/$n"
    echo "$dev is open in $BASE/$n"; exit 0
  done
  echo "No free place for $dev"
  ;;
remove)
  for n in 1 2 3 4; do
    if [ "$(findmnt -n -o SOURCE --mountpoint "$BASE/$n" || true)" = "$dev" ]; then umount -l "$BASE/$n"; fi
  done
  ;;
esac
