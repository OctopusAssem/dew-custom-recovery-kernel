# Custom Kernel — خطة الكيرنل المخصص لـ dew

## مصدر الكيرنل الرسمي (مفتوح من شاومي)
- **[MiCode/Xiaomi_Kernel_OpenSource — فرع `dew-v-oss`](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss)**
- النسخة: **Linux 6.6.58** — GKI **android15-6.6**

## فهم البنية أولاً (مهم جداً على GKI)

الجهاز GKI 2.0 → الكيرنل في `boot` **مفصول** عن موديولات الهاردوير في `vendor_boot`:

```
boot:       GKI kernel (14.5 MB) — core kernel بس
vendor_boot: ~140 موديول .ko — كل درايفرات MTK (display, charger, mmc, usb...)
             modules.dep / modules.load تحكم التحميل
```

### العواقب على الكيرنل المخصص:
1. **لازم يبقى GKI 6.6 (android15-6.6)** بنفس الـ KMI — أي كيرنل مخصص يُبنى من سورس `android15-6.6` (مش 5.10 ولا 6.1) وإلا الموديولات مش هتحمّل.
2. **موديولات الهاردوير هتفضل بتاعة شاومي** (من vendor_boot) — الكيرنل المخصص بيغيّر الـ core kernel (جدولة، أندركلوك/أوفركلوك خفيف، ion/ رموز، ضغط، بواقي افتراضية…).
3. **تعديل الموديولات نفسها** ممكن لاحقاً بإعادة بنائها من سورس MiCode ضد كيرنلنا الجديد (مرحلة متقدمة).
4. التعديلات الـ **defconfig**: كونفج الكيرنل المستخرج من الجهاز نفسه (`/proc/config.gz` بعد الروت) — ده المرجع، مش كونفج جينيريك.

## خطة البناء
1. [ ] بعد الروت: `adb shell cat /proc/config.gz > config.gz` (الكونفج الفعلي)
2. [ ] كج الكيرنل: `git clone https://github.com/MiCode/Xiaomi_Kernel_OpenSource -b dew-v-oss` (+ إضافة GKI إن لزم)
3. [ ] البناء: `make ARCH=arm64 dew_defconfig` ثم تعديلاتنا
4. [ ] التعبئة: **AnyKernel3** (نفس الأداة اللي اتعودنا عليها — zip بيتفلش من الريكفري أو بجهاز tree للـ boot)
5. [ ] أول اختبار: `fastboot boot kernel.img` لو اتبنت كصورة boot كاملة (كيرنل + رامديسك فارغ v4) — بدون فلش
6. [ ] الفلش النهائي: `fastboot flash boot boot_custom.img`

## مقارنة بتجربة rosemary (التليفون التاني)
- rosemary: كيرنل MTK 4.19/5.10 تقليدي — الكيرنل كله في boot ببساطة.
- dew: **GKI 6.6 + VABC + فصل الموديولات** — أصعب خطوة واحدة (نفس الـ KMI)، وأسهل في مرحلة تانية (موديولات جاهزة من الشاومي بتفصل مع أي كيرنل متوافق).
- **تحذير متكرر من rosemary ينطبق هنا حرفياً**: نسخة احتياطية كاملة قبل أي فلش، وممنوع أي أداة "keep data" غيروها.

## مصادر إضافية
- [فيرموير dew الرسمي](https://mifirm.net/model/dew.ttt#global) (preloader/lk/vbmeta للطوارئ)
- [PTX64 dew](https://github.com/PTX64/android_device_xiaomi_dew) — صور منفكة جاهزة للمطابقة
- [XDA Hub](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/) — تجارب أجهزة العايلة نفسها (kunzite 6.6.x أيضاً)
