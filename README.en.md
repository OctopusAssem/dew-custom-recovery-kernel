# Redmi 15C / POCO C85 (dew) — Custom Recovery & Kernel Workshop

> [🇪🇬 العربية — README.md](README.md) | **🇬🇧 English — README.en.md**

> A dedicated workspace for the **Redmi 15C (dew)** to build a **custom recovery** and a **custom kernel** — staying on Android 15 (no OTA updates).
> 🦊 **Want the ready recovery now?** [Full install guide in English — OrangeFox R12.0 (A15)](docs/en/READY-RECOVERY.md) — direct download + copy-paste commands + back-to-stock.


---


> 🔒 **Project closed (Dec 10):** the boot.img kernel-swap path is SHELVED forever (clean v0.2 = same bootloop). The project completed on the OPPOSITE path: **LKM root via init_boot + SUSFS module + spoofed manager — 100% undetected, zero bootloops** — everything at 👉 [dew-lkm-susfs](https://github.com/OctopusAssem/dew-lkm-susfs) · [MiuiSystem release](https://github.com/OctopusAssem/MiuiSystem/releases/tag/v1.0.1-miui). The golden dump and partition archive here remain as reference.

## 📱 The device (based on the two approved screenshots)

| Item | Value |
|---|---|
| Device | REDMI 15C |
| Model | **25078RA3EA** (Global) |
| Codename | **dew** (device + board) |
| SoC | MediaTek Helio G81 Ultra — **MT6768** |
| Current OS | **HyperOS 2.0.217.0.VBNMIXM** |
| Android version | **15** (AP3A.240905.015.A2) — Security patch 2025-12-01 |
| Bootloader | Locked → official unlock (Mi Unlock) — **Tuesday, Dec 8 2026, evening** |
| Memory | LPDDR4X (CXMT) + eMMC |

**Approved decision: no Android updates.** Staying on `OS2.0.217.0.VBNMIXM` — everything (root, recovery, kernel) is built against exactly this build.

---

## 🗺️ Partition map (the technical basis for all our work)

This device is a **GKI + Virtual A/B** device (shipped with Android 15):

| Partition | Size | Contents |
|---|---|---|
| `boot` | 64 MB | **Kernel only** (Linux 6.6.58 GKI) + empty ramdisk — Header v4 |
| `init_boot` | 8 MB | Generic ramdisk (init + snapuserd) — **no kernel** |
| `vendor_boot` | 64 MB | Vendor ramdisk + `fstab.mt6768` + DTB + `.ko` modules |
| `super` | dynamic | system / system_ext / vendor / product / mi_ext (erofs) |
| `vbmeta` + `vbmeta_system` | — | AVB signatures |
| ❌ `recovery` | — | **No standalone recovery partition exists on this device** |

### ⚠️ The most important consequence
```
fastboot flash recovery recovery.img
```
**will fail on this device** — the error: `partition 'recovery' not found`.
Recovery here is not a standalone partition: recovery mode is assembled at boot from **boot (the kernel) + vendor_boot (the ramdisk and resources)**.

Full details in [docs/en/FLASH-GUIDE.md](docs/en/FLASH-GUIDE.md).

---

## 🚦 Work plan

| # | Task | Status |
|---|---|---|
| 1 | Unlock the bootloader officially (Mi Unlock, 72h wait) | ⏳ Tuesday 8/12 evening |
| 2 | Backups + record `fastboot getvar all` and the actual `by-name` list | ☐ |
| 3 | Root via Magisk (patch `init_boot.img` → flash to `init_boot`) — **recipe in [docs/en/ROOT.md](docs/en/ROOT.md)** | ✅ researched |
| 4 | Custom Recovery — **OrangeFox as the base** (100% custom recipe in [docs/en/RECOVERY-BUILD.md](docs/en/RECOVERY-BUILD.md)) | ✅ decision made |
| 5 | Custom kernel (GKI `android15-6.6` = 6.6.89-ab13771415-4k, 4K pages) + BakaSU + SUSFS — full CI build pipeline on GitHub Actions; first image built (ABI_OK) and the first flash test bootlooped — **diagnosis in progress via a build ladder** (details in [docs/en/STATUS.md](docs/en/STATUS.md)) | 🔄 in progress |

---

## 🦊 Custom Recovery — status & instructions

This device has **no standalone `recovery` partition at all** — Recovery mode is assembled at boot from `boot` (kernel) + `vendor_boot` (vendor ramdisk & resources). That is why the custom recovery is flashed to **`vendor_boot`** — and flashing `recovery` fails (`partition 'recovery' not found`).

### Current status
- **OrangeFox R12.0 A15 unofficial** from [kmoell/dew-fox](https://github.com/kmoell/dew-fox): **tested on the device with 100% success** (boots + touch + menus) and we restored stock the same way — ✅ Dec 9, 2026.
- The full recipe to build our own image (from the [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) tree, byte-matching the firmware): [docs/en/RECOVERY-BUILD.md](docs/en/RECOVERY-BUILD.md).

### Instructions — installing the custom recovery
```bash
# 0) prerequisites: unlocked bootloader + golden dd backup + charge >= 30%
md5sum fox.img            # match the documented md5 before any flash
fastboot devices          # must see the device first

# 1) flash to vendor_boot (NOT recovery!)
fastboot flash vendor_boot fox.img

# 2) enter recovery
fastboot reboot recovery        # or: Volume+ + Power from a powered-off phone

# 3) back to stock immediately (from the golden backup folder dew-stock/):
fastboot flash vendor_boot vendor_boot_a.img
```

### Recovery safety rules
1. **Before any flash:** the golden backup is mandatory — produced with `scripts/dew-golden.sh` (ok=66/skip=4/fail=0); `vendor_boot_a.img` is stored on the PC + external drive.
2. Files from the **current firmware only** (Taiwan `OS2.0.204.0.VBNTWXM`) — anything from the Global 217 package is **strictly forbidden**.
3. Bootloop after flashing = restore **only the partition you flashed** from the golden backup — no MiFlash, no clean-all.
4. Until our own build is ready: use the kmoell image as-is (the old byte-match proof was against 217 — we will re-verify fstab/DTB against 204 before relying on it).

---

## 📚 Approved references

- **XDA hub**: [Information, code/sources — Redmi (Note) 15(C) Series](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/) — our post: [post-90847731](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-4#post-90847731)
- **Official kernel source**: [MiCode/Xiaomi_Kernel_OpenSource — `dew-v-oss` branch](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) (Linux **6.6.58**)
- **Official firmware**: [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) — fastboot dew `OS2.0.217.0.VBNMIXM` (7.3GB)
- **Unbricking warning**: Unbricking = Unknown on dew — SBC+SLA+DAA all enforced, no guaranteed rescue. **Always follow the rule: backup before any flash.**

## 👑 The developer this project is linked to (PTX64)

Everything here builds on the dumps, images, and work of **[PTX64](https://github.com/PTX64)** — the developer who unpacked the full dew firmware and published the device dumps, fstab, DTB, modules, and gave the approved root instructions on XDA ([post-90578841](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90578841)):

- His device repo: **[PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew)** — the `dew_global_images_OS2_0_217_0_VBNMIXM` branch = **literally our build**
- **Officially linked**: [Issue #1 — dew workspace link](https://github.com/PTX64/android_device_xiaomi_dew/issues/1) — we will report our results (root/recovery/kernel) there

### Thanks to the developers we build upon
| Developer | Contribution |
|---|---|
| [kmoell](https://github.com/kmoell/dew-fox) | Ready-made OrangeFox R12.0 A15 image — [linked](https://github.com/kmoell/dew-fox/issues/1) |
| [linastorvaldz](https://github.com/linastorvaldz/recovery_xiaomi_dew) | Complete recovery tree — [linked](https://github.com/linastorvaldz/recovery_xiaomi_dew/issues/1) |
| [plrine](https://github.com/plrine/android_device_xiaomi_dew) | Newest device tree + vendor + prebuilt kernel |
| [verdenrot-byte](https://github.com/verdenrot-byte/android_device_xiaomi_dew) | Device tree (most starred) |
| [0xra0](https://github.com/0xra0/Dew_Kernel) | BakaSU + SUSFS precedent on the dew family |
| NOSS8 (XDA moderator) | Root-method confirmation + matching-firmware warnings |
| The [mt6768-devs](https://github.com/mt6768-devs) team | WIP LineageOS tree for our SoC |

---

## 📂 Repo structure

```
docs/en/MASTER-PLAN.md   ← ⭐ the full success plan (phases + verification gates + emergencies + discipline)
docs/en/ROOT.md          ← the verified correct root method (Magisk on init_boot)
docs/en/FLASH-GUIDE.md   ← the correct flashing answer (boot/init_boot/vendor_boot/vbmeta)
docs/en/PARTITIONS.md    ← detailed partition map with sizes
docs/en/RECOVERY.md      ← why there is no recovery.img and how a custom recovery works
docs/en/RECOVERY-BUILD.md← the OrangeFox decision + 100% custom recovery recipe for OS2.0.217.0.VBNMIXM
docs/en/MODVERSIONS.md   ← the MODVERSIONS wall (CRC signatures) and the pinning fix — the heart of the GKI problem
docs/en/KERNEL.md        ← the custom kernel plan (ReSukiSU/BakaSU + SUSFS on GKI 6.6.58)
docs/en/ECOSYSTEM.md     ← the POCO C85/dew ecosystem: ready repos + device family map + MTK vs Snapdragon
docs/en/PLAN.md          ← unlock-day steps (Tuesday)
scripts/kernel_ci_build.py ← ⭐ the full kernel build pipeline on GitHub Actions (AOSP/MiCode + BakaSU/SUSFS + pinning)
kbuild/                  ← build-pipeline files: stock header, patches, device config, symbol list
scripts/                 ← flashing scripts + golden dd backup + emergency restore
```

Arabic originals live in `README.md` and `docs/`.
