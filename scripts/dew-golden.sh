#!/system/bin/sh
# dew-golden.sh — GOLDEN BACKUP (Phase 2) — Redmi 15C (dew) TW OS2.0.204.0.VBNTWXM
# يكتب كل الأقسام (عدا userdata) إلى /sdcard/dew-backup مع تحقق مقاسات + manifest md5
# التشغيل (من CMD بعد دفع الملف):
#   adb push dew-golden.sh /data/local/tmp/
#   adb shell su -c "sh /data/local/tmp/dew-golden.sh"
# تحذير: الناتج فيه nvram/persist/otp — سرّي جداً، ميترفعش على أي مكان عام.

OUT=/sdcard/dew-backup
LIMIT=12884901888   # 12 GiB — الأقسام الأكبر من كده تتخطى (userdata)

id -u | grep -q '^0$' || { echo "ERROR: لازم يتشغل بـ su — su -c \"sh /data/local/tmp/dew-golden.sh\""; exit 1; }

mkdir -p "$OUT"
rm -f "$OUT"/manifest.md5 "$OUT"/by-name.txt "$OUT"/getprop.txt 2>/dev/null

# مساحة الفري (استشاري)
AVAIL=$(df -k /sdcard 2>/dev/null | tail -1 | awk '{print $4}')
[ -n "$AVAIL" ] && echo "==> free space on /sdcard: $((AVAIL/1024)) MB"

: > "$OUT/manifest.md5"
OK=0; SKIP=0; FAIL=0; TOTAL=0

# حساب المساحة المطلوبة الأول
for p in $(ls /dev/block/by-name); do
  [ "$p" = "userdata" ] && continue
  s=$(blockdev --getsize64 "/dev/block/by-name/$p" 2>/dev/null)
  [ -n "$s" ] && [ "$s" -le "$LIMIT" ] && TOTAL=$((TOTAL+s))
done
[ -n "$AVAIL" ] && [ "$TOTAL" -gt $((AVAIL*1024)) ] && { echo "ERROR: مفيش مساحة كفاية على /sdcard ($TOTAL بايت مطلوبة) — فضّي مساحة وقولي"; exit 1; }

echo "==> total to dump: $TOTAL bytes"
for p in $(ls /dev/block/by-name); do
  [ "$p" = "userdata" ] && { echo "SKIP userdata (قاعدة الخطة)"; SKIP=$((SKIP+1)); continue; }
  dev="/dev/block/by-name/$p"
  size=$(blockdev --getsize64 "$dev" 2>/dev/null)
  if [ -z "$size" ]; then echo "SKIP(nosize) $p"; SKIP=$((SKIP+1)); continue; fi
  if [ "$size" -gt "$LIMIT" ]; then echo "SKIP $p (${size}B > 12GB)"; SKIP=$((SKIP+1)); continue; fi
  echo "DUMP $p (${size}B) ..."
  dd if="$dev" of="$OUT/$p.img" bs=4194304 2>/dev/null
  got=$(wc -c < "$OUT/$p.img" 2>/dev/null)
  if [ "$got" = "$size" ]; then
    OK=$((OK+1))
    md5sum "$OUT/$p.img" >> "$OUT/manifest.md5"
  else
    echo "  !! SIZE MISMATCH got=$got want=$size — هنعيد القسم ده لوحده في الآخر"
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
    size=$(blockdev --getsize64 "$dev" 2>/dev/null)
    [ -z "$size" ] && continue
    [ "$size" -gt "$LIMIT" ] && continue
    echo "RETRY $p ..."
    dd if="$dev" of="$OUT/$p.img" bs=4194304 2>/dev/null
    got=$(wc -c < "$OUT/$p.img" 2>/dev/null)
    if [ "$got" = "$size" ]; then
      OK=$((OK+1)); FAIL=$((FAIL-1)); md5sum "$OUT/$p.img" >> "$OUT/manifest.md5"
    else
      echo "  !! STILL FAILED $p got=$got want=$size — ابعتلي ده في الشات"
      rm -f "$OUT/$p.img"
    fi
  done
  echo "== بعد إعادة المحاولة: ok=$OK fail=$FAIL"
fi
echo "== الملفات جاهزة في $OUT"
echo "== الخطوة الجاية من CMD:  adb pull /sdcard/dew-backup"
echo "== وبعدها انقل الفولدر على هارد خارجي فوراً — ومترفعوش على أي مكان عام (فيه nvram/persist/otp)."
