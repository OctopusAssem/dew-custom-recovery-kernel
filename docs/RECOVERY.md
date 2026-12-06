# Custom Recovery — ليه مفيش recovery.img وإزاي نعمل ريكفري لـ dew
> **🇪🇬 العربية** | [🇬🇧 English](en/RECOVERY.md)

## الوضع الحالي (ديسمبر 2026)
- على XDA الرسمي (Hub الثريد): **None yet** — لكن على GitHub فيه **صورة OrangeFox R12.0 غير رسمية لأندرويد 15 جاهزة فعلاً** (64MB vendor_boot): [kmoell/dew-fox](https://github.com/kmoell/dew-fox) + شجرة بنائها [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew). الخطة: نختبرها بعد يوم الفتح قبل أي بناء خاص بنا. الخريطة الكاملة للنظام البيئي: [ECOSYSTEM.md](ECOSYSTEM.md).
- الحماية: SBC + SLA + DAA كلها شغالة، والـ Unbricking = **Unknown** → أي شغل ريكفري لازم يكون مُحسوب.

## المبدأ التقني

على الجهاز ده (VAB + GKI):

```
Recovery mode = boot kernel (نفس كيرنل النظام 6.6.58)
              + vendor_boot recovery ramdisk (fstab + modules.load.recovery)
              + binaries من النظام (recovery / fastbootd / snapuserd)
```

يعني **الريكفري مطبوك موزّع بين boot و vendor_boot والنظام** — مش ملف واحد مستقل زي الأجهزة القديمة.

## الطريق الصحيح لعمل ريكفري مخصص

### الشكل النهائي: صورة vendor_boot
أي TWRP / OrangeFox لهذا الجيل من الأجهزة بينبني كصورة **vendor_boot** (header v4, AOSP_VNDR) تحتوي:
1. رامديسك الريكفري (جديد — تابع لـ TWRP)
2. **vendor ramdisk الأصلي الكامل** (fstab.mt6768 + DTB + كل موديولات .ko) — لأن النظام العادي بيقولع من نفس القسم ده!

الفلاش:
```bash
fastboot flash vendor_boot vendor_boot_custom.img
```

### الموارد الجاهزة (بنيتها جاهزة عندنا)
من [PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew) — فرع `OS2.0.217.0.VBNMIXM`:
- ✅ vendor_boot كامل مستخرج + **منفك بـ split_img** (DTB + offsets + cmdline)
- ✅ `fstab.mt6768` كامل
- ✅ كل موديولات `.ko` الخاصة بالكيرنل
- ✅ `vendor_boot-debug` (نسخة userdebug جاهزة كمرجع لبنية رامديسك بديل)
- ✅ binaries الريكفري (recovery, fastbootd, snapuserd) المستخرجة من النظام

### خواتم مهمة
1. **متفرّجش vendor_boot أبدًا من غير الاحتفاظ بالأصلي** — النظام العادي بيقوم منه. لو اتخرب: `fastboot flash vendor_boot vendor_boot.img` (الأصلي من الفيرموير).
2. أول اختبار آمن: `fastboot boot <img>` — بيشغل الصورة من الرام من غير فلش. **لكن** على الجهاز ده `fastboot boot` محتاج صورة فيها كيرنل + رامديسك (صورة boot كاملة) — صور vendor_boot لوحدها مينفعش تتبوت كده. البديل الآمن: نسخة تجريبية من الريكفري نحطها في `boot` مؤقتاً (`fastboot boot boot_test.img`) ونرجّعها — أو نجهزها صح وننفلش على vendor_boot بعد التأكد من اكتمالها.
3. **VABC**: الريكفري لازم يدعم snapuserd (نسخ حديثة من TWRP 3.7+ تدعمه).
4. TWRP vs OrangeFox: نفس البنية — الفرق في الـ UI والإضافات. أقرب جهاز مُجرّب منهجياً = tornado (Redmi 15C 5G) عنده TWRP مولد بـ [twrpdtgen](https://github.com/twrpdtgen/android_device_xiaomi_tornado) — هنعتمد نفس المنهجية مع دمپات dew.
5. لو الريكفري شغال، **أول حاجة بعده**: Backup كامل من الريكفري نفسه (boot/init_boot/vendor_boot/vbmeta/super) — ده هيصاحبنا باقي المشروع.

> 🛠️ **القرار النهائي ووصفة البناء الكاملة: [RECOVERY-BUILD.md](RECOVERY-BUILD.md)** — OrangeFox هو الأساس (صورة A15 جاهزة + شجرة مطابقة لحرفياً لفيرمويرنا — fstab وDTB byte-identical).

## الخطوات المخططة
1. [ ] يوم الفتح: تدوين `fastboot getvar all` + `by-name` (التثبيت النهائي لخريطة الأقسام)
2. [ ] روت (Magisk على init_boot) — أساس أي بناء
3. [ ] نسخ vendor_boot الأصلي من الجهاز نفسه (بصلاحيات روت) ومطابقته مع نسخة PTX64
4. [ ] بناء TWRP بجهاز tree لـ dew (منهجية twrpdtgen + دمپاتنا)
5. [ ] اختبار آمن (صورة كاملة boot-test) ← فلش على vendor_boot
