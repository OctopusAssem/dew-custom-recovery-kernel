# خريطة أقسام dew — Redmi 15C (25078RA3EA)
> **🇪🇬 العربية** | [🇬🇧 English](en/PARTITIONS.md)

> مستندة على: صور فيرموير `OS2.0.217.0.VBNMIXM` المستخرجة في ريبو PTX64 (نفس نسختنا) + دمپ من جهاز dew حقيقي منشور على XDA (بوست #62).
> ⚠️ القايمة النهائية المُعتمدة هتتثبت يوم الفتح من `ls /dev/block/by-name` و `fastboot getvar all` — تُضاف في `dumps/`.

## بنية الإقلاع (GKI — أندرويد 13+ launch)

```
Power → Preloader (MTK) → LK (little kernel) →
  boot        : GKI kernel 6.6.58  + (ramdisk فارغ)      [64 MB, header v4]
  init_boot   : generic ramdisk (init, snapuserd)         [8 MB, header v4, بدون كيرنل]
  vendor_boot : vendor ramdisk + fstab.mt6768 + DTB + .ko [64 MB, header v4, AOSP_VNDR]
  → first stage init (من init_boot) + fstab/DTB (من vendor_boot) → mounts super (dynamic partitions)
```

## تفاصيل الأقسام المهمة

| القسم | الحجم | header | النوع | المحتوى |
|---|---|---|---|---|
| `boot` | 67,108,864 B (64 MB) | v4 | AOSP | GKI kernel 14.5 MB + **ramdisk empty** |
| `init_boot` | 8,388,608 B (8 MB) | v4 | AOSP | generic ramdisk: `init` + `snapuserd_ramdisk` + `snapuserd.rc` + `build.prop` — **بدون كيرنل** |
| `vendor_boot` | 67,108,864 B (64 MB) | v4 | AOSP_VNDR | vendor ramdisk: `fstab.mt6768` + DTB (147 KB) + ~140 موديول `.ko` + `modules.load` + `modules.load.recovery` |
| `vendor_boot-debug` | 64 MB | v4 | AOSP_VNDR | نسخة userdebug (نفس المحتوى + `adb_debug.prop` + `force_debuggable` + userdebug sepolicy) |
| `super` | كبير (ديناميكي) | — | — | system / system_ext / vendor / product / mi_ext — **erofs** (مع ext4 fallback) |
| `vbmeta` / `vbmeta_system` | — | — | — | AVB verification |

## حقائق تقنية حاكمة

1. **Virtual A/B (VAB) with compression** — التحديثات بتشتغل بـ `snapuserd` (snapshot-based). الـ OTA بنسخة معدّلة = خطر bootloop.
2. **fstab flags**: `system/system_ext` موقعة بـ `avb=vbmeta_system`، `vendor` بـ `avb` (vbmeta العادي)، `mi_ext` بـ `avb=vbmeta` مع `nofail`.
3. **`modules.load.recovery` موجود في vendor_boot** → دليل قاطع إن وضع الريكفري بيحمّل موديولاته من vendor_boot — مفيش قسم recovery مستقل.
4. **DTB جوه vendor_boot** (مش قسم dtbo مستقل بهذا الشكل) — أي تعديل DTB بيتعمل من هنا.
5. **erofs** لأقسام النظام — القراءة بس، التعديل عبر overlay/erofs-tools أو rebuild.

## أوامر fastboot المخفية الخاصة بـ dew (من PTX64)

```
fastboot oem allow-wipe-userdata yes|no   # التحكم في مسح الداتا من الفاستبوت
fastboot oem chkmtklks / lks / setmtklks  # حالة قفل MTK
fastboot oem get_token                    # توكن فتح MTK
fastboot oem ultraflash: / ultraflash_en  # فلش عالي السرعة
fastboot oem dump_pllk_log / lkmsg        # لوجات البريلودر و LK
fastboot oem mrdump*                      # RAM dump
fastboot oem get_socid / key              # هوية SoC ومفاتيح RPMB
fastboot oem unlock / lock                # الفتح والإقفال
```
(القايمة الكاملة: `fastboot-hidden-commands.txt` في ريبو PTX64 — فرع نسختنا)
