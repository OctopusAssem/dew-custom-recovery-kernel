#!/usr/bin/env bash
# dd-backup.sh — GOLDEN BACKUP (Phase 2 of MASTER-PLAN)
# Dumps every partition (except userdata/cache) from the LIVE device to the PC.
# Requires: rooted device (su), adb, run from a terminal with dew-backup/ writable.
# Works in git-bash on Windows / linux / macOS.
set -uo pipefail
OUT="dew-backup-$(date +%Y%m%d-%H%M)"
mkdir -p "$OUT"

echo "==> waiting for device (normal boot, USB debugging, root granted)..."
adb wait-for-device

# confirm root works before wasting time
adb shell su -c 'id' | grep -q "uid=0" || { echo "ERROR: no root — finish Phase 2 first"; exit 1; }

# read partition list from the device itself (ground truth, not assumptions)
PARTS=$(adb shell su -c 'ls /dev/block/by-name' | tr -d '\r')
COUNT_OK=0; COUNT_SKIP=0

for p in $PARTS; do
  [ -z "$p" ] && continue
  size=$(adb shell su -c "blockdev --getsize64 /dev/block/by-name/$p" | tr -d '\r')
  # skip anything > 12GB (userdata / large dynamic media) — super (~7GB) is included
  if [ "${size:-0}" -gt 12884901888 ]; then
    echo "SKIP $p (${size}B > 12GB)"; COUNT_SKIP=$((COUNT_SKIP+1)); continue
  fi
  echo "DUMP $p (${size}B) ..."
  adb exec-out su -c "cat /dev/block/by-name/$p" > "$OUT/$p.img" 2>/dev/null
  got=$(stat -c%s "$OUT/$p.img" 2>/dev/null || echo 0)
  if [ "$got" = "$size" ]; then COUNT_OK=$((COUNT_OK+1)); else echo "  !! SIZE MISMATCH got=$got want=$size — re-run this partition"; fi
done

# also save the partition map + props for the archive
adb shell su -c 'ls -l /dev/block/by-name' > "$OUT/by-name.txt" 2>/dev/null
adb shell getprop > "$OUT/getprop.txt" 2>/dev/null

echo "==> done: $COUNT_OK dumped, $COUNT_SKIP skipped"
echo "==> IMPORTANT: copy $OUT/ to a second location (external disk) NOW."
echo "==> super.img is included — that is your full rescue image for system/vendor/product."
