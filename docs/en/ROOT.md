# The correct root method on dew — Magisk on init_boot (fully referenced)

> [🇪🇬 العربية](../ROOT.md) | **🇬🇧 English**

> Verified Dec 6, 2026 — XDA (posts by PTX64 + NOSS8) + the official Magisk docs + the extracted firmware structure.
> **The one-line summary:** patch the `init_boot.img` **from your exact build** with the Magisk app **on the same phone**, then flash it to the **`init_boot`** partition — done.

---

## Why `init_boot` and not `boot`? (the root cause)

From the unpacked `OS2.0.217.0.VBNMIXM` firmware (the PTX64 repo):

| Partition | Contents | Evidence |
|---|---|---|
| `boot` (64MB) | GKI kernel 6.6.58 **+ an empty ramdisk** | `boot.img-ramdisk.cpio.empty` |
| `init_boot` (8MB) | **The generic ramdisk** (init + snapuserd) — no kernel | files under `init_boot/ramdisk/` |

The official Magisk rule: *"If your device has boot ramdisk, you need to patch the partition image that contains the ramdisk (boot.img, init_boot.img, or vendor_boot.img)"* — on this device the ramdisk lives in `init_boot`, so that is the patch + flash target.

And the human source: PTX64 (the maintainer of the device's own dumps) wrote on XDA, literally:
> *"You can flash it with: **fastboot flash init_boot init_boot.img**. Then restart the device and try installing the Magisk app."*

⚠️ **Note:** the `magisk-root.md` file in the PTX64 repo says `fastboot flash boot magisk_patched.img` — **that line is a file/template error** (it contradicts PTX64's own XDA post and the firmware structure). A Magisk-patched init_boot image contains **no kernel** — if it lands in `boot` (which must hold the kernel and has an empty ramdisk by design), a bootloop is guaranteed.

---

## Full steps (after unlocking the bootloader)

### 0) Required files
- [ ] **The fastboot ROM dew `OS2.0.217.0.VBNMIXM_15.0`** (7.3GB) from [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) — take `images/init_boot.img` (the rollback copy + the patch source)
- [ ] The latest **Magisk APK** from [github.com/topjohnwu/magisk/releases](https://github.com/topjohnwu/Magisk/releases)
- [ ] Updated platform-tools (adb + fastboot)

### 1) The patch — on the same phone (a mandatory rule)
> Official Magisk rule: *"NEVER flash patched image shared by others or patch image on another device even if they have the same device model!"*
> (The pre-patched build PTX64 once hosted on the `magisk-patched` branch is deleted — and that is actually better for us: the patch must be made on your device.)

1. Copy `init_boot.img` (your exact build) to the phone
2. Install the Magisk APK → open → **Install → Patch firmware / image → Select from storage** → pick `init_boot.img`
3. Result: `magisk_patched-XXXXX.img` in Download

### 2) Pull and flash
```bash
adb pull /sdcard/Download/magisk_patched-*.img .
adb reboot bootloader
fastboot devices                                # must appear before anything else
fastboot flash init_boot magisk_patched-XXXXX.img
fastboot reboot
```
- The command writes to the **current slot** (`init_boot_a` or `_b`) — that is correct and intended.
- To cover both slots: `fastboot flash init_boot --slot all magisk_patched.img` (optional, not required).

### 3) Activation and verification
- First boot after flashing: open the Magisk app → it asks for **environment fix** → approve → reboot
- Verify: `adb shell su -c id` → `uid=0(root)`, or Magisk shows "Installed"

### 4) The emergency plan (if a bootloop happens)
```bash
adb reboot bootloader
fastboot flash init_boot init_boot.img     # ← the stock one from YOUR exact firmware build
fastboot reboot
```

---

## The fatal mistakes (documented from the Vies-peter story on XDA — the device was permanently bricked)

1. **Patching/flash an init_boot.img from a different firmware version** → immediate bootloop. The version must literally match `OS2.0.217.0.VBNMIXM`. (NOSS8, XDA moderator: *"you must use the init_boot.img corresponding to your current ROM"*)
2. **Flashing to `boot` instead of `init_boot`** → bootloop (boot is where the kernel belongs and it has an empty ramdisk by design)
3. **After a bootloop: trying to flash the whole firmware with fastboot/MiFlash and pulling the cable mid-flash** → **a permanent brick with no way back** (mtkclient fails on it: SBC+SLA+DAA, and even official repair centers have no authorization). The correct response to a bootloop: restore the stock init_boot and nothing else.
4. **A patch made by someone else / moved from another phone** → data-wipe risk; the official Magisk rules reject it.

## Extra notes
- **No vbmeta action is required** for normal root after the official unlock (the device is in the Orange State). The vbmeta `--disable-verity --disable-verification` option exists in the Magisk docs as an emergency-only tool (and it can wipe data).
- **KernelSU/APatch**: an alternative kernel-level root — that belongs to the custom-kernel phase (flashed to boot) and is not needed now. When we build the kernel we can integrate KSU directly (the stated end goal is ReSukiSU/BakaSU + SUSFS — see [KERNEL.md](KERNEL.md)).
- Root effectively confirms the AVB gate is open for later modifications (vendor_boot / kernel) — that is the green light toward the recovery phase.

## Sources
- XDA: [post-90578841 — PTX64: fastboot flash init_boot + Magisk app](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90578841)
- XDA: [post-90578890 / 90589552 — NOSS8: init_boot.img must match the current ROM + the flash command](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90589552)
- XDA: the Vies-peter story (post-90579533 → 90580423) — the full brick caused by a wrong version + an interrupted flash
- [Official Magisk docs — Install](https://topjohnwu.github.io/Magisk/install.html) (the patch-on-same-device rule + the official flash commands)
- Firmware structure: [PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew) — `boot.img-ramdisk.cpio.empty` + the `init_boot/ramdisk/` contents
