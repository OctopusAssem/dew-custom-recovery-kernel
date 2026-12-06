# Custom Recovery — why there is no recovery.img, and how we build one for dew

> [🇪🇬 العربية](../RECOVERY.md) | **🇬🇧 English**

## Current status (December 2026)
- On the official XDA hub: **"None yet"** — but on GitHub there is a **ready unofficial OrangeFox R12.0 image for Android 15** (a 64MB vendor_boot): [kmoell/dew-fox](https://github.com/kmoell/dew-fox) + its build tree [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew). The plan: test it on unlock day before building our own. The full ecosystem map: [ECOSYSTEM.md](ECOSYSTEM.md).
- Protections: SBC + SLA + DAA all enforced, and Unbricking = **Unknown** → any recovery work must be carefully planned.

## The technical principle

On this device (VAB + GKI):

```
Recovery mode = the boot kernel (the same 6.6.58 system kernel)
              + the vendor_boot recovery ramdisk (fstab + modules.load.recovery)
              + binaries from the system (recovery / fastbootd / snapuserd)
```

So **the recovery is baked across boot, vendor_boot and the system** — not one standalone file like older devices.

## The correct path to a custom recovery

### The final form: a vendor_boot image
Any TWRP / OrangeFox for this device generation is built as a **vendor_boot** image (header v4, AOSP_VNDR) containing:
1. The recovery ramdisk (new — TWRP's own)
2. **The full original vendor ramdisk** (fstab.mt6768 + DTB + every .ko module) — because the normal system boots from this same partition!

Flashing:
```bash
fastboot flash vendor_boot vendor_boot_custom.img
```

### The ready resources (the foundation is already there)
From [PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew) — the `OS2.0.217.0.VBNMIXM` branch:
- ✅ the full vendor_boot extracted + **unpacked with split_img** (DTB + offsets + cmdline)
- ✅ the complete `fstab.mt6768`
- ✅ every kernel `.ko` module
- ✅ `vendor_boot-debug` (a userdebug copy — a perfect reference for an alternative ramdisk structure)
- ✅ the recovery binaries (recovery, fastbootd, snapuserd) extracted from the system

### Critical warnings
1. **Never touch vendor_boot without keeping the original** — the normal system boots from it. If it breaks: `fastboot flash vendor_boot vendor_boot.img` (the stock one from the firmware).
2. The first safe test: `fastboot boot <img>` — boots the image from RAM without flashing. **However** on this device `fastboot boot` requires an image that contains a kernel + ramdisk (a complete boot image) — a vendor_boot-only image cannot be booted that way. The safe alternative: build the recovery correctly and flash it to vendor_boot after verifying completeness, then restore stock.
3. **VABC**: the recovery must support snapuserd (recent TWRP 3.7+ does).
4. TWRP vs OrangeFox: same structure — the difference is the UI and extras. The closest methodologically-tested device = tornado (Redmi 15C 5G) which has a [twrpdtgen](https://github.com/twrpdtgen/android_device_xiaomi_tornado)-generated TWRP — we adopt the same methodology with our dew dumps.
5. Once the recovery works, **the first thing after it**: a full backup from inside the recovery (boot/init_boot/vendor_boot/vbmeta/super) — that backup carries the rest of the project.

## The planned steps
1. [ ] Unlock day: record `fastboot getvar all` + `by-name` (the final partition-map pin)
2. [ ] Root (Magisk on init_boot) — the basis of any build
3. [ ] Copy the stock vendor_boot from the device itself (with root) and compare with the PTX64 copy
4. [ ] Build a TWRP with a dew device tree (the twrpdtgen methodology + our dumps) — **superseded: see [RECOVERY-BUILD.md](RECOVERY-BUILD.md), the OrangeFox decision**
5. [ ] Safe test (a complete boot-test image) → flash to vendor_boot
