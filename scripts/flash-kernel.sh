#!/usr/bin/env bash
# Flash custom kernel to boot partition (dew)
# Usage: ./flash-kernel.sh boot_custom.img
set -euo pipefail
IMG="${1:?usage: flash-kernel.sh <boot_custom.img>}"
[ -f "$IMG" ] || { echo "file not found: $IMG"; exit 1; }
fastboot devices || { echo "fastboot device not found"; exit 1; }
echo ">>> flashing $IMG to boot (current slot)"
fastboot flash boot "$IMG"
echo ">>> rebooting"
fastboot reboot
