# The dew ecosystem — POCO C85 is literally the same device (+ a map of everything ready)

> [🇪🇬 العربية](../ECOSYSTEM.md) | **🇬🇧 English**

> Verified Dec 6, 2026. **The short answer:** the POCO C85 (4G) is not "a similar device" — it is **exactly the same device** with the same codename `dew`, the same **MTK MT6768** chip (not Snapdragon), and the same partition map and kernel. The difference is marketing only (sales region + logo + firmware build).

---

## 1) Why does this matter for our project?

All the community work on `dew` applies to your device (Redmi 15C 25078RA3EA) and vice versa — with one condition: **matching the firmware generation** (Android 15 OS2.x = our family; Android 16 OS3.x = newer builds).

## 2) The map of ready repositories (GitHub) — dew 4G

### Recovery — a ready Android 15 image exists!
| Repo | Status | Note |
|---|---|---|
| [kmoell/dew-fox](https://github.com/kmoell/dew-fox) | ✅ **a ready OrangeFox R12.0 image** (asset: `OrangeFox-R12.0_A15-Unofficial-dew.img` — 65536KB = exactly 64MB vendor_boot) | built for **A15** — our generation. Flash: `fastboot flash vendor_boot …` then `fastboot reboot recovery`. 10 downloads so far |
| [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) | ✅ the complete build tree (fox-14.1) — the base of the image above | contains fstab.mt6768 + DTB + modules + bootctrl — our working reference |
| [kirillfrank234-dev/twrp_dew](https://github.com/kirillfrank234-dev/twrp_dew) | 🌱 a TWRP tree with no image (published against OS3.0.305 WBNRUXM — Android 16) | useful as a TWRP reference only |
| [0xra0/Dew_Recovery](https://github.com/0xra0/Dew_Recovery) | ⚠️ experimental OrangeFox — **for the 5G family member / an EEA Android 16 build + GSI** — not our baseline | his methodology is excellent: `flash only vendor_boot_a` + keep the stock for rollback |

### Device trees (for development — ROM/recovery/kernel)
| Repo | Stars | Status |
|---|---|---|
| [plrine/android_device_xiaomi_dew](https://github.com/plrine/android_device_xiaomi_dew) + [proprietary_vendor](https://github.com/plrine/proprietary_vendor_xiaomi_dew) + [kernel](https://github.com/plrine/android_device_xiaomi_dew-kernel) | 2 | **the newest** (Nov 2026) — complete: DT + vendor blobs + prebuilt kernel (the lineage-23.2 branch has Image + dtb + dtbo + vendor_dlkm + system_dlkm) |
| [verdenrot-byte/android_device_xiaomi_dew](https://github.com/verdenrot-byte/android_device_xiaomi_dew) | 4 | a complete tree (dtb/dtbo/kernel/rootdir/proprietary-files) |
| [mt6768-devs](https://github.com/mt6768-devs) (org) | — | an organization dedicated to your SoC: a WIP LineageOS tree + vendor + prebuilt kernel |
| [XiaomiFirmwareUpdaterReleases/firmware_xiaomi_dew](https://github.com/XiaomiFirmwareUpdaterReleases/firmware_xiaomi_dew) | — | the dew firmware archive (releases) — an mifirm alternative |

**Practical takeaway:** we do not need to build a recovery from scratch — we start from the ready A15 OrangeFox image (tested after unlock day), and if we need TWRP or changes we use the linastorvaldz tree.

## 3) The dew family — the critical warning (which device is which?)

| Device | Codename | SoC | Same as yours? |
|---|---|---|---|
| Redmi 15C 4G | **dew** | MT6768 | ✅ itself |
| POCO C85 4G | **dew** | MT6768 | ✅ same device (rebrand) |
| Redmi 15C 5G / 15R 5G / 17C 5G | tornado | MT6835 (Dimensity 6300) | ❌ different — different tree and modules |
| POCO C85 5G | tornado (some repos mislabel it "dew") | MT6835 | ❌ different |

⛔ **The rule:** before trying any image from the internet — verify it says `dew` **4G/MT6768** and not tornado, and that it was built for Android 15 (OS2.x) like our build. 5G or OS3 images can bootloop the phone.

## 4) MediaTek vs Snapdragon — what actually changes?

| Topic | Snapdragon (like kunzite) | **Your MTK device (dew)** |
|---|---|---|
| Emergency mode | Qualcomm EDL (9008) + firehose loaders usually available | **MTK BROM/Preloader** — locked by SBC+SLA+DAA → mtkclient fails, no known unbrick |
| Unlocking the bootloader | official Mi Unlock | ✅ the same official route (you are already on it) |
| Kernel source | MiCode + GKI | ✅ the same — **MiCode dew-v-oss = Linux 6.6.58 GKI android15-6.6** — MTK is not a build obstacle because GKI is SoC-agnostic by design (the difference lives in the hardware modules inside vendor_boot/vendor_dlkm) |
| Flashing tools | plain fastboot | ✅ the same (fastboot/MiFlash) — plus the hidden MTK commands (`oem ultraflash` etc.) |
| AnyKernel3 methodology | the same | ✅ the same |
| The community | historically larger | smaller — but dew has everything in the table above + the mt6768-devs org |

So the only really dangerous difference: **rescue after a brick**. A Snapdragon has an escape box (EDL); our MTK is locked — which is why "backup before any flash" here is not advice, it is a **survival requirement**.

## 5) Updating the project map accordingly
1. Unlock day (Tuesday): record `getvar all` + `by-name` (the plan)
2. Root via Magisk on init_boot (ROOT.md)
3. **Instead of building a recovery from scratch:** test the ready `OrangeFox-R12.0_A15-Unofficial-dew.img` after verifying it matches our build + keep the stock vendor_boot for rollback
4. If the ready image is not perfect: modify the linastorvaldz tree and build ours
5. The custom kernel per the plan (6.6.58 GKI) — the prebuilt kernel in the plrine repo is an excellent reference for the correct build shape (Image + dtb + modules + vendor_dlkm)
