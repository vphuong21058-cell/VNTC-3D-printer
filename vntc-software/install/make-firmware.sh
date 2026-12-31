#!/bin/bash
# Builds the Klipper firmware for a BTT Octopus v1.1 with the STM32F446 chip.
# Result: firmware.bin in your home folder. Copy it to a FAT32 microSD card, put the
# card in the Octopus and power the board on.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
k=${KLIPPER:-$HOME/klipper}
[ -f "$k/Makefile" ] || { echo "Klipper not found in $k. Install it with KIAUH first."; exit 1; }
command -v arm-none-eabi-gcc >/dev/null || sudo apt-get install -y gcc-arm-none-eabi binutils-arm-none-eabi libnewlib-arm-none-eabi make
out=$(mktemp -d); cp "$here/octopus-f446.config" "$out/.config"
make -C "$k" KCONFIG_CONFIG="$out/.config" OUT="$out/" olddefconfig >/dev/null
make -C "$k" KCONFIG_CONFIG="$out/.config" OUT="$out/" -j"$(nproc)"
for want in 'CONFIG_MCU="stm32f446xx"' CONFIG_FLASH_APPLICATION_ADDRESS=0x8008000 CONFIG_CLOCK_REF_FREQ=12000000 CONFIG_STM32_USB_PA11_PA12=y; do
  grep -qF "$want" "$out/.config" || { echo "Wrong firmware settings: $want is missing. Nothing was saved."; exit 1; }
done
cp "$out/klipper.bin" "$HOME/firmware.bin"; rm -r "$out"
echo "Done: $HOME/firmware.bin"
