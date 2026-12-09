#!/system/bin/sh
# dew-golden.sh v2 — GOLDEN BACKUP (Phase 2) — Redmi 15C (dew) TW OS2.0.204.0.VBNTWXM
# v2 fix: mksh arithmetic is 32-bit — byte-size compare/sum overflowed (12GB -> 0).
#         كل المقارنات دلوقتي بالـ MB عبر awk (double) والمطابقة النهائية string==string.
# يكتب كل الأقسام (عدا userdata) إلى /sdcard/dew-backup مع تحقق مقاسات + manifest md5
# التشغيل:
#   adb push dew-golden.sh /data/local/tmp/
#   adb shell su -c "sh /data/local/tmp/dew-golden.sh"
# تحذير: الناتج فيه nvram/persist/otp — سرّي جداً، ميترفعش على أي مكان عام.

OUT=/sdcard/dew-backup
MBLIMIT=12288   # 12 GiB بالـ MB — الأقسام الأكبر تتخطى (userdata)

id -u | grep -q '^0$' || { echo "ERROR: لازم يتشغل بـ su"; exit 1; }

mkdir -p "$OUT"
rm -f "$OUT"/manifest.md5 "$OUT"/by-name.txt "$OUT"/getprop.txt 2>/dev/null

# حجم بالبايت -> MB (awk double = مفيش overflow لحد 8 مليون تيرا)
mb_of() { echo "$1" | awk '{printf "%d", $1/1048576}'; }

AVAILKB=$(df -k /sdcard 2>/dev/null | tail -1 | awk '{print $4}')
AVAILMB=""
[ -n "$AVAILKB" ] && AVAILMB=$(echo "$AVAILKB" | awk '{printf "%d", $1/1024}')
[ -n "$AVAILMB" ] && echo "==> free space on /sdcard: ${AVAILMB} MB"

: > "$OUT/manifest.md5"
OK=0; SKIP=0; FAIL=0; TOTALMB=0

for p in $(ls /dev/block/by-name); do
  [ "$p" = "userdata" ] && continue
  s64=$(blockdev --getsize64 "/dev/block/by-name/$p" 2>/dev/null)
  [ -n "$s64" ] || continue
  mb=$(mb_of "$s64")
  [ "$mb" -le "$MBLIMIT" ] && TOTALMB=$((TOTALMB+mb))
done
echo "==> total to dump: ${TOTALMB} MB"
if [ -n "$AVAILMB" ] && [ "$TOTALMB" -gt "$AVAILMB" ]; then
  echo "ERROR: مفيش مساحة كفاية على /sdcard (${TOTALMB}MB مطلوبة / ${AVAILMB}MB متاحة)"
  exit 1
fi

for p in $(ls /dev/block/by-name); do
  [ "$p" = "userdata" ] && { echo "SKIP userdata (قاعدة الخطة)"; SKIP=$((SKIP+1)); continue; }
  dev="/dev/block/by-name/$p"
  s64=$(blockdev --getsize64 "$dev" 2>/dev/null)
  if [ -z "$s64" ]; then echo "SKIP(nosize) $p"; SKIP=$((SKIP+1)); continue; fi
  mb=$(mb_of "$s64")
  if [ "$mb" -gt "$MBLIMIT" ]; then echo "SKIP $p (${mb}MB > 12GB)"; SKIP=$((SKIP+1)); continue; fi
  echo "DUMP $p (${s64}B) ..."
  dd if="$dev" of="$OUT/$p.img" bs=4194304 2>/dev/null
  got=$(wc -c < "$OUT/$p.img" 2>/dev/null)
  if [ "$got" = "$s64" ]; then
    OK=$((OK+1))
    md5sum "$OUT/$p.img" >> "$OUT/manifest.md5"
  else
    echo "  !! SIZE MISMATCH got=$got want=$s64 — هيتعاد في الآخر"
    FAIL=$((FAIL+1))
    rm -f "$OUT/$p.img"
  fi
done

ls -l /dev/block/by-name > "$OUT/by-name.txt" 2>/dev/null
getprop > "$OUT/getprop.txt" 2>/dev/null

echo "== done: ok=$OK skip=$SKIP fail=$FAIL"
if [ "$FAIL" -gt 0 ]; then
  echo "== إعادة الأقسام اللي فشلت..."
  for p in $(ls /dev/block/by-name); do
    [ "$p" = "userdata" ] && continue
    [ -f "$OUT/$p.img" ] && continue
    dev="/dev/block/by-name/$p"
    s64=$(blockdev --getsize64 "$dev" 2>/dev/null)
    [ -n "$s64" ] || continue
    mb=$(mb_of "$s64")
    [ "$mb" -gt "$MBLIMIT" ] && continue
    echo "RETRY $p ..."
    dd if="$dev" of="$OUT/$p.img" bs=4194304 2>/dev/null
    got=$(wc -c < "$OUT/$p.img" 2>/dev/null)
    if [ "$got" = "$s64" ]; then
      OK=$((OK+1)); FAIL=$((FAIL-1)); md5sum "$OUT/$p.img" >> "$OUT/manifest.md5"
    else
      echo "  !! STILL FAILED $p got=$got want=$s64 — ابعتلي ده في الشات"
      rm -f "$OUT/$p.img"
    fi
  done
  echo "== بعد إعادة المحاولة: ok=$OK fail=$FAIL"
fi
echo "== الملفات جاهزة في $OUT"
echo "== الخطوة الجاية من CMD:  adb pull /sdcard/dew-backup"
echo "== وبعدها انقل الفولدر على هارد خارجي فوراً — ومترفعوش على أي مكان عام (فيه nvram/persist/otp)."
