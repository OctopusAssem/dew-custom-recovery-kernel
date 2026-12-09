# RECOVERY-BUILD — وصفة الريكفري المخصصة 100% لـ `OS2.0.204.0.VBNTWXM`
> **🇪🇬 العربية** | [🇬🇧 English](en/RECOVERY-BUILD.md)

> تدقيق 6 ديسمبر 2026. القرار والوصفة أدناه **مبنيان على مطابقة ملفات فعلية** مش آراء — انظر §2 (الدليل).
> **تحديث 9 ديسمبر:** الجهاز اتفتح ✅ وبيشتغل على **TW 2.0.204** — الدليل البايت-بايت في §2 كان ضد الجلوبال 217، فبعد الروت (المرحلة 2) هنعمل dump لـ `vendor_boot` من جهازك نفسه ونقارن fstab/DTB قبل أي فلش — بروتوكول الاختبار والإرجاع في MASTER-PLAN مرحلة 3 زي ما هو.

---

## 1) القرار: OrangeFox كأساس (مش TWRP) — وليه بالدليل

| المعيار | TWRP (dew) | **OrangeFox (dew)** ✅ |
|---|---|---|
| صورة جاهزة | ❌ شجرات WIP بدون أي صورة | ✅ **`OrangeFox-R12.0_A15-Unofficial-dew.img`** (64MB vendor_boot) — [kmoell/dew-fox](https://github.com/kmoell/dew-fox) |
| شجرة بناء | [kirillfrank234-dev/twrp_dew](https://github.com/kirillfrank234-dev/twrp_dew) (OS3.0.305 — مبنية على أندرويد 16، مش نسختنا) + شجرات twrpdtgen تجريبية | ✅ [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) — شجرة كاملة (fstab + DTB + bootctrl + vintf) |
| مطابقة نسختنا | غير محسومة | ✅ **مثبتة بالبايت** (§2) |
| الأساس الداخلي | TWRP | TWRP **+** ميزات أعلى (أدوات أقسام، نسخ احتياطي أغنى، واجهة أفضل) — يعني OrangeFox = TWRP "أكتر" |
| سابقة نجاح على العايلة | — | ✅ (0xra0 → OrangeFox على العايلة 5G اشتغل فعلاً) |

**القرار النهائي:** نبني **OrangeFox** — وهو أصلاً TWRP تحته، فمفيش أي فقدان — والـ "ربط" مع الفريقين موجود في §5.

## 2) الدليل الحاسم — الشجرة تطابق فيرمويرنا حرفياً

قارنا شجرة `linastorvaldz` مع ملفات فيرمويرنا المستخرجة (ريبو PTX64، فرع `dew_global_images_OS2_0_217_0_VBNMIXM`):

| الملف | نتيجة المقارنة |
|---|---|
| `fstab.mt6768` | ✅ **متطابق حرفياً** (8057 بايت — نفس الـ blob) |
| `prebuilt/dtb` | ✅ **متطابق حرفياً** (147602 بايت — git blob sha `ee4d5d8e` في الاتنين) |
| `modules.load.recovery` | ⚠️ مختلف قليلاً (2738 vs 2760 بايت) — الشجرة بتحمّل قايمة موديولات أضيق لوضع الريكفري — هنحاذيها من الدمپ بتاعنا وقت البناء |

يعني الصورة A15 الجاهزة **مبنية أصلاً على نفس نسختنا** — ونسختنا المخصصة هتبني من نفس الشجرة (مع تحسيناتنا) — لسه الفرق الوحيد اللي هنعمله مذكور في §3.

## 3) وصفة البناء (نسختنا المخصصة 100%)

### 3.1 التجهيز (أول ما الروت يخلص — MASTER-PLAN مرحلة 2)
1. كج الشجرة: `git clone https://github.com/linastorvaldz/recovery_xiaomi_dew -b fox-14.1 device/xiaomi/dew`
2. **مطابقة الدمپ الحقيقي:**
   - `adb shell su -c 'cat /proc/cmdline'` + `fastboot getvar all` (بتاع يوم الفتح)
   - قارن `recovery/root/lib/modules/modules.load.recovery` بالنسخة الأصلية من `vendor_boot/ramdisk/...` بتاعة `OS2.0.217.0.VBNMIXM` وانسخ الأصلية لو فيه اختلاف مؤثر
   - تأكد إن `prebuilt/dtb` لسه مطابق للـ `vendor_boot.img-dtb` بتاعنا (أو حدثه من فيرموير يوم لو شاومي نزلوا أحدث)
3. **تحسينات الواجهة (اختيارية بصرحة):** `fox_dew.mk` فيه `OF_SCREEN_H := 2400` — دي قيمة منقولة من جهاز تاني (شاشتنا 720×1600) — هنظبطها: `OF_SCREEN_H := 1600` + `OF_STATUS_H` بعد أول إقلاع اختباري

### 3.2 البناء
- **Manifest:** نفس اللي كُتبت به صورة kmoell (fox_16.0 / AOSP 15) — المنيفسيت والشيلات موثقة في الريبو بتاعه، وهنستنسخها لنسختنا
- **CI:** هنعمل `.github/workflows/recovery.yml` في الريبو ده على غرار workflow بتاع kmoell — البناء في السحابة (زي تجربة rosemary — محلي مش عرب كيرنلات)
- **المخرج:** `vendor_boot` image واحدة (64MB) — مش recovery.img منفصل (راجع [FLASH-GUIDE](FLASH-GUIDE.md) — القسم مش موجود أصلاً)

### 3.3 الاختبار والنشر
1. `md5sum` للصورة الناتجة → توثيقه هنا في الريبو
2. اختبار بدون فلش مطلق مش متاح لـ vendor_boot (زي ما شرحنا) — فيجلس الاختبار الأول في نافذة مرحلة 3 من MASTER-PLAN: فلش → اختبار تاتش/فك تشفير/نسخ → إرجاع ستوك
3. عند النجاح: **نرفع الصورة كـ Release في الريبو ده** + نبلغ الفريقين (§5) + نحدّث الـ XDA Hub (عبر بوستنا أو رسالة للـ OP)

## 4) حالات الفشل المعروفة وحلها (من تجارب أصحاب العايلة)

| العرَض | السبب المحتمل | الحل |
|---|---|---|
| التاتش معلق في الريكفري | قفل الشاشة PIN / موديول التاتش | شيل الـ PIN قبل الفلاش، أو امسك Vol+ وVol− (مذكور في dew-fox) |
| /data مش بيفتح (متشفر) | FBE metadata | الشجرة شغالة بـ `TW_INCLUDE_FBE_METADATA_DECRYPT` — لو حصل: نزود vendor sepolicy من دمپنا |
| الجهاز ماقعدش يقلع للنظام بعد الريكفري | vendor_boot ناقص الموارد | **رجّع فوراً:** `fastboot flash vendor_boot dew-stock/vendor_boot.img` |
| مفيش ريكفري بيقلع أصلاً | صورة عائلة غلط (tornado/OS3) | اتأكد إن الصورة dew 4G + A15 (قاعدة ECOSYSTEM §3) |

## 5) الربط مع الفرق (مفتوح رسمياً)

| الجهة | الرابط | حالة الربط |
|---|---|---|
| **PTX64** (المصدر الأصل للدمپات) | [issue #1 في ريبو الجهاز بتاعه](https://github.com/PTX64/android_device_xiaomi_dew/issues/1) | ✅ مفتوح |
| **kmoell** (صورة OrangeFox A15) | [issue في dew-fox](https://github.com/kmoell/dew-fox/issues) | ✅ مفتوح |
| **linastorvaldz** (شجرة البناء) | [issue في recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew/issues) | ✅ مفتوح |
| فريق OrangeFox الرسمي | البناء يبقى unofficial بعلمهم (زي باقي العايلة) — نبلّغهم بالنتيجة بعد النجاح | ⏳ بعد أول بناء ناجح |
| فريق TWRP الرسمي | شجرة dew مش رسمية لسه — بند ورا بناء نسختنا | ⏳ لاحقاً |
