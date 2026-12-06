# RECOVERY-BUILD — the 100% custom recovery recipe for `OS2.0.217.0.VBNMIXM`

> [🇪🇬 العربية](../RECOVERY-BUILD.md) | **🇬🇧 English**

> Verified Dec 6, 2026. The decision and recipe below are **based on actual file matching**, not opinions — see §2 (the evidence).

---

## 1) The decision: OrangeFox as the base (not TWRP) — with evidence

| Criterion | TWRP (dew) | **OrangeFox (dew)** ✅ |
|---|---|---|
| Ready image | ❌ WIP trees, no images | ✅ **`OrangeFox-R12.0_A15-Unofficial-dew.img`** (64MB vendor_boot) — [kmoell/dew-fox](https://github.com/kmoell/dew-fox) |
| Build tree | [kirillfrank234-dev/twrp_dew](https://github.com/kirillfrank234-dev/twrp_dew) (OS3.0.305 — Android 16, not our build) + experimental twrpdtgen trees | ✅ [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) — a complete tree (fstab + DTB + bootctrl + vintf) |
| Match to our build | undecided | ✅ **proven by bytes** (§2) |
| Internal base | TWRP | TWRP **+** stronger features (partition tools, richer backups, better UI) — OrangeFox = "more" TWRP |
| A success precedent in the family | — | ✅ (0xra0 → OrangeFox on the 5G sibling actually booted) |

**Final decision:** we build **OrangeFox** — it is TWRP underneath anyway, so nothing is lost — and the "linking" with both teams is in §5.

## 2) The decisive evidence — the tree literally matches our firmware

We compared the `linastorvaldz` tree with our extracted firmware files (the PTX64 repo, the `dew_global_images_OS2_0_217_0_VBNMIXM` branch):

| File | Comparison result |
|---|---|
| `fstab.mt6768` | ✅ **byte-identical** (8057 bytes — the same blob) |
| `prebuilt/dtb` | ✅ **byte-identical** (147602 bytes — git blob sha `ee4d5d8e` in both) |
| `modules.load.recovery` | ⚠️ slightly different (2738 vs 2760 bytes) — the tree loads a narrower module list for recovery mode — we align it from our dump at build time |

Meaning: the ready A15 image **was built against our exact build** — and our custom one builds from the same tree (with our improvements) — the only delta we introduce is in §3.

## 3) The build recipe (our 100% custom version)

### 3.1 Preparation (as soon as root is done — MASTER-PLAN Phase 2)
1. Clone the tree: `git clone https://github.com/linastorvaldz/recovery_xiaomi_dew -b fox-14.1 device/xiaomi/dew`
2. **Match the real dump:**
   - `adb shell su -c 'cat /proc/cmdline'` + `fastboot getvar all` (from unlock day)
   - Compare `recovery/root/lib/modules/modules.load.recovery` with the stock one from `vendor_boot/ramdisk/...` of `OS2.0.217.0.VBNMIXM` and take the stock one if anything differs
   - Confirm `prebuilt/dtb` still matches our `vendor_boot.img-dtb` (or update it from the firmware if Xiaomi ships an update)
3. **UI fixes (honest polish):** `fox_dew.mk` has `OF_SCREEN_H := 2400` — a value carried from another device (our panel is 720×1600) — we set: `OF_SCREEN_H := 1600` + tune `OF_STATUS_H` after the first test boot

### 3.2 Building
- **Manifest:** the same one kmoell's image was built with (fox_16.0 / AOSP 15) — the manifest and scripts are documented in his repo, we clone them for ours
- **CI:** we add `.github/workflows/recovery.yml` in this repo modeled on kmoell's workflow — building in the cloud (like the rosemary experience — local machines don't build kernels)
- **Output:** a single `vendor_boot` image (64MB) — no separate recovery.img (see [FLASH-GUIDE](FLASH-GUIDE.md) — the partition does not exist)

### 3.3 Testing and publishing
1. `md5sum` of the produced image → documented here in the repo
2. There is no fully flashless test for vendor_boot (as explained) — so the first test happens inside the MASTER-PLAN Phase 3 window: flash → test touch/decryption/backup → restore stock
3. On success: **publish the image as a Release in this repo** + notify both teams (§5) + update the XDA hub (via our post or a message to the OP)

## 4) Known failure modes and fixes (from the family's real experiences)

| Symptom | Likely cause | Fix |
|---|---|---|
| Touch dead in recovery | screen-lock PIN / touch module | remove the PIN before flashing, or hold Vol+ and Vol− (documented in dew-fox) |
| /data won't open (encrypted) | FBE metadata | the tree builds with `TW_INCLUDE_FBE_METADATA_DECRYPT` — if it happens: add vendor sepolicy from our dump |
| The device no longer boots to system after the recovery | vendor_boot missing resources | **restore immediately:** `fastboot flash vendor_boot dew-stock/vendor_boot.img` |
| The recovery doesn't boot at all | wrong family image (tornado/OS3) | verify the image is dew 4G + A15 (the ECOSYSTEM §3 rule) |

## 5) The developer links (officially open)

| Party | Link | Status |
|---|---|---|
| **PTX64** (the original dumps) | [issue #1 in his device repo](https://github.com/PTX64/android_device_xiaomi_dew/issues/1) | ✅ open |
| **kmoell** (the OrangeFox A15 image) | [issue in dew-fox](https://github.com/kmoell/dew-fox/issues/1) | ✅ open |
| **linastorvaldz** (the build tree) | [issue in recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew/issues/1) | ✅ open |
| The official OrangeFox team | the build stays unofficial with credit (like the rest of the family) — we notify them with the result after success | ⏳ after the first successful build |
| The official TWRP team | the dew tree is not official yet — filed after our build | ⏳ later |
