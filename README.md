# Redmi 15C / POCO C85 (dew) — Custom Recovery & Kernel Workshop
> **🇪🇬 العربية** | [🇬🇧 English](README.en.md)

> ورشة عمل خاصة بجهاز **Redmi 15C (dew)** لعمل **Recovery مخصص** و**كيرنل مخصص** — والبقاء على أندرويد 15 (بدون تحديثات OTA).

---

## 📱 الجهاز (من تحليل الصورتين المعتمدتين)

| البند | القيمة |
|---|---|
| الجهاز | REDMI 15C |
| الموديل | **25078RA3EA** (جلوبال) |
| الكود نيم | **dew** (الجهاز + البورد) |
| المعالج | MediaTek Helio G81 Ultra — **mt6768** |
| النظام الحالي | **HyperOS 2.0.217.0.VBNMIXM** |
| نسخة أندرويد | **15** (AP3A.240905.015.A2) — Security 2025-12-01 |
| البوتلودر | مقفول → فتح رسمي (Mi Unlock) — **الثلاثاء 8 ديسمبر 2026 مساءً** |
| شريحة الذاكرة | LPDDR4X CXMT + eMMC |

**قرار معتمد: مفيش تحديث أندرويد.** البقاء على `OS2.0.217.0.VBNMIXM` — كل الملفات والروت والريكفري هتتبني على النسخة دي بالظبط.

---

## 🗺️ خريطة الأقسام (الأساس التقني لكل شغلنا)

الجهاز من جيل **GKI + Virtual A/B** (اتولد على أندرويد 15):

| القسم | الحجم | المحتوى |
|---|---|---|
| `boot` | 64 MB | **الكيرنل فقط** (Linux 6.6.58 GKI) + ramdisk فارغ — Header v4 |
| `init_boot` | 8 MB | الرامديسك الجينيريك (init + snapuserd) — **مفيهوش كيرنل** |
| `vendor_boot` | 64 MB | vendor ramdisk + `fstab.mt6768` + DTB + موديولات `.ko` |
| `super` | ديناميكي | system / system_ext / vendor / product / mi_ext (erofs) |
| `vbmeta` + `vbmeta_system` | — | توقيعات AVB |
| ❌ `recovery` | **موجود** | **مفيش قسم recovery مستقل خالص في الجهاز ده** |

### ⚠️ النتيجة الأهم
```
fastboot flash recovery recovery.img
```
**هتفشل على الجهاز ده** — الرسالة: `partition 'recovery' not found`.
الريكفري هنا مش قسم مستقل: وضع Recovery بيتجمع وقت الإقلاع من **boot (الكيرنل) + vendor_boot (الرامديسك والموارد)**.

التفاصيل الكاملة في [docs/FLASH-GUIDE.md](docs/FLASH-GUIDE.md).

---

## 🚦 خطة العمل

| # | المهمة | الحالة |
|---|---|---|
| 1 | فتح البوتلودر رسمياً (Mi Unlock، انتظار 72 ساعة) | ⏳ الثلاثاء 8/12 مساءً |
| 2 | نسخة احتياطية + تدوين `fastboot getvar all` وقائمة `by-name` الفعلية | ☐ |
| 3 | روت Magisk (باتش `init_boot.img` ← فلش على `init_boot`) — **الطريقة موثقة في [docs/ROOT.md](docs/ROOT.md)** | ✅ بحث |
| 4 | Custom Recovery — **OrangeFox كأساس** (وصفة مخصصة 100% في [docs/RECOVERY-BUILD.md](docs/RECOVERY-BUILD.md)) | ✅ قرار |
| 5 | كيرنل مخصص 6.6.58 (GKI android15-6.6) + AnyKernel3 | ☐ |

---

## 📚 المصادر المعتمدة

