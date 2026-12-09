# 🛡️ MASTER PLAN — خطة النجاح الشاملة (dew · Redmi 15C 25078RA3EA)
> **🇪🇬 العربية** | [🇬🇧 English](en/MASTER-PLAN.md)

> **التصميم مبني على قاعدة واحدة:** في أي لحظة من المشروع، لازم يكون عندك طريق رجوع مُجهز ومُختبر للجهاز السليم. مفيش ولا خطوة هنا "بدون رجوع".
> **بلا اختبار نقطة، بلا فتح جهاز، بلا أدوات مثبتة على الأجهزة** — كل شيء يتم برمجيًا (Mi Unlock + fastboot + Magisk + OrangeFox).
> آخر تحديث: **9 ديسمبر 2026** — ✅ البوتلودر اتفتح رسمياً (كما هو متفق عليه). الفيرموير الحالي على الجهاز: **`OS2.0.204.0.VBNTWXM` (تايوان)** — مش الجلوبال 217 اللي الخطة كانت مبنية عليه. الوضع الحالي: **المرحلة 2 (الروت + النسخة الذهبية)** — تفاصيل الفرق في [STATUS.md](STATUS.md).

---

## 📐 مبدأ الأمان (ليه الخطة دي محكمة)

| المستوى | الحماية |
|---|---|
| 1. البيانات الشخصية | نسخة كاملة على الكمبيوتر **قبل** فتح البوتلودر (الفتح بيفرمت الجهاز) |
| 2. صور الإقلاع الحرجة | `init_boot` + `boot` + `vendor_boot` + `vbmeta` الأصلية منزّلة ومتحقق منها **النهاردة** (قبل أي ضغط) |
| 3. الفيرموير الكامل | فاستبوت روم `OS2.0.217.0.VBNMIXM` (7.3GB) على الكمبيوتر — ده خط الإنجالة الأقصى لأي خلل إقلاع |
| 4. نسخ الأقسام الفعلية | بعد الروت: `dd` لكل الأقسام (عدا userdata) على الكمبيوتر + SD — خريطة حقيقية من **جهازك أنت** |
| 5. الاختبار بدون فلش | أي كيرنل/تعديل يُجرّب الأول بـ `fastboot boot` (من الرام — مفيش كتابة على الجهاز خالص) |
| 6. الانضباط | بوابات تحقق قبل كل مرحلة — لو بوابة فشلت = توقف، مفيش "خلينا نجرب" |

**أقصى خطر متبقي (لا يمكن إلغاؤه برمجيًا):** انقطاع كابل أثناء كتابة قسم حرج (ثوانٍ معدودة لكل قسم). لهذا فيه قواعد انضباط صارمة في §7 — هي اللي بتحوّل الخطر ده لشيء شبه صفر عمليًا.

---

## المرحلة 0 — اليوم (الحد والاثنين): التجهيز الكامل

### 0.1 تنزيل وتجهيز الملفات
- [ ] **فاستبوت روم dew `dew_tw_global_images_OS2.0.204.0.VBNTWXM_15.0`** (5.2GB) من [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) → فك الضغط → خد منه فوراً:
  - ⚠️ **تحديث 9 ديسمبر:** الجهاز دلوقتي على **TW 2.0.204** — ملفات `OS2.0.217.0.VBNMIXM` الجلوبال القديمة بقت **غلط** لجهازك وممنوع فلشها (اختلاف نسخة/ريجيون = bootloop). كل ملفات `dew-stock/` تطلع من الباكدج التايواني ده فقط.
  - `images/init_boot.img` ⭐ (قلب مشروع الروت)
  - `images/boot.img` + `images/vendor_boot.img` + `images/vbmeta.img` (و`vbmeta_system.img` لو موجود)
  - احفظهم في فولدر `dew-stock/` على الكمبيوتر + نسخة تانية على SD/فلاشة
