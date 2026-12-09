# الروت الصحيح على dew — Magisk على init_boot (موثق بالمصادر)
> **🇪🇬 العربية** | [🇬🇧 English](en/ROOT.md)

> تم التدقيق 6 ديسمبر 2026 — XDA (بوستات PTX64 + NOSS8) + وثائق Magisk الرسمية + بنية الفيرموير المستخرجة.
> **تحديث 9 ديسمبر:** البوتلودر اتفتح ✅ والفيرموير الحالي = **`OS2.0.204.0.VBNTWXM`** (تايوان) — ملف `init_boot` لازم يطلع من باكدج TW ده بالظبط.
> **الخلاصة في سطر:** تعمل باتش لملف `init_boot.img` **الخاصة بنسختك بالظبط** بتطبيق Magisk **على نفس الموبايل**، ثم تنفلش على قسم **`init_boot`** — وتنتهي.

---

## لماذا `init_boot` وليس `boot`؟ (السبب الجذري)

من تفكيك فيرموير `OS2.0.217.0.VBNMIXM` (ريبو PTX64):

| القسم | المحتوى | الدليل |
|---|---|---|
| `boot` (64MB) | كيرنل GKI 6.6.58 **+ رامديسك فارغ** | `boot.img-ramdisk.cpio.empty` |
| `init_boot` (8MB) | **الرامديسك الجينيريك** (init + snapuserd) — بدون كيرنل | ملفات `init_boot/ramdisk/` |

وقاعدة Magisk الرسمية: *"If your device has boot ramdisk, you need to patch the partition image that contains the ramdisk (boot.img, init_boot.img, or vendor_boot.img)"* — على الجهاز ده الرامديسك ساكن في `init_boot`، فده هدف الباتش والفلش.

والمصدر البشري: PTX64 (مصمم device tree الجهاز نفسه) كتب على XDA حرفياً:
> *"You can flash it with: **fastboot flash init_boot init_boot.img**. Then restart the device and try installing the Magisk app."*

⚠️ **تنبيه:** ملف `magisk-root.md` في ريبو PTX64 يقول `fastboot flash boot magisk_patched.img` — **هذا سطر خاطئ في الملف** (يناقض بوست PTX64 نفسه على XDA وكذلك منطق البنية). وصورة init_boot المرومة بـ Magisk **ليس فيها كيرنل أصلاً** — لو نزلت في `boot` سيحدث bootloop مضمون.

---

## الخطوات الكاملة (بعد فتح البوتلودر)

### 0) الملفات المطلوبة
- [ ] **فاستبوت روم dew `dew_tw_global_images_OS2.0.204.0.VBNTWXM_15.0`** (5.2GB) من [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) — منه ناخد `images/init_boot.img` الأصلي (الاحتياطي + مصدر الباتش) — **متستخدمش ملفات الجلوبال 217 القديمة**
- [ ] آخر **Magisk APK** من [github.com/topjohnwu/magisk/releases](https://github.com/topjohnwu/Magisk/releases)
- [ ] platform-tools (adb + fastboot) محدثين

### 1) الباتش — على نفس الموبايل (قاعدة إلزامية)
> قاعدة Magisk الرسمية: *"NEVER flash patched image shared by others or patch image on another device even if they have the same device model!"*
> (الباتش الجاهز اللي كان بنقله PTX64 في فرع `magisk-patched` اتمسح من الريبو خلاص — والأصح لنا ده: الباتش لازم يتعمل على جهازك)

1. انسخ `init_boot.img` (الخاصة بنسختك) للموبايل
2. ثبّت Magisk APK → افتح → **Install → Patch firmware / image → Select from storage** → اختار `init_boot.img`
3. النتيجة: `magisk_patched-XXXXX.img` في Download

### 2) السحب والفلاش
```bash
adb pull /sdcard/Download/magisk_patched-*.img .
adb reboot bootloader
fastboot devices                                # لازم يظهر قبل أي حاجة
fastboot flash init_boot magisk_patched-XXXXX.img
fastboot reboot
```
- الأمر بيكتب على **السلوكت الحالي** (`init_boot_a` أو `_b`) — وده الصح والمطلوب.
- لو عايز تسد السلوكتين مع بعض: `fastboot flash init_boot --slot all magisk_patched.img` (اختياري، مش ضروري).

### 3) التفعيل والتأكيد
- أول إقلاع بعد الفلاش: افتح Magisk app → هيطلب **environment fix** → موافق → إعادة تشغيل
- التأكيد: `adb shell su -c id` → `uid=0(root)`، أو Magisk هيظهر "Installed"

### 4) خطة الطوارئ (لو bootloop)
```bash
adb reboot bootloader
fastboot flash init_boot init_boot.img     # ← الأصلية من فيرموير نسختك بالظبط
fastboot reboot
```

---

## الأخطاء القاتلة (موثقة من قصة Vies-peter على XDA — الجهاز اتطوب نهائياً)

1. **باتش init_boot من نسخة فيرموير مختلفة** → bootloop فوري. النسخة لازم تطابق `OS2.0.204.0.VBNTWXM` حرفياً (فيرمويرك الحالي). (NOSS8 مشرف XDA: *"you must use the init_boot.img corresponding to your current ROM"*)
2. **الفلش على `boot` بدل `init_boot`** → bootloop (boot مكان الكيرنل وصاحب رامديسك فارغ)
3. **بعد bootloop: محاولة فلش الفيرموير كله بـ fastboot/MiFlash والتلابيع في النص** → **طوب كامل بلا رجعة** (mtkclient فاشل عليه: SBC+SLA+DAA، ومحلات الصيانة الرسمية معندهاش authorization). الصح وقت bootloop: ترجّع init_boot الأصلية بس وكفى.
4. **باتش عمله شخص تاني أو اتنقل من موبايل تاني** → خطر data wipe وقواعد Magisk الرسمية بترفضه.

## ملحوظات إضافية
- **مفيش حاجة vbmeta مطلوبة** للروت العادي بعد الفتح الرسمي (الجهاز Orange State). خيار vbmeta `--disable-verity --disable-verification` موجود في وثائق Magisk كخيار طوارئ فقط (وممكن يمسح الداتا).
- **KernelSU/APatch**: بديل روت على مستوى الكيرنل — هما شغل مرحلة الكيرنل المخصص (flash على boot) ومش محتاجينهم في المرحلة دي. لما نبني الكيرنل ممكن ندمج KSU فيه كخيار.
- الروت بيأكد فتح الـ AVB عملياً للتعديلات الجاية (vendor_boot / كيرنل) — ده معناها فريق أخضر نروح للريكفري.

## المصادر
- XDA: [post-90578841 — PTX64: fastboot flash init_boot + Magisk app](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90578841)
- XDA: [post-90578890 / 90589552 — NOSS8: نسخة init_boot لازم تطابق ROM الحالي + أمر الفلاش](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90589552)
- XDA: قصة Vies-peter (post-90579533 → 90580423) — البطن الكامل من غلط النسخة والفلش المنقطع
- [وثائق Magisk الرسمية — Install](https://topjohnwu.github.io/Magisk/install.html) (قاعدة patch-on-same-device + أوامر الفلاش الرسمية)
- بنية الفيرموير: [PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew) — `boot.img-ramdisk.cpio.empty` + محتوى `init_boot/ramdisk/`