- **XDA Hub**: [Information, code/sources — Redmi (Note) 15(C) Series](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/) — بوستنا: [post-90847731](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-4#post-90847731)
- **مصدر الكيرنل الرسمي**: [MiCode/Xiaomi_Kernel_OpenSource — فرع `dew-v-oss`](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) (Linux **6.6.58**)
- **الفيرموير الرسمي**: [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) — فاستبوت dew `OS2.0.217.0.VBNMIXM` (7.3GB)
- **تحذير إنعاش**: Unbricking = Unknown على dew — SBC+SLA+DAA شغالين، مفيش حل مضمون للطوب. **خليك دايماً عند قاعدة: نسخة احتياطية قبل أي فلش.**

## 👑 المطور المرتبط بالمشروع (PTX64)

شغلنا كله مبني على منقوصات وصور وأعمال **[PTX64](https://github.com/PTX64)** — المطور اللي فكك فيرموير dew كامل ونشر الـ device dumps والـ fstab والـ DTB والموديولات وأعطى على XDA تعليمات الروت المعتمدة هنا ([post-90578841](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90578841)):

- ريبو الجهاز بتاعه: **[PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew)** — فرع `dew_global_images_OS2_0_217_0_VBNMIXM` = **نسختنا حرفياً**
- **تم الربط معه رسمياً**: [Issue #1 — dew workspace link](https://github.com/PTX64/android_device_xiaomi_dew/issues) — هنحدث نتائجنا (روت/ريكفري/كيرنل) هناك علشان يرجعنا للـ Hub الثريد لو نجحوا

### شكر للأعضاء اللي بنينا على شغلهم كمان
| المطور | المساهمة |
|---|---|
| [kmoell](https://github.com/kmoell/dew-fox) | صورة OrangeFox R12.0 A15 الجاهزة — [مربوط بمشروعنا](https://github.com/kmoell/dew-fox/issues) |
| [linastorvaldz](https://github.com/linastorvaldz/recovery_xiaomi_dew) | شجرة الريكفري الكاملة — [مربوط بمشروعنا](https://github.com/linastorvaldz/recovery_xiaomi_dew/issues) |
| [plrine](https://github.com/plrine/android_device_xiaomi_dew) | أحدث شجرة جهاز + vendor + kernel prebuilt |
| [verdenrot-byte](https://github.com/verdenrot-byte/android_device_xiaomi_dew) | شجرة جهاز (⭐ الأكثر تفاعل) |
| [0xra0](https://github.com/0xra0/Dew_Kernel) | سابقة BakaSU + SUSFS على عائلة dew |
| NOSS8 (XDA moderator) | تأكيد طريقة الروت وتحذيرات مطابقة النسخة |
| طاقم [mt6768-devs](https://github.com/mt6768-devs) | شجرة LineageOS WIP للشريحة

---

## 📂 هيكل الريبو

```
docs/MASTER-PLAN.md   ← ⭐ الخطة الشاملة للنجاح (مراحل + بوابات تحقق + طوارئ + قواعد انضباط)
docs/ROOT.md          ← طريقة الروت الصحيحة الموثقة (Magisk على init_boot)
docs/FLASH-GUIDE.md   ← إجابة سؤال الفلاش الصحيح (boot/init_boot/vendor_boot/vbmeta)
docs/PARTITIONS.md    ← خريطة الأقسام بالتفصيل والأحجام
docs/RECOVERY.md      ← ليه مفيش recovery.img وإزاي نعمل ريكفري مخصص
docs/KERNEL.md        ← خطة الكيرنل المخصص (GKI 6.6.58)
docs/ECOSYSTEM.md     ← نظام POCO C85/dew البيئي: ريبوهات جاهزة + خريطة العايلة + MTK vs Snapdragon
docs/RECOVERY-BUILD.md← قرار OrangeFox + وصفة الريكفري المخصصة 100% لـ OS2.0.217.0.VBNMIXM
docs/PLAN.md          ← خطوات يوم الفتح (الثلاثاء) بالترتيب
scripts/              ← سكربتات الفلاش + النسخ الذهبي dd + الاسترجاع الطارئ
```
