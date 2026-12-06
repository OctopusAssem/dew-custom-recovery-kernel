# نظام dew البيئي — POCO C85 = نفس جهازك بالظبط (+ خريطة كل الشغل الجاهز)
> **🇪🇬 العربية** | [🇬🇧 English](en/ECOSYSTEM.md)

> تدقيق 6 ديسمبر 2026. **الجواب المختصر:** POCO C85 (4G) مش "نسخة شبه" — ده **نفس الجهاز حرفياً** بنفس الكود نيم `dew`، نفس شريحة **MTK MT6768** (مش سناب دراجون)، ونفس خريطة الأقسام والكيرنل. الفرق تسويقي فقط (منطقة بيع + لوجو + بناء الفيرموير).

---

## 1) ليه ده مهم لمشروعنا؟

كل شغل الـ community على `dew` يصح لجهازك (Redmi 15C 25078RA3EA) والعكس — شرط واحد: **تطابق بنية الفيرموير** (أندرويد 15 OS2.x = نفس عائلتنا؛ أندرويد 16 OS3.x = بناءات أحدث).

## 2) خريطة الريبوهات الجاهزة (GitHub) — dew 4G

### ريكفري — فيه صورة جاهزة أندرويد 15!
| الريبو | الحالة | الملاحظة |
|---|---|---|
| [kmoell/dew-fox](https://github.com/kmoell/dew-fox) | ✅ **صورة OrangeFox R12.0 جاهزة** (asset: `OrangeFox-R12.0_A15-Unofficial-dew.img` — 65536KB = 64MB vendor_boot بالظبط) | مبنية **A15** — نفس جيلنا. الفلاش: `fastboot flash vendor_boot …` ثم `fastboot reboot recovery`. 10 تحميلات لحد الآن |
| [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) | ✅ شجرة البناء الكاملة (fox-14.1) — أساس الصورة اللي فوق | فيها fstab.mt6768 + DTB + موديولات + bootctrl — دي هي المرجع اللي هنستعمل/نطور منه |
| [kirillfrank234-dev/twrp_dew](https://github.com/kirillfrank234-dev/twrp_dew) | 🌱 شجرة TWRP بدون صور (منشورة على فيرموير OS3.0.305 WBNRUXM — أندرويد 16) | مفيدة كمرجع TWRP فقط |
| [0xra0/Dew_Recovery](https://github.com/0xra0/Dew_Recovery) | ⚠️ OrangeFox تجريبي — **موجه لجهاز العائلة 5G/بناء EEA أندرويد 16 + GSI** — مش لنسختنا | منهجيته ممتازة: `flash only vendor_boot_a` + الاحتفاظ بالأصلي للـ rollback |

### شجرات الجهاز (للتطوير — ROM/ريكفري/كيرنل)
| الريبو | النجوم | الحالة |
|---|---|---|
| [plrine/android_device_xiaomi_dew](https://github.com/plrine/android_device_xiaomi_dew) + [proprietary_vendor](https://github.com/plrine/proprietary_vendor_xiaomi_dew) + [kernel](https://github.com/plrine/android_device_xiaomi_dew-kernel) | 2 | **الأحدث** (نوفمبر 2026) — كامل: DT + vendor blobs + كيرنل prebuilt (فرع lineage-23.2 فيه Image + dtb + dtbo + vendor_dlkm + system_dlkm) |
| [verdenrot-byte/android_device_xiaomi_dew](https://github.com/verdenrot-byte/android_device_xiaomi_dew) | 4 | شجرة كاملة (dtb/dtbo/kernel/rootdir/proprietary-files) |
| [mt6768-devs](https://github.org/mt6768-devs) (org) | — | منظمة مخصصة للشريحة بتاعتك: شجرة LineageOS (WIP) + vendor + kernel prebuilt |
| [XiaomiFirmwareUpdaterReleases/firmware_xiaomi_dew](https://github.com/XiaomiFirmwareUpdaterReleases/firmware_xiaomi_dew) | — | أرشيف فيرموير dew بالريليزات (بديل mifirm) |

**الخلاصة العملية لنا:** مش محتاجين نبني الريكفري من الصفر — نبدأ من صورة OrangeFox A15 الجاهزة (بعد يوم الفتح نختبرها)، ولو احتجنا TWRP أو تعديل نستخدم شجرة linastorvaldz.

## 3) عائلة dew — التنبيه المهم (أي جهاز هو أي واحد؟)

| الجهاز | الكود نيم | الشريحة | نفس جهازك؟ |
|---|---|---|---|
| Redmi 15C 4G | **dew** | MT6768 | ✅ نفسه |
| POCO C85 4G | **dew** | MT6768 | ✅ نفسه (ريبراند) |
| Redmi 15C 5G / 15R 5G / 17C 5G | tornado | MT6835 (Dimensity 6300) | ❌ مختلف — الشجرة والموديولات مختلفة |
| POCO C85 5G | tornado (وبعض الريبوهات بتلخبطه وتكتبه dew) | MT6835 | ❌ مختلف |

⛔ **القاعدة:** قبل ما تجرب أي صورة من النت — اتأكد إنها مكتوب عليها `dew` **4G/MT6768** مش tornado، وإنها مبنية على جيل أندرويد 15 (OS2.x) زي نسختنا. صور الـ 5G أو الـ OS3 ممكن تعمل bootloop.

## 4) ميديا تك vs سناب دراجون — إيه اللي بيتغير فعلاً؟

| الموضوع | سناب دراجون (زي kunzite) | **جهازك MTK (dew)** |
|---|---|---|
| وضع الطوارئ | Qualcomm EDL (9008) + firehose loaders متاحة غالباً | **BROM/Preloader MTK** — ومقفول بـ SBC+SLA+DAA → mtkclient فاشل، ومفيش unbrick معروف |
| فتح البوتلودر | Mi Unlock الرسمي | ✅ نفس الرسمي (انت أصلاً ماشي فيه) |
| مصدر الكيرنل | MiCode + GKI | ✅ نفسه — **MiCode dew-v-oss = Linux 6.6.58 GKI android15-6.6** — الميديا تك دي مش عقبة في البناء لأن GKI بطبيعته مستقل عن SoC (الفرق في موديولات الهاردوير جوة vendor_boot/vendor_dlkm) |
| أدوات الفلاش | fastboot عادي | ✅ نفسه (fastboot/MiFlash) — وأوامر MTK المخفية `oem ultraflash` وغيرها |
| المنهجية في AnyKernel3 | نفسها | ✅ نفسها |
| المجتمع | أكبر تاريخياً | أصغر — لكن dew عنده نفسه كل اللي في الجدول فوق + منظمة mt6768-devs |

يعني أخطر فرق حقيقي: **الإنعاش بعد الطوب**. على سناب دراجون في صندوق نجاة (EDL)، وعندنا MTK مقفول — عشان كده قاعدة "نسخة احتياطية قبل أي فلش" عندنا مش توصية، دي **شرط بقاء**.

## 5) تحديث خريطة المشروع بناء على ده
1. يوم الفتح (الثلاثاء): توثيق `getvar all` + `by-name` (زي الخطة)
2. روت Magisk على init_boot (ROOT.md)
3. **بدل بناء ريكفري من الصفر:** تجربة صورة `OrangeFox-R12.0_A15-Unofficial-dew.img` الجاهزة بعد التأكد من تطابقها مع بنيتنا + الاحتفاظ بـ vendor_boot الأصلي للـ rollback
4. لو النسخة الجاهزة مش مثالية: نعدّل على شجرة linastorvaldz ونبني نسختنا
5. الكيرنل المخصص زي الخطة (6.6.58 GKI) — والكيرنل prebuilt في ريبو plrine مرجع ممتاز لشكل البناء الصحيح (Image + dtb + modules + vendor_dlkm)
