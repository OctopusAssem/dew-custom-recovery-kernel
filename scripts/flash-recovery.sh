#!/usr/bin/env bash
# Flash custom recovery (TWRP/OrangeFox vendor_boot image) — dew
# DANGER: vendor_boot is also required for normal boot. Only flash a complete image.
# Usage: ./flash-recovery.sh vendor_boot_custom.img
set -euo pipefail
IMG="${1:?usage: flash-recovery.sh <vendor_boot_custom.img>}"
[ -f "$IMG" ] || { echo "file not found: $IMG"; exit 1; }
read -rp "Sure? This REPLACES vendor_boot (fstab/DTB/modules must be included inside). y/N: " a
[ "$a" = "y" ] || exit 1
fastboot devices || { echo "fastboot device not found"; exit 1; }
fastboot flash vendor_boot "$IMG"
echo ">>> done. Reboot to recovery: fastboot reboot recovery"
