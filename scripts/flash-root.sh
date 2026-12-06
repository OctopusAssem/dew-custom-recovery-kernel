#!/usr/bin/env bash
# Flash Magisk-patched init_boot (root) — dew
# NOTE: root image goes to init_boot (NOT boot) on Android 13+ GKI devices.
# Usage: ./flash-root.sh magisk_patched-XXXXX.img
set -euo pipefail
IMG="${1:?usage: flash-root.sh <magisk_patched.img>}"
[ -f "$IMG" ] || { echo "file not found: $IMG"; exit 1; }
fastboot devices || { echo "fastboot device not found"; exit 1; }
echo ">>> flashing $IMG to init_boot (current slot)"
fastboot flash init_boot "$IMG"
echo ">>> rebooting"
fastboot reboot
# Bootloop rescue: fastboot flash init_boot init_boot.img   (stock image from the firmware zip)
