# Redmi 15C / POCO C85 (dew) — Custom Recovery & Kernel Workshop
> **🇪🇬 العربية** | [🇬🇧 English](README.en.md)

> ورشة عمل خاصة بجهاز **Redmi 15C (dew)** لعمل **Recovery مخصص** و**كيرنل مخصص** — والبقاء على أندرويد 15 (بدون تحديثات OTA).

> 🔒 **إغلاق المشروع (10 ديسمبر):** مسار استبدال كيرنل boot.img اتشيفن للأبد (v0.2 النقية بنفس اللوب). المشروع اكتمل بمسار معاكس: **روت LKM عبر init_boot + SUSFS كموديول + مانجر مقنّع — 100% بدون كشف، صفر bootloop** — الكل في 👉 [dew-lkm-susfs](https://github.com/OctopusAssem/dew-lkm-susfs) · [ريليز MiuiSystem](https://github.com/OctopusAssem/MiuiSystem/releases/tag/v1.0.1-miui). النسخة الذهبية وأرشيف التقسيمات هنا يفضلوا مرجع.

> 🦊 **عايز الريكفري الجاهز دلوقتي؟** [دليل التركيب الكامل بالعربي — OrangeFox R12.0 (A15)](docs/READY-RECOVERY.md) — تحميل مباشر + أوامر جاهزة + رجوع للستوك.


---

## 📱 الجهاز (من تحليل الصورتين المعتمدتين)

| البند | القيمة |
|---|---|
| الجهاز | REDMI 15C |
| الموديل | **25078RA3EA** (جلوبال) |
| الكود نيم | **dew** (الجهاز + البورد) |
| المعالج | MediaTek Helio G81 Ultra — **mt6768** |
| النظام الحالي | **HyperOS 2.0.204.0.VBNMIXM** (تايوان) — اتغير عن الجلوبال 217 بعد فتح البوتلودر |
| نسخة أندرويد | **15** (AP3A.240905.015.A2) — Security 2025-12-01 |
| البوتلودر | ✅ **مفتوح رسمياً** (Mi Unlock CN + UltraSurf) — 9 ديسمبر 2026 |
| شريحة الذاكرة | LPDDR4X CXMT + eMMC |

**قرار معتمد: مفيش تحديث أندرويد.** البقاء على تايوان `OS2.0.204.0.VBNTWXM` — ممنوع نهائياً فلاش أي ملف من باكدج الجلوبال 217.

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
| 5 | كيرنل مخصص (GKI `android15-6.6` = 6.6.89-ab13771415-4k، صفحة 4K) + BakaSU + SUSFS — خط بناء CI كامل على GitHub Actions، أول صورة اتبنت (ABI_OK) وأول اختبار فلاش اعمل لوب — **التشخيص جارٍ بسلّم درجات** (تفاصيل في [docs/STATUS.md](docs/STATUS.md)) | 🔄 جارية |

---

## 🦊 الكاستم ريكافري (Custom Recovery) — الوضع والتعليمات

الجهاز **مفيهوش قسم `recovery` مستقل خالص** — وضع الريكفري بيتجمع وقت الإقلاع من `boot` (الكيرنل) + `vendor_boot` (الرامديسك والموارد). عشان كده الريكفري المخصص بيتفلاش على **`vendor_boot`** — وفلاش `recovery` هيفشل (`partition 'recovery' not found`).

### الوضع الحالي
- **OrangeFox R12.0 A15 غير الرسمية** من [kmoell/dew-fox](https://github.com/kmoell/dew-fox): **متختبرة على الجهاز بنجاح 100%** (إقلاع + تاتش + قوائم) ثم رجّعنا الستوك بنفس الطريقة — ✅ 9 ديسمبر 2026.
- الوصفة الكاملة لبناء نسخة خاصة بينا (من شجرة [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) المطابقة بايت-بايت للفيرموير): [docs/RECOVERY-BUILD.md](docs/RECOVERY-BUILD.md).

### التعليمات — تركيب الريكفري المخصص
```bash
# 0) متطلبات: بوتلودر مفتوح + نسخة dd ذهبية + شحن ≥ 30%
md5sum fox.img            # طابق الـ md5 الموثق قبل أي فلش
fastboot devices          # لازم يشوف الجهاز الأول

# 1) الفلاش على vendor_boot (مش recovery!)
fastboot flash vendor_boot fox.img

# 2) الدخول للريكفري
fastboot reboot recovery        # أو: صوت+ + باور من الجهاز المطفي

# 3) الرجوع للستوك فوراً (من فولدر النسخة الذهبية dew-stock/):
fastboot flash vendor_boot vendor_boot_a.img
```

### قواعد أمان الريكفري
1. **قبل أي فلش:** النسخة الذهبية لازمة — عملناها بـ `scripts/dew-golden.sh` (ok=66/skip=4/fail=0) و`vendor_boot_a.img` محفوظة على الكمبيوتر + الهارد الخارجي.
2. ملفات من **نفس الفيرموير الحالي** فقط (تايوان `OS2.0.204.0.VBNTWXM`) — أي ملف جاي من الجلوبال 217 **ممنوع نهائياً**.
3. bootloop بعد الفلاش = إرجاع **نفس القسم المفلوش فقط** من النسخة الذهبية — لا MiFlash ولا clean-all.
4. لحد ما نبني نسختنا الخاصة: نستخدم صورة kmoell كما هي (المطابقة البايت-بايت القديمة كانت ضد 217 — هنعيد التحقق من fstab/DTB ضد 204 قبل أي اعتماد).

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
docs/MODVERSIONS.md    ← حائط MODVERSIONS (توقيعات CRC) وحل التثبيت — قلب مشكلة GKI
docs/PLAN.md          ← خطوات يوم الفتح (الثلاثاء) بالترتيب
scripts/kernel_ci_build.py ← ⭐ خط بناء الكيرنل كامل على GitHub Actions (AOSP/MiCode + BakaSU/SUSFS + pinning)
kbuild/               ← ملفات خط البناء: ترويسة الاستوك، باتشات، كونفج الجهاز، قائمة الرموز
scripts/              ← سكربتات الفلاش + النسخ الذهبي dd + الاسترجاع الطارئ
```
