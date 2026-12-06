#!/usr/bin/env bash
# Document the REAL partition map + bootloader vars on unlock day (dew)
# Run AFTER bootloader is unlocked and the device has booted normally (USB debugging on).
set -euo pipefail
mkdir -p dumps
echo "== fastboot getvar all (rebooting to bootloader) =="
adb reboot bootloader
sleep 8
fastboot getvar all 2>&1 | tee dumps/getvar-all.txt || true
fastboot oem device-info 2>&1 | tee -a dumps/getvar-all.txt || true
echo "== rebooting to system =="
fastboot reboot
sleep 45
echo "== by-name partition list =="
adb wait-for-device
adb shell ls -l /dev/block/by-name > dumps/by-name.txt
echo "== slot / firmware props =="
adb shell getprop ro.boot.slot_suffix >> dumps/by-name.txt
adb shell getprop ro.build.version.incremental >> dumps/by-name.txt
adb shell getprop ro.build.fingerprint >> dumps/by-name.txt
echo "== done — review dumps/ and commit =="
