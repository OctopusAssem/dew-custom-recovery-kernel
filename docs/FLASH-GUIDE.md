# دليل الفلاش الصحيح — dew (الجواب الكامل على سؤال fastboot)
> **🇪🇬 العربية** | [🇬🇧 English](en/FLASH-GUIDE.md)

> الجهاز: GKI 2.0 + **Virtual A/B (VAB)** + Boot Header **v4** — اتولد على أندرويد 15.
> كل ما قلناه هنا مستند على بنية الصور المستخرجة من فيرموير `OS2.0.217.0.VBNMIXM` نفسه.
> **تحديث 9 ديسمبر:** الجهاز اتفتح ✅ وبيشتغل حالياً على **`OS2.0.204.0.VBNTWXM`** (تايوان) — البنية نفسها (boot/init_boot/vendor_boot/super، VAB، header v4) لكن كل ملفات الاحتياط والباتش لازم تطلع من باكدج **TW 2.0.204** (5.2GB على mifirm) — ملفات الجلوبال 217 ممنوعة الفلاش على الجهاز دلوقتي.

## 1) سؤالك الثلاثة — إجابتهم بالترتيب

### ❓ `fastboot flash boot boot.img` — صح ولا غلط؟
**صح 100%** — ده القسم اللي فيه الكيرنل فعلاً:
- `boot` = 64 MB، Header v4، **GKI kernel 6.6.58** + ramdisk **فارغ** (`boot.img-ramdisk.cpio.empty`).
- أي كيرنل مخصص هينفلش هنا: `fastboot flash boot <kernel-image>.img`

### ❓ `fastboot flash recovery recovery.img` — صح ولا غلط؟
**غلط على الجهاز ده — القسم مش موجود أصلاً.**
- مفيش `recovery` partition في فيرموير dew (جهاز VAB من جيل GKI).
- الأمر هيرجع: `FAILED (remote: 'partition (recovery) not found')`.
- **ممنوع تنفذه حتى كمحاولة** — ولا معنى له.

### ❓ الركافري مطبوك جوه boot.img؟
**مش جوه boot — جوه vendor_boot.**
- وضع Recovery بيتجمع كالتالي عند الإقلاع:
  - **الكيرنل** من `boot` (نفس كيرنل النظام)
  - **رامديسك الريكفري وموارده** من `vendor_boot` (فيه `modules.load.recovery` + fstab + DTB)
  - **binaries الريكفري** (`recovery`, `fastbootd`, `snapuserd`) من قسم system جوه super
- عشان كده الريكفري المخصص لجهاز زي ده **بينبني ويُفلش كصورة vendor_boot** (راجع [docs/RECOVERY.md](RECOVERY.md)).

> ملاحظة مهمة: ملف `magisk-root.md` في ريبو PTX64 بيقول اكتب `fastboot flash boot magisk_patched.img` — **ده غلطة قالب في الملف** (بيقّل على نفسه: "patching init_boot"). الرامديسك المعمول باتش فيه init ومفيهوش كيرنل — لو نزل في `boot` (اللي المفروض يكون فيه كيرنل وبدون رامديسك) الجهاز مش هيعرف يقلع. الأمر الصحيح تحت. ⬇️

---

## 2) الأوامر الصحيحة (بعد فتح البوتلودر)

### الروت (Magisk) — ينفلش على `init_boot`
```bash
# على الموبايل: Magisk app → Install → Select and patch a file → init_boot.img الجِد
adb pull /sdcard/Download/magisk_patched-*.img .
adb reboot bootloader
fastboot devices                      # لازم يظهر
fastboot flash init_boot magisk_patched-xxx.img
fastboot reboot
# لو حصل bootloop: ترجّع الأصلي
# fastboot flash init_boot init_boot.img   (النسخة الأصلية من الفيرموير)
```
الروت هنا بيتحط في **init_boot** لأنه صاحب الرامديسك الجينيريك — `boot` مالوش رامديسك أصلاً في الجهاز ده.

### الكيرنل المخصص — ينفلش على `boot`
```bash
adb reboot bootloader
fastboot flash boot boot_custom.img     # أو boot.img المعدل
fastboot reboot
```

### الريكفري المخصص — ينفلش على `vendor_boot`
```bash
adb reboot bootloader
fastboot flash vendor_boot vendor_boot_twrp.img   # صورة الريكفري بصيغة vendor_boot
fastboot reboot recovery
```
⚠️ **قبل ما تنفلش vendor_boot معدّل نهائياً:** تأكد إن الصورة جوه فيها vendor ramdisk الأصلي (fstab + DTB + موديولات) — لو نزلت ناقصة الجهاز مش هيعرف يقلع للنظام. الاحتياط الأسهل: اعمل نسخة من vendor_boot الأصلي **قبل أي تعديل** (من الفاستبوت مش ممكن — من الترمكس/mtkclient قبل الفتح، أو من ريبو PTX64 لأن نسختنا نفسها).

### vbmeta (اختياري — للطوارئ بس)
```bash
# فقط لو ظهرت مشاكل AVB بعد تعديل vendor_boot:
fastboot flash vbmeta vbmeta.img --disable-verity --disable-verification
```
مع الفتح الرسمي، الجهاز بيدخل وضع Orange State (التحقق معطّل) — غالباً مش هتحتاج دي للروت العادي.

---

## 3) قواعد عامة لا تُخالف على الجهاز ده

1. **A/B (slot-aware):** `boot` و `init_boot` و `vendor_boot` و `vbmeta` أقسام فيها `_a`/`_b`. الأمر `fastboot flash boot ...` بيكتب على **السلوكت الحالي** بس — وده الصح. متستخدمش `--slot all` غير لو عارف ليه.
2. **super = fastbootd بس:** أي فلش لأقسام ديناميكية (system/vendor/product) محتاج `fastboot reboot fastboot` (fastbootd userspace) — مش من وضع البوتلودر المباشر. نحن أصلاً مش هنعمل ده في المرحلة الأولى.
3. **Header v4:** أي إعادة تجميع صور (repack) تستخدم أحدث `mkbootimg`/`magiskboot` — الأدوات القديمة هتبوّظ الهيدر.
4. **VABC (Virtual A/B with compression):** الجهاز بيستخدم `snapuserd` — أي ريكفري مخصص لازم يعرف يتعامل معها (TWRP حديث يعرف).
5. **مفيش تحديث OTA:** وانت على نسخة معدّلة (روت/كيرنل/ريكفري) الـ OTA هيبوّظ التعديلات أو يعمل bootloop — واحنا مُستسلمين عن التحديثات خالص. لو OTA اتنزلت بالغلط: اقبلها أو اعمل حظر من الإعدادات.
6. **قاعدة الذهبية:** قبل أي فلش — النسخة الاحتياطية كاملة أول (زي ما اتعودنا). الجهاز مالوش طريق إنعاش معروف (Unbricking: Unknown) بعد أي تخريب.

## 4) توثيق يوم الفتح (الثلاثاء) — اعمله فوراً بعد الفتح

```bash
fastboot getvar all 2>&1 | tee getvar-all.txt      # كل المعلومات + الأقسام اللي البوتلودر شايفها
# بعد ما الجهاز يقلع عادي مع USB debugging:
adb shell ls -l /dev/block/by-name > by-name.txt   # الخريطة الفعلية النهائية
adb shell getprop ro.boot.slot_suffix              # السلوكت الحالي
```
ارفع الملفين التلاتة في فولدر `dumps/` هنا في الريبو — ده هيبقى المرجع الرسمي اللي هنشتغل عليه.
