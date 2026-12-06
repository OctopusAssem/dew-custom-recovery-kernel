# The correct flashing guide — dew (the full answer to the fastboot question)

> [🇪🇬 العربية](../FLASH-GUIDE.md) | **🇬🇧 English**

> The device: GKI 2.0 + **Virtual A/B** + Boot Header **v4** — shipped with Android 15.
> Everything here is based on the structure of the extracted `OS2.0.217.0.VBNMIXM` firmware images themselves.

## 1) The three questions — in order

### ❓ `fastboot flash boot boot.img` — right or wrong?
**Right, 100%** — that is the partition that actually holds the kernel:
- `boot` = 64 MB, Header v4, **GKI kernel 6.6.58** + an **empty** ramdisk (`boot.img-ramdisk.cpio.empty`)
- Any custom kernel is flashed here: `fastboot flash boot <kernel-image>.img`

### ❓ `fastboot flash recovery recovery.img` — right or wrong?
**Wrong on this device — the partition does not exist.**
- There is no `recovery` partition in the dew firmware (a GKI-generation VAB device).
- The command returns: `FAILED (remote: 'partition (recovery) not found')`.
- **Do not run it even as an experiment** — it has no meaning here.

### ❓ Is the recovery baked inside boot.img?
**Not inside boot — inside vendor_boot.**
- Recovery mode is assembled at boot from:
  - the **kernel** from `boot` (the same system kernel)
  - the **recovery ramdisk and resources** from `vendor_boot` (it contains `modules.load.recovery` + fstab + DTB)
  - the **recovery binaries** (`recovery`, `fastbootd`, `snapuserd`) from the system partition inside super
- That is why a custom recovery for this class of device is **built and flashed as a vendor_boot image** (see [RECOVERY.md](RECOVERY.md)).

> Important note: `magisk-root.md` in the PTX64 repo says to run `fastboot flash boot magisk_patched.img` — **that is a template error in the file** (it contradicts itself: "patching init_boot"). The Magisk-patched ramdisk contains init and no kernel — if it lands in `boot` (which must hold a kernel and has no ramdisk by design), the device will not boot. The correct commands are below. ⬇️

---

## 2) The correct commands (after unlocking the bootloader)

### Root (Magisk) — flash to `init_boot`
```bash
# On the phone: Magisk app → Install → Select and patch a file → the stock init_boot.img
adb pull /sdcard/Download/magisk_patched-*.img .
adb reboot bootloader
fastboot devices                      # must appear
fastboot flash init_boot magisk_patched-xxx.img
fastboot reboot
# If a bootloop happens: restore the original
# fastboot flash init_boot init_boot.img   (the stock image from the firmware zip)
```
Root goes into **init_boot** here because it holds the generic ramdisk — `boot` has no ramdisk at all on this device.

### The custom kernel — flash to `boot`
```bash
adb reboot bootloader
fastboot flash boot boot_custom.img     # or the modified boot.img
fastboot reboot
```

### The custom recovery — flash to `vendor_boot`
```bash
adb reboot bootloader
fastboot flash vendor_boot vendor_boot_twrp.img   # the recovery image in vendor_boot format
fastboot reboot recovery
```
⚠️ **Before permanently flashing a modified vendor_boot:** make sure the image contains the full stock vendor ramdisk (fstab + DTB + modules) — if an incomplete one lands, the device cannot boot to system. The simplest safety net: keep a copy of the stock vendor_boot **before any modification** (from mtkclient before unlocking, or from the PTX64 repo since it matches our exact build).

### vbmeta (optional — emergencies only)
```bash
# Only if AVB problems appear after modifying vendor_boot:
fastboot flash vbmeta vbmeta.img --disable-verity --disable-verification
```
With the official unlock the device enters the Orange State (verification disabled) — normally you will not need this for plain root.

---

## 3) General rules never to break on this device

1. **A/B (slot-aware):** `boot`, `init_boot`, `vendor_boot`, `vbmeta` are slot partitions (`_a`/`_b`). `fastboot flash boot ...` writes to the **current slot** only — that is correct and intended. Do not use `--slot all` unless you know why.
2. **super = fastbootd only:** flashing dynamic partitions (system/vendor/product) requires `fastboot reboot fastboot` (userspace fastbootd) — not the direct bootloader mode. We do not plan to do this in the first phase anyway.
3. **Header v4:** any repacking uses the latest `mkbootimg`/`magiskboot` — older tools corrupt the header.
4. **VABC (Virtual A/B with compression):** the device uses `snapuserd` — any custom recovery must support it (modern TWRP does).
5. **No OTA:** on a modified device (root/kernel/recovery) an OTA either undoes the changes or bootloops — and we have sworn off updates entirely. If an OTA accidentally downloads: either accept it (and re-do everything) or block it in settings — never install it on a modified device.
6. **The golden rule:** before any flash — a full backup first (as you always did on rosemary). This device has no known rescue path (Unbricking: Unknown) after any damage.

## 4) Unlock-day documentation (Tuesday) — do it immediately after unlocking

```bash
fastboot getvar all 2>&1 | tee getvar-all.txt      # everything + the partitions the bootloader sees
# after the device boots normally with USB debugging:
adb shell ls -l /dev/block/by-name > by-name.txt   # the final actual map
adb shell getprop ro.boot.slot_suffix              # the current slot
```
Upload the files to a `dumps/` folder in this repo — that becomes the official reference we work from.
