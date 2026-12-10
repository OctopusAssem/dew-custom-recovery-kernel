# STATUS — current project status
> [🇪🇬 العربية](../STATUS.md) | **🇬🇧 English** | last updated: **Dec 10, 2026**

## Current device state

| Item | Value |
|---|---|
| Bootloader | ✅ **Officially unlocked** (Mi Unlock CN 7.6.727.43 + UltraSurf, as agreed) — device wiped and booted |
| Current firmware | **`OS2.0.204.0.VBNTWXM`** — HyperOS 2.0.204.0 (Taiwan), Android 15 |
| Matching package | `dew_tw_global_images_OS2.0.204.0.VBNTWXM_15.0` — 5.2GB fastboot from [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) (confirmed available) |
| Root | ✅ — **BakaSU manager patch on `init_boot`** (no Magisk — the manager refuses to patch init while another root exists; we restored stock init_boot first, then the manager accepted and root works) |
| Golden dd backup | ✅ — `scripts/dew-golden.sh` v2: **ok=66 skip=4 fail=0** (super fully dumped, 9.2GB) — stored on PC + external drive |
| Actual kernel version | ✅ `6.6.89-android15-8-g5a0ffb447c1d-ab13771415-4k` (from `uname`, Dec 9, 2026) — **not 6.6.58** as MiCode suggested; the kernel build uses AOSP `android15-6.6` with the same ABI and 4K pages |

## ⚠️ Major change: the firmware moved off the original plan

Everything was planned against `OS2.0.217.0.VBNMIXM` (Global). The device now runs **TW 2.0.204** — older than 217 and a different region:

1. **Never flash any file from the Global 217 package** on this device (init_boot/boot/vendor_boot/vbmeta) — version/region mismatch = bootloop.
2. All `dew-stock/` (golden archive) files must come from the **`dew_tw_global_images_OS2.0.204.0.VBNTWXM_15.0`** package — keep the old 217 files in a separate folder so they never mix in.
3. NOSS8's rule stands: **a patched init_boot must literally match the installed firmware** — i.e. the TW 2.0.204 build.
4. OrangeFox's byte-match proof (RECOVERY-BUILD §2) was against Global 217 — we re-verify after root: dump vendor_boot from the device itself and compare fstab/DTB before any flash.
5. The upside: 2.0.204 is older than 217 — no anti-rollback risk, and it is Android 15 exactly as the project needs (no OTA whatsoever).

## The kernel project — status as of Dec 10, 2026 (diagnosis in progress)

The full build pipeline lives on GitHub Actions (`.github/workflows/boot-custom.yml` + `scripts/kernel_ci_build.py`): AOSP `android15-6.6` @ `5a0ffb447c1d` (a literal match of the running kernel) + the device's real config from `/proc/config.gz` (4K pages) + clang `llvm-r536225` + the stock release string + `boot.img` repacked with a stock-identical v4 header. The MODVERSIONS wall was solved by pinning CRC signatures (a genksyms patch — the full story in [docs/en/MODVERSIONS.md](MODVERSIONS.md)).

| Experiment | Result |
|---|---|
| **v0.1 full** (BakaSU + SUSFS + CRC pinning) — ABI_OK: match 1537 / mismatch 0 / missing 550 (inter-module symbols) | ✅ built + ✅ flashed + ❌ **bootloop** → stock restored successfully |
| **v0.2 100% clean** (`build_variant=clean` — no BakaSU, no SUSFS, no CRC pinning) — run `48376101235` | ✅ built + ✅ flashed + ❌ **the exact same loop** |

**The decisive conclusion (Dec 10):** the additions (BakaSU/SUSFS/CRC pinning) are **not** what causes the loop — **the build recipe itself** produces a non-booting kernel even when source, config and outputs all match. The remaining suspects:
1. **Stale/mismatched config:** the device's IKCONFIG may be an old file rather than the real production build → ready next test: `config_variant=kasan_off` (disable the KASAN family).
2. **Compiler/version difference:** clang `r536225` may not be the exact toolchain X used for the firmware build.
3. Extra details in the unpack/repack recipe — considered unlikely (the gzip format and header match the stock image byte-for-byte).

Crash records: `/data/vendor/aee_exp/db.fatal.*.KE` (the `.dbg` files are fully obfuscated/encrypted — reading them is blocked). The rules stand: every test flash is followed by restoring `boot_a.img` from the golden backup — the device is healthy now and root works.

## What's next — order (Phase 2 of the MASTER-PLAN)

1. [x] **Documentation gate:** `fastboot getvar all` + `ls /dev/block/by-name` → the `dumps/` folder in the repo
2. [x] TW 2.0.204 package downloaded → `init_boot.img` + `boot.img` + `vendor_boot.img` + `vbmeta.img` extracted → `dew-stock/` (+ SD copy)
3. [x] **Root:** patched on the phone → `fastboot flash init_boot` → `su -c id` = uid=0 (now via the BakaSU manager patch)
4. [x] **Golden backup:** `scripts/dew-golden.sh` v2 → all partitions (except userdata) on the PC + SD
5. [x] Kernel build pipeline running on GitHub Actions — first full image (v0.1) and clean image (v0.2) both built; both bootloop → diagnosis via the build ladder (see the section above)

## Standing rules (unchanged)
No flash without `fastboot devices` + a verified file · charge ≥30% · never yank the cable (wait 30s) · no MiFlash clean-all · bootloop = restore only the flashed partition from dew-stock/ · **no OTA ever**

---

## 🔒 FINAL CLOSURE (Dec 10, 2026 evening) — project closed successfully, via a different path

**The user's final decision: the boot.img custom-kernel project is SHELVED FOREVER** (v0.2, 100% clean, produced the exact same bootloop = the build recipe itself is the problem on LK/AVB0 — full story above). **The best proof that this was right: the final solution came from the opposite direction:**

> ✅ **Final root = without touching boot.img and without building a kernel:**
> - **LKM** root via `init_boot` (official BakaSU manager patch) — working.
> - **SUSFS as a module** (`susfs_guard_lkm` from susfs4ksu-for-lkm) on the STOCK kernel — 10 live /proc nodes.
> - Spoofed **MiuiSystem** manager + our-signed `ksu.ko` (Custom entry) — public release.
> - **Root-detection result: 100% undetected** · zero bootloops from day one to the last.
>
> 👉 Full project & final docs: **[OctopusAssem/dew-lkm-susfs](https://github.com/OctopusAssem/dew-lkm-susfs)**
> 🎁 Download: **[MiuiSystem v1.0.1-miui](https://github.com/OctopusAssem/MiuiSystem/releases/tag/v1.0.1-miui)** · 📢 XDA announcement in workshop thread 4811710.

**What remains in this repo = a treasure:** the golden dump (`scripts/dew-golden.sh`) + the partition archive + the diagnosis docs (MODVERSIONS/ABI) — valid references for any future work on dew or any MTK GKI device.

### Credits & thanks
- The **BakaSU** team · **simonpunk** (susfs4ksu) · **inforcqb** (susfs4ksu-for-lkm — the key to SUSFS on a stock kernel).
- The dew community: **PTX64** · **kmoell** (OrangeFox) · **linastorvaldz** (recovery tree).
- **BrowserCode Agent** — analysis, diagnosis, CI, docs and the release.