- [ ] **Magisk APK** آخر إصدار: [github.com/topjohnwu/Magisk/releases](https://github.com/topjohnwu/Magisk/releases)
- [ ] **OrangeFox R12.0 A15** (جاهزة — ماتنفلشش دلوقتي): [kmoell/dew-fox release](https://github.com/kmoell/dew-fox/releases) — `OrangeFox-R12.0_A15-Unofficial-dew.img`
  - تحقق: `md5sum` = `8aef0b5138882d6eb3090deaab5bf7cf`
- [ ] **platform-tools** آخر إصدار (adb + fastboot) على الويندوز
- [ ] **Mi Unlock Tool** (نفس أداة CN `7.6.727.43` اللي اشتغلت معاك + UltraSurf VPN زي المرة)
- [ ] نسخة تانية من كل الملفات الحرجة على تخزين خارجي

### 0.2 تجهيز الجهاز (قبل الفتح)
- [ ] شحن ≥ 80%
- [ ] **متغيرش السيم، متسجلش خروج من حساب Mi، متعملش فورمات** — لحد ما الفك يخلص (البايند شغال والانتظار 72 ساعة ماشية)
- [ ] تأكيد النسخة من الإعدادات: عن الجهاز → OS version = **`2.0.204.0.VBNTWXM`** (النسخة المركبة فعلاً بعد الفك) + سجّل **Kernel version** من Detailed info and specs — هنحتاجها قبل مرحلة الكيرنل

### 0.3 نسخ البيانات الشخصية (الأهم — الفتح بيمسح كل حاجة)
- [ ] صور/فيديو/ملفات → كابل USB → كوبي كامل للكمبيوتر (الـ 68GB المستخدمة)
- [ ] WhatsApp: إعداد نسخة + تصدير المحادثات بدون Google Drive (الملف المحلي) + **مفتاح التشفير 64 رقم** لو مفعل النسخ المشفرة
- [ ] Authenticator/2FA: تصدير حسابات Google Authenticator أو ملاحظة البديل
- [ ] جهات الاتصال → مزامنة Google
- [ ] SMS/سجل المكالمات: تطبيق نسخ احتياطي → ملف على الكمبيوتر
- [ ] قايمة التطبيقات المهمة (سكرين شوت من درج التطبيقات) — للتثبيت من جديد
- [ ] ✅ **بوابة 0.3:** افتح الكمبيوتر وشوف النسخة بنفسك — لو مش متأكد، كرر. متعديش للثلاثاء وأنت مش متأكد.

---

## المرحلة 1 — الثلاثاء مساءً: فتح البوتلودر (رسمي 100%)

> الفتحة الرسمية هي الطريقة الوحيدة المدعومة على dew (NOSS8: "This device is global, unlocking is always possible"). الفتح **هيمسح الداتا** — ده مقصود ومعروف.

1. [ ] البيانات متأكدة من §0.3 ✅
2. [ ] شغّل UltraSurf VPN → شغّل Mi Unlock Tool (CN) → سجّل بنفس حساب Mi المرتبط
3. [ ] الأداة هتلاقي الانتظار خلص → **Unlock** → الجهاز هيعمل فورمات ويقلع
4. [ ] إعداد أولي سريع: اربط Wi-Fi، دخول حساب Google (من غير استعادة كاملة دلوقتي)، تخطي الاستعادة لحد ما نخلص المرحلة 2
5. [ ] فوراً بعد الإعداد:
   - إعدادات → عن الجهاز → اضغط 7 على رقم البناء → خيارات المطور
   - **USB debugging: ON** + **OEM unlocking: ON** (لو طلب)
   - إعدادات → عن الجهاز → تحديث النظام → ⚙️ → **إيقاف التنزيل التلقائي**
   - خيارات المطور → **Auto system updates: OFF**
6. [ ] التحقق من الفتح:
   ```bash
   adb reboot bootloader
   fastboot oem device-info          # unlocked: yes
   fastboot getvar all 2>&1 | tee getvar-all.txt
   fastboot reboot
   adb wait-for-device && adb shell ls -l /dev/block/by-name > by-name.txt
   ```
7. [ ] ارفع `getvar-all.txt` + `by-name.txt` في فولدر `dumps/` في الريبو (توثيق نهائي لخريطة الأقسام)
8. [ ] ✅ **بوابة 1:** `unlocked: yes` + الجهاز قاعد على النظام عادي + `by-name.txt` فيها أقسام `boot/init_boot/vendor_boot/super` — لو أي سطر من دول ناقص: **قف وابعت اللوج في الشات قبل أي خطوة.**

---

## المرحلة 2 — الثلاثاء بالليل: الروت + النسخة الذهبية

> التفاصيل الكاملة والمصادر: [ROOT.md](ROOT.md)

1. [ ] انقل `dew-stock/init_boot.img` للموبايل → ثبّت Magisk APK
2. [ ] Magisk → **Install → Patch firmware / image** → اختار `init_boot.img` → النتيجة `magisk_patched-*.img` في Download
3. [ ] سحب وفلاش:
   ```bash
   adb pull /sdcard/Download/magisk_patched-*.img .
   adb reboot bootloader
   fastboot devices        # لازم يظهر قبل ما تكمّل — مفيش فلش بدون سطر التحقق ده
   fastboot flash init_boot magisk_patched-*.img
   fastboot reboot
   ```
   ❗ القسم هو `init_boot` — **مش boot** (رامديسك الجهاز ساكن فيه، وboot نفسه مالوش رامديسك أصلاً)
4. [ ] بعد الإقلاع: افتح Magisk → هيطلب **Environment fix** → موافق → إعادة تشغيل
5. [ ] التحقق: `adb shell su -c id` → `uid=0(root)`
6. [ ] **النسخة الذهبية (dd كامل للأقسام الفعلية من جهازك):**
   ```bash
   bash scripts/dd-backup.sh        # هينسخ كل الأقسام (عدا userdata) لـ /sdcard/dew-backup ثم يسحبهم للكمبيوتر
   ```
   - انقل الفولدر الناتج للكمبيوتر + نسخة على SD
   - ده خط الأمان #4 من الجدول — بديل وصورة حقيقية عن حالة جهازك بالظبط (nvram/persist/seccfg/metadata…)
7. [ ] ✅ **بوابة 2:** روت شغال + نسخة dd موجودة في مكانين. لو الروت فشل (bootloop): راجع [ROOT.md §الطوارئ](ROOT.md) — إرجاع `init_boot.img` الأصلية فقط — **متلمسش حاجة تانية.**

---

## المرحلة 3 — بعد يومين استقرار: الريكفري المخصص

> الخطة: نختبر الصورة الجاهزة (OrangeFox A15) ونرجّع الستوك — بدون ما نغير حالة التشغيل اليومي.

1. [ ] تحقق md5 لـ `OrangeFox-R12.0_A15-Unofficial-dew.img` = `8aef0b5138882d6eb3090deaab5bf7cf`
2. [ ] فلاش على vendor_boot:
   ```bash
   adb reboot bootloader
   fastboot flash vendor_boot OrangeFox-R12.0_A15-Unofficial-dew.img
   fastboot reboot recovery
   ```
3. [ ] جوة الريكفري اختبر: التاتش شغال؟ ← لو التاتش معلق: احذف باسورد الشاشة (لو من النظام الأول) أو امسك Vol+ وVol− مع بعض
4. [ ] **Backup كامل من الريكفري** (Storage: SD) — boot/vendor_boot/data/…
5. [ ] إرجاع الستوك (التشغيل اليومي يفضل نظيف):
   ```bash
   fastboot flash vendor_boot vendor_boot.img    # الأصلية من dew-stock/
   fastboot reboot
   ```
6. [ ] التأكد إن النظام قاعد عادي
7. [ ] ✅ **بوابة 3:** جربت ريكفري حقيقي + عملت بيك باك أب + رجّعت الستوك — معناها عندك صندوق إنقاذ جاهز لأي مرحلة جاية.
   - **بديل:** لو عايز الريكفري دايم موجود — سيبه بدل الإرجاع (اختيارك)، بس يوم ما تحب تعمل تحديث رسمي شكلي ستبتدى ترجّع الستوك الأول.

---

## المرحلة 4 — الأسبوع القادم: الكيرنل المخصص

> التفاصيل: [KERNEL.md](KERNEL.md)

1. [ ] سحب الكونفج الفعلي: `adb shell su -c 'cat /proc/config.gz' > config.gz`
2. [ ] كج الكيرنل: `git clone https://github.com/MiCode/Xiaomi_Kernel_OpenSource -b dew-v-oss` (6.6.58 — android15-6.6)
3. [ ] البناء بـ clang (AOSP toolchain) + تعديلات محافظة أولًا
4. [ ] تعليب AnyKernel3 → توليد `boot_custom.img` (header v4، كيرنل + رامديسك فارغ)
5. [ ] **الاختبار الصفراوي-الخطر:**
   ```bash
   adb reboot bootloader
   fastboot boot boot_custom.img      # بيقوم من الرام — مفيش كتابة على الجهاز نهائيًا
   ```
   - الجهاز قعد على النظام؟ ممتاز. اتعلق/bootloop؟ **إعادة تشغيل عادية = رجعت للستوك فوراً** (مفيش فلش حصل أصلًا).
6. [ ] بعد نجاح الاختبار + يوم تشغيل بـ fastboot boot: `fastboot flash boot boot_custom.img` — وخد بالك إن `dew-stock/boot.img` جاهز للأرجاع.
7. [ ] ✅ **بوابة 4:** كيرنل مخصص شغال + ساعة تشغيل بدون ريستارت عشوائي.

---

## §7 قواعد الانضباط (اللي بتمنع الخطأ غير المقصود)

هي نفسها في كل مرحلة — مفيش استثناء:

1. **قبل أي أمر فلش:** `fastboot devices` ظهر؟ + اسم القسم المكتوب في الأمر = القسم اللي في الخطة حرفياً؟ (مسح بصري للسطر قبل Enter)
2. **مفيش فلش بدون ملف متحقق منه** — md5/sha256 للصورة قبل الفلاش (السكربتات بتاعتها تحت بتعمل ده)
3. **الشحن ≥ 30%** قبل أي جلسة فلاش
4. **كابلين بيانات أصليين جاهزين** — لو أي فلش وقع في النص: **متسحش الكابل بالعصبية** — استنى 30 ثانية الأول (غالباً بيكمل)، وبعدين لو مؤكد إنه انقطع: اتبع [§8]
5. **الكمبيوتر:** مفيش تحديث ويندوز معلق، مفيش USB suspend (خيارات الطاقة → USB selective suspend = Disabled)، مفيش برامج تانية شغالة أثناء الفلاش، منفذ USB خلفي مباشر (مش هاب)
6. **ممنوع نهائيًا:**
   - ❌ `fastboot flash recovery …` — القسم مش موجود (مفصل في FLASH-GUIDE)
   - ❌ فلش أي صورة لـ **tornado/5G** أو لأندرويد 16 (OS3.x) — عائلة غلط
   - ❌ فلش أقسام super/الديناميكية من وضع البوتلودر
   - ❌ MiFlash "clean all" كحل لأي مشكلة صغيرة — ده المصرع اللي اتطبق على Vies-peter (أول ما تبوت لوب: إرجاع القسم الواحد المسبب فقط من dew-stock/)
   - ❌ أي صورة معرومة (باتش) جاهزة من حد تاني — باتش Magisk بيتعمل على جهازك فقط
   - ❌ أي OTA/تحديث — انت على أندرويد 15 والمشروع كله مبني على `OS2.0.204.0.VBNTWXM` (محدّث 9 ديسمبر)
7. **لو حصل bootloop بعد أي فلش:** القاعدة واحدة — **إرجاع نفس القسم اللي فلشته للنسخة الأصلية** (كلها في dew-stock/). مفيش أي سيناريو في الخطة دي محتاج أكتر من كده.

---

## §8 خطة الطوارئ الشاملة (إيه اللي يعمل إيه)

| المشكلة | الحل بالترتيب |
|---|---|
| bootloop بعد فلش init_boot (روت) | `fastboot flash init_boot dew-stock/init_boot.img` → reboot |
| bootloop بعد فلش boot (كيرنل) | `fastboot flash boot dew-stock/boot.img` → reboot |
| الجهاز قام مش بيدخل النظام بعد ريكفري | `fastboot flash vendor_boot dew-stock/vendor_boot.img` → reboot |
| مش عارف أنهي قسم السبب | رجّع التلاتة فوق ورا بعض (كلهم صغار ومتأكدين منهم) |
| الأوامر دي مش راضية تشتغل | فاستبوت روم كامل عبر MiFlash **بنسختنا بالظبط** — بس دي أخر نقطة وعلى UPS وكابل سليم — وهخليك بعتلي اللوج هنا الأول |
| الطين بالطين (نظريًا) | استعادة الأقسام من نسخة dd الذهبية (المرحلة 2) — دي نفس ملفات شاومي بالظبط |

---

## §9 المراجع الرسمية المعتمدة

| المرجع | اللينك |
|---|---|
| وثيقة الروت الكاملة (محلي) | [ROOT.md](ROOT.md) |
| إجابة الفلاش الصحيحة (محلي) | [FLASH-GUIDE.md](FLASH-GUIDE.md) |
| خريطة الأقسام (محلي) | [PARTITIONS.md](PARTITIONS.md) |
| نظام POCO C85/dew البيئي (محلي) | [ECOSYSTEM.md](ECOSYSTEM.md) |
| بوست PTX64 (fastboot flash init_boot) | [XDA post-90578841](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90578841) |
| تحذير NOSS8 (تطابق النسخة) | [XDA post-90589552](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90589552) |
| قصة التحذير (الطوب) | نفس الصفحة — post-90579533 → 90580423 |
| وثائق Magisk الرسمية | [topjohnwu.github.io/Magisk/install](https://topjohnwu.github.io/Magisk/install.html) |
| كيرنل شاومي الرسمي | [MiCode dew-v-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) |
| فيرموير dew | [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) |
| Dumps الجهاز | [PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew) |
| OrangeFox الجاهزة | [kmoell/dew-fox](https://github.com/kmoell/dew-fox) |
| شجرة الريكفري | [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) |
| XDA Hub (الثريد الأم) | [Information, code/sources — Redmi (Note) 15(C)](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/) |

---

## الخلاصة (Timeline)

| الوقت | الحدث | البوابة |
|---|---|---|
| **النهاردة + بكرة** | §0 — تنزيل كل الملفات + نسخ البيانات + تجهيز | 0.3 |
| **الثلاثاء مساءً** | §1 — فتح رسمي + توثيق | 1 |
| **الثلاثاء بالليل** | §2 — روت + نسخة dd الذهبية | 2 |
| **الخميس/الجمعة** | §3 — اختبار OrangeFox + رجوع ستوك | 3 |
| **الأسبوع الجاي** | §4 — كيرنل مخصص (fastboot boot الأول) | 4 |

كل مرحلة ليها طريقة رجوع جاهزة ومدفوعة مقدمًا — **مفيش ولا لحظة في الخطة دي يكون فيها الجهاز "في يد الحظ"**.
