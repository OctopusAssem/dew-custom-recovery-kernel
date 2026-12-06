#!/usr/bin/env bash
# restore-partition.sh — EMERGENCY ONLY (MASTER-PLAN §8)
# Restores ONE partition image from a backup/firmware folder back onto the device.
# Usage: ./restore-partition.sh <partition-name> <image-file.img>
# Example: ./restore-partition.sh init_boot dew-stock/init_boot.img
set -uo pipefail
PART="${1:?usage: restore-partition.sh <partition> <image.img>}"
IMG="${2:?usage: restore-partition.sh <partition> <image.img>}"
[ -f "$IMG" ] || { echo "image not found: $IMG"; exit 1; }

read -rp "RESTORE '$IMG' onto partition '$PART' (current slot)? y/N: " a
[ "$a" = "y" ] || exit 1

echo "==> rebooting to bootloader..."
adb reboot bootloader
sleep 10
fastboot devices || { echo "ERROR: fastboot device not visible — check cable, DO NOT guess"; exit 1; }

echo "==> flashing..."
fastboot flash "$PART" "$IMG" || { echo "!! FLASH FAILED — do not retry blindly, screenshot the error and report in chat"; exit 1; }

echo "==> rebooting..."
fastboot reboot
echo "==> done. If it still bootloops: report the exact command + output in chat."
