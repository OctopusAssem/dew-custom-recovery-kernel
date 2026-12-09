# KERNEL-CONFIG-NOTES — كونفج الجهاز الفعلي (تحليل config.gz)
> مستخرج من `/proc/config.gz` للجهاز (9 ديسمبر 2026).

## النقاط الحرجة للبناء (المرحلة 4)

| البند | القيمة الفعلية | التأثير |
|---|---|---|
| صفحة الذاكرة | `CONFIG_ARM64_PAGE_SHIFT=12` → **4KB** | لازم 4K — كيرنل 16K مش هيقلع خالص |
| LOCALVERSION | `-4k` + `LOCALVERSION_AUTO` | نفس صيغة التسمية الرسمية |
| LTO | `CONFIG_LTO_NONE=y` (بدون LTO) | مبني بدون LTO — KCFI بدون LTO |
| CFI | `CONFIG_CFI_CLANG=y` (KCFI) | البناء بـ clang حديث |
| MODVERSIONS | `y` + `MODULE_SIG` + `MODULE_SIG_PROTECT` | vendor modules بتتفحص CRC/توقيع — قاعدة KMI android15-6.6 |
| KPROBES | `y` | متاح لو احتجناه |
| KSU/SUSFS | مش موجودين (متوقع) | هنضيفهم في بنائنا |

## الكيرنل الشغال (المصدر الحقيقي)
`6.6.89-android15-8-g5a0ffb447c1d-ab13771415-4k` — GKI من AOSP `android15-6.6`
(سورس MiCode dew-v-oss أقدم — 6.6.58 — مرجع device-config بس).

## اختصار مؤكد (9 ديسمبر): GKID Prebuilt
كيرنل GKI جاهز **BakaSU + SUSFS** من `ahmed-alnassif/GKID-Kernels` release `v26.10.25-r663`:
- `GKID-BakaSU+SuSFS-v26.10.25-r663-6.6.144.zip` — اتأكدنا من داخل الـ Image المضمّن (IKCONFIG):
  - `CONFIG_ARM64_PAGE_SHIFT=12` ✅ (4K = جهازنا)
  - `CONFIG_KSU=y` + كامل مجموعة SUSFS (SUS_PATH/SUS_MOUNT/SUS_KSTAT/SPOOF_UNAME/...) ✅
  - KMI = android15-6.6 (نفس KMI جهازنا — وعد GKI: موديولات الـ vendor بتشتغل على أي 6.6.x بنفس الـ KMI)
  - سابقة العايلة: 0xra0/Dew_Kernel (BakaSU+SUSFS على 6.6.118) شغال على أجهزة dew
- مدير الجهاز: `ReSukiSU v4.2.0-rc3` arm64 APK من `Baka-SU/BakaSU` releases
- الاختبار: `fastboot boot` من الرام (صفر كتابة) قبل أي فلش — ولو الرام اترفض: فلش boot ثم إرجاع فوري من النسخة الذهبية

## ملاحظة أدوات (اتعلمت بالغلط)
`adb shell su -c "cat ..."` بيبوظ الملفات الثنائية (LF→CRLF) — للثنائي استخدم **`adb exec-out`**.
config.gz وصلت متباظة (153 CRLF) واتصلحت محلياً — الديكومبريس نجح وCRC سليم (7,744 سطر).
