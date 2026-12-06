# The dew partition map — Redmi 15C (25078RA3EA)

> [🇪🇬 العربية](../PARTITIONS.md) | **🇬🇧 English**

> Based on: the extracted `OS2.0.217.0.VBNMIXM` firmware images published in the PTX64 repo (our exact build) + a real dew device dump shared on XDA (post #62).
> ⚠️ The final approved list gets pinned on unlock day from `ls /dev/block/by-name` and `fastboot getvar all` — to be added to `dumps/`.

## The boot architecture (GKI — Android 13+ launch)

```
Power → Preloader (MTK) → LK (little kernel) →
  boot        : GKI kernel 6.6.58  + (empty ramdisk)      [64 MB, header v4]
  init_boot   : generic ramdisk (init, snapuserd)         [8 MB, header v4, no kernel]
  vendor_boot : vendor ramdisk + fstab.mt6768 + DTB + .ko [64 MB, header v4, AOSP_VNDR]
  → first stage init (from init_boot) + fstab/DTB (from vendor_boot) → mounts super (dynamic partitions)
```

## The important partitions in detail

| Partition | Size | header | Type | Contents |
|---|---|---|---|---|
| `boot` | 67,108,864 B (64 MB) | v4 | AOSP | GKI kernel 14.5 MB + **empty ramdisk** |
| `init_boot` | 8,388,608 B (8 MB) | v4 | AOSP | generic ramdisk: `init` + `snapuserd_ramdisk` + `snapuserd.rc` + `build.prop` — **no kernel** |
| `vendor_boot` | 67,108,864 B (64 MB) | v4 | AOSP_VNDR | vendor ramdisk: `fstab.mt6768` + DTB (147 KB) + ~140 `.ko` modules + `modules.load` + `modules.load.recovery` |
| `vendor_boot-debug` | 64 MB | v4 | AOSP_VNDR | the userdebug copy (same contents + `adb_debug.prop` + `force_debuggable` + userdebug sepolicy) |
| `super` | large (dynamic) | — | — | system / system_ext / vendor / product / mi_ext — **erofs** (with ext4 fallback) |
| `vbmeta` / `vbmeta_system` | — | — | — | AVB verification |

## Governing technical facts

1. **Virtual A/B (VAB) with compression** — updates run through `snapuserd` (snapshot-based). An OTA on a modified device = bootloop risk.
2. **fstab flags**: `system/system_ext` signed with `avb=vbmeta_system`, `vendor` with `avb` (the main vbmeta), `mi_ext` with `avb=vbmeta` + `nofail`.
3. **`modules.load.recovery` exists in vendor_boot** → hard proof that recovery mode loads its modules from vendor_boot — there is no standalone recovery partition.
4. **The DTB lives in vendor_boot** (not a separate dtbo-style partition here) — any DTB modification happens there.
5. **erofs** for the system partitions — read-only; modification happens via overlays/erofs-tools or a rebuild.

## dew's hidden fastboot commands (from PTX64)

```
fastboot oem allow-wipe-userdata yes|no   # control data wipes from fastboot
fastboot oem chkmtklks / lks / setmtklks  # MTK lock state
fastboot oem get_token                    # the MTK unlock token
fastboot oem ultraflash: / ultraflash_en  # high-speed flashing
fastboot oem dump_pllk_log / lkmsg        # preloader + LK logs
fastboot oem mrdump*                      # RAM dump
fastboot oem get_socid / key              # SoC identity + RPMB keys
fastboot oem unlock / lock                # unlock / relock
```
(the full list: `fastboot-hidden-commands.txt` in the PTX64 repo — our exact branch)
