# Custom Kernel — الهدف النهائي: كيرنل ReSukiSU (BakaSU) + SUSFS لـ dew
> **🇪🇬 العربية** | [🇬🇧 English](en/KERNEL.md)

> **تحديث 6 ديسمبر 2026 — الهدف اتحدد نهائياً:**
> كيرنل مخصص يحتوي **ReSukiSU** (الاسم الجديد: **BakaSU** — [ReSukiSU/ReSukiSU](https://github.com/ReSukiSU/ReSukiSU)) على مستوى الكيرنل، و**يخدم SUSFS** (sukiSU-ultra susfs integration) — نفس الستاك اللي اشتغل عندك على rosemary، بنجاح.

---

## 1) ليه KSU + SUSFS؟

- **ReSukiSU/BakaSU** = فرع KernelSU بروت على مستوى الكيرنل (kernel-based su) — أوف المخفية والاستقرار من روت التطبيقات
- **SUSFS** = طبقة kernel-side لإخفاء آثار الروت (filesystem/shell namespace) — **لازم باتشات كيرنل** — من غيرها مفيش إخفاء فعلي ضد كاشف الـ root
- التركيبة المعتمدة: **كيرنل فيه CONFIG_KSU + باتشات susfs + مدير BakaSU** — وده بالضبط اللي نجح على جهاز العايلة:

> **سابقة مثبتة على العايلة نفسها** — [0xra0/Dew_Kernel](https://github.com/0xra0/Dew_Kernel): كيرنل **BakaSU + SUSFS v2.3.0 على GKI 6.6.118** لجهاز dew العائلة (بناء EEA أندرويد 16)، معبأ AnyKernel3 وبيعمل فلش على slot الـ boot — اشتغل فعلاً. يعني الطريقة **مثبتة على عائلة dew** — هنطبقها على نسختنا (أندرويد 15 / 6.6.58).

## 2) القيود التقنية على dew (مفيش تغيير هنا)

| البند | القيمة | التأثير على البناء |
|---|---|---|
| KMI | **android15-6.6** | الكيرنل لازم يبنى من سورس `android15-6.6` — الـ sublevel (58 أو أعلى 6.6.x) ممكن يتزحزح زي ما عمل 0xra0 (118)، الـ KMI نفسه ثابت |
| مصدر شاومي | [MiCode dew-v-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) (6.6.58) | منه: defconfig + dtb + أي تعديلات device-specific |
| الرامديسك | **فارغ** في boot | الكيرنل بس اللي بيتفلش — AnyKernel3 يعدّل boot ويحط Image |
| الموديولات | ~140 `.ko` في vendor_boot (+vendor_dlkm/system_dlkm) | بتقوم من الجهاز نفسه — الكيرنل الجديد لازم يحافظ على توافق رموز الـ KMI (symbol list) |
| Header | v4 | تعليب AnyKernel3 حديث |

## 3) خط البناء (مرحلة 4 في MASTER-PLAN)

1. **الأساس:** سورس GKI `android15-6.6` (aosp) — مع دمج تعديلات MiCode dew-v-oss لو لزم
2. **الباتشات:**
   - susfs (آخر إصدار — سابقة العايلة: v2.3.0)
   - ReSukiSU/BakaSU kernel driver (`CONFIG_KSU` + مسار susfs integration — الرِيبو فيه feature flag للـ susfs)
3. **الكونفج:** `config.gz` الحقيقي من الجهاز (بعد الروت) + تفعيل `CONFIG_KSU` + خيارات susfs
4. **التعليب:** AnyKernel3 → zip أو boot_custom.img (header v4)
5. **الاختبار الصفراوي:** `fastboot boot boot_custom.img` (من الرام — صفر كتابة) → يوم تشغيل كامل → ساعتها `fastboot flash boot`
6. **المدير:** تطبيق BakaSU manager (نسخة spoof — عندك ريسبتها جاهزة من مشروع rosemary)

## 4) ملاحظات من تجربة rosemary (تنطبق حرفياً)

- بناء الكيرنل كله في السحابة (GitHub Actions) — مش محلي
- **mexist القاعدة الذهبية:** نسخة dd الذهبية (MASTER-PLAN مرحلة 2) قبل أول فلش كيرنل — لو أي حاجة اتقلبت، إرجاع `boot.img` الأصلية من `dew-stock/` = دقيقتين
- الـ manager spoof recipe والـ nightly source موثقين في ملفات المشروع (manager_spoof_build_recipe.md / resukisu_nightly_update_source.md) — بيتحلوا لما نوصل للمرحلة دي
- **ممنوع OTA نهائياً** — الكيرنل المخصص + SUSFS هيتبنوا على **`OS2.0.204.0.VBNTWXM`** (الفيرموير الحالي بعد الفك — تحديث 9 ديسمبر) — أي تحديث هيرمي كل حاجة
- **قبل البناء:** ✅ اتقريت 9 ديسمبر 2026 من الجهاز نفسه: **`6.6.89-android15-8-g5a0ffb447c1d-ab13771415-4k`** — يعني الكيرنل المُشحن GKI من AOSP `android15-6.6` بـ sublevel 89 وصفحة **4K** (مش 16K). قاعدة البناء اتعدلت: الأساس = AOSP `android15-6.6` عند نقطة مطابقة للـ ABI (نسخة `ab13771415` لو متاحة)، وMiCode dew-v-oss (6.6.58) مصدر device-config بس — مش سورس البناء. أي اختلاف sublevel بيتحكم فيه الاختبار `fastboot boot`

## 5) المراجع الخاصة بالكيرنل

- [ReSukiSU/ReSukiSU (BakaSU)](https://github.com/ReSukiSU/ReSukiSU) — آخر إصدار v4.2.0-rc3 — دعم GKI + susfs في الـ README
- [0xra0/Dew_Kernel](https://github.com/0xra0/Dew_Kernel) — **السابقة المثبتة** على عائلة dew: BakaSU + SUSFS + GKI 6.6 + AnyKernel3
- [MiCode dew-v-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) — الكيرنل الرسمي (6.6.58)
- [plrine/android_device_xiaomi_dew-kernel](https://github.com/plrine/android_device_xiaomi_dew-kernel) — prebuilt Image + dtb + vendor_dlkm/system_dlkm (مرجع شكل البناء الصحيح)
- وثائق KernelSU/SUSFS الرسمية (عبر رِيبو BakaSU)
