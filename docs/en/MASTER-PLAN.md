# 🛡️ MASTER PLAN — the complete success plan (dew · Redmi 15C 25078RA3EA)

> [🇪🇬 العربية](../MASTER-PLAN.md) | **🇬🇧 English**

> **Design principle:** at every moment of this project there must be a prepared, tested way back to a working device. No step here is "without a way back".
> **No test point, no opening the device, no hardware tools** — everything is done via software (Mi Unlock + fastboot + Magisk + OrangeFox).
> Last updated: Dec 6, 2026 — execution day: **Tuesday, Dec 8, evening**.

---

## 📐 The safety principle (why this plan is tight)

| Layer | Protection |
|---|---|
| 1. Personal data | Full copy on the PC **before** unlocking the bootloader (unlocking wipes the device) |
| 2. Critical boot images | Stock `init_boot` + `boot` + `vendor_boot` + `vbmeta` downloaded and verified **today** (before any pressure) |
| 3. Full firmware | The official fastboot ROM `OS2.0.217.0.VBNMIXM` (7.3GB) on the PC — the ultimate escape hatch for any boot failure |
| 4. Actual partition backups | After root: `dd` of every partition (except userdata) to the PC + SD — a real map from **your own device** |
| 5. Flashless testing | Any kernel/modification is first tested via `fastboot boot` (from RAM — zero writes to the device) |
| 6. Discipline | Verification gates before every phase — if a gate fails = stop, no "let's try" |

**Maximum residual risk (cannot be removed by software):** a cable disconnect while writing a critical partition (a few seconds per partition). That is exactly what the discipline rules in §7 mitigate — in practice they reduce it to near zero.

---

## Phase 0 — Today (Friday/Saturday/Sunday/Monday): full preparation

### 0.1 Download and prepare files
- [ ] **The official fastboot ROM `dew_global_images_OS2.0.217.0.VBNMIXM_15.0`** (7.3GB) from [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) → extract → immediately take:
  - `images/init_boot.img` ⭐ (the heart of the root project)
  - `images/boot.img` + `images/vendor_boot.img` + `images/vbmeta.img` (and `vbmeta_system.img` if present)
  - Keep them in a `dew-stock/` folder on the PC + a second copy on SD/USB stick
- [ ] **Magisk APK** latest: [github.com/topjohnwu/Magisk/releases](https://github.com/topjohnwu/Magisk/releases)
- [ ] **OrangeFox R12.0 A15** (ready — do NOT flash yet): [kmoell/dew-fox release](https://github.com/kmoell/dew-fox/releases) — `OrangeFox-R12.0_A15-Unofficial-dew.img`
  - Verify: `md5sum` = `8aef0b5138882d6eb3090deaab5bf7cf`
- [ ] **platform-tools** latest (adb + fastboot) on Windows
- [ ] **Mi Unlock Tool** (the same CN tool `7.6.727.43` that worked + UltraSurf VPN as before)
- [ ] A second copy of every critical file on external storage

### 0.2 Prepare the device (before unlock)
- [ ] Charge ≥ 80%
- [ ] **No SIM swap, no Mi account logout, no factory reset** — until the unlock completes (the binding is active and the 72h wait is running)
- [ ] Confirm the version in Settings → About → OS version = `2.0.217.0.VBNMIXM` (the build everything is based on)

### 0.3 Personal data backup (the most important — unlocking wipes everything)
- [ ] Photos/videos/files → USB cable → full copy to the PC (the ~68GB in use)
- [ ] WhatsApp: enable backup + export chats locally + **the 64-digit encryption key** if encrypted backups are on
- [ ] Authenticator/2FA: export Google Authenticator accounts or note alternatives
- [ ] Contacts → Google sync
- [ ] SMS/call log: a backup app → file to the PC
- [ ] A list of important apps (screenshot of the app drawer) — for reinstalling
- [ ] ✅ **Gate 0.3:** open the PC and look at the backup yourself — if unsure, repeat. Do not reach Tuesday unsure.

---

## Phase 1 — Tuesday evening: unlock the bootloader (100% official)

> The official unlock is the only supported route on dew (NOSS8: "This device is global, unlocking is always possible"). Unlocking **wipes the data** — intended and known.

1. [ ] Data backup confirmed from §0.3 ✅
2. [ ] Run UltraSurf VPN → run Mi Unlock Tool (CN) → sign in with the bound Mi account
3. [ ] The tool should see the wait is over → **Unlock** → the device wipes and reboots
4. [ ] Quick first setup: connect Wi-Fi, sign into Google (skip full restore for now — finish Phase 2 first)
5. [ ] Immediately after setup:
   - Settings → About → tap Build number ×7 → Developer options
   - **USB debugging: ON** + **OEM unlocking: ON** (if prompted)
   - Settings → About → System update → ⚙️ → **turn off automatic download**
   - Developer options → **Auto system updates: OFF**
6. [ ] Verify the unlock:
   ```bash
   adb reboot bootloader
   fastboot oem device-info          # unlocked: yes
   fastboot getvar all 2>&1 | tee getvar-all.txt
   fastboot reboot
   adb wait-for-device && adb shell ls -l /dev/block/by-name > by-name.txt
   ```
7. [ ] Upload `getvar-all.txt` + `by-name.txt` to the `dumps/` folder in this repo (final partition-map documentation)
8. [ ] ✅ **Gate 1:** `unlocked: yes` + the device boots normally + `by-name.txt` shows `boot/init_boot/vendor_boot/super` — if any of those is missing: **stop and post the log in the chat before any further step.**

---

## Phase 2 — Tuesday night: root + the golden backup

> Full details and sources: [ROOT.md](ROOT.md)

1. [ ] Move `dew-stock/init_boot.img` to the phone → install the Magisk APK
2. [ ] Magisk → **Install → Patch firmware / image** → select `init_boot.img` → result: `magisk_patched-*.img` in Download
3. [ ] Pull and flash:
   ```bash
   adb pull /sdcard/Download/magisk_patched-*.img .
   adb reboot bootloader
   fastboot devices        # must show up before continuing — no flashing without this check
   fastboot flash init_boot magisk_patched-*.img
   fastboot reboot
   ```
   ❗ The partition is `init_boot` — **NOT boot** (the device's ramdisk lives there; boot has no ramdisk at all)
4. [ ] After booting: open Magisk → it asks for **Environment fix** → approve → reboot
5. [ ] Verify: `adb shell su -c id` → `uid=0(root)`
6. [ ] **The golden backup (full dd of the device's actual partitions):**
   ```bash
   bash scripts/dd-backup.sh        # copies every partition (except userdata) to /sdcard/dew-backup, then pulls to the PC
   ```
   - Move the output folder to the PC + a copy on SD
   - This is safety layer #4 — a real image of your device's exact state (nvram/persist/seccfg/metadata…)
7. [ ] ✅ **Gate 2:** root working + dd backup in two places. If root fails (bootloop): see [ROOT.md §Emergency](ROOT.md) — restore the stock `init_boot.img` only — **touch nothing else.**

---

## Phase 3 — after two stable days: the custom recovery

> Plan: test the ready A15 image (OrangeFox) and restore stock — the daily boot state stays clean.

1. [ ] Verify `OrangeFox-R12.0_A15-Unofficial-dew.img` md5 = `8aef0b5138882d6eb3090deaab5bf7cf`
2. [ ] Flash to vendor_boot:
   ```bash
   adb reboot bootloader
   fastboot flash vendor_boot OrangeFox-R12.0_A15-Unofficial-dew.img
   fastboot reboot recovery
   ```
3. [ ] Inside recovery test: does touch work? — if touch hangs: remove the screen lock PIN first, or hold Vol+ and Vol− together
4. [ ] **Full backup from the recovery** (storage: SD) — boot/vendor_boot/data/…
5. [ ] Restore stock (the daily driver stays clean):
   ```bash
   fastboot flash vendor_boot vendor_boot.img    # the stock one from dew-stock/
   fastboot reboot
   ```
6. [ ] Confirm the system boots normally
7. [ ] ✅ **Gate 3:** a real recovery tested + a recovery-made backup + stock restored — meaning you now have a rescue box ready for every later phase.
   - **Alternative:** if you want the recovery always present — keep it instead of restoring (your choice), but a future official update would require restoring stock first.

---

## Phase 4 — next week: the custom kernel

> Details: [KERNEL.md](KERNEL.md)

1. [ ] Pull the real config: `adb shell su -c 'cat /proc/config.gz' > config.gz`
2. [ ] Clone the kernel: `git clone https://github.com/MiCode/Xiaomi_Kernel_OpenSource -b dew-v-oss` (6.6.58 — android15-6.6)
3. [ ] Build with clang (AOSP toolchain) + conservative tweaks first
4. [ ] Package with AnyKernel3 → produce `boot_custom.img` (header v4, kernel + empty ramdisk)
5. [ ] **The zero-risk test:**
   ```bash
   adb reboot bootloader
   fastboot boot boot_custom.img      # boots from RAM — no writes to the device at all
   ```
   - Booted fine? great. Hung/bootlooped? **a normal reboot = instantly back on stock** (nothing was flashed).
6. [ ] After a successful test + a full day of running via fastboot boot: `fastboot flash boot boot_custom.img` — with `dew-stock/boot.img` ready for rollback.
7. [ ] ✅ **Gate 4:** custom kernel running + an hour of uptime with no random reboots.

---

## §7 Discipline rules (what prevents unintended errors)

The same in every phase — no exceptions:

1. **Before any flash command:** did `fastboot devices` show up? + is the partition in the command literally the one in the plan? (visually read the line before Enter)
2. **No flashing without a verified file** — md5/sha256 of the image before flashing (the scripts below do this)
3. **Charge ≥ 30%** before any flashing session
4. **Two original data cables ready** — if any flash is interrupted: **do not yank the cable in panic** — wait 30 seconds first (it usually finishes), and only if confirmed interrupted: follow §8
5. **The PC:** no pending Windows Update, no USB suspend (power options → USB selective suspend = Disabled), nothing else running during a flash, a rear USB port directly on the motherboard (not a hub)
6. **Never:**
   - ❌ `fastboot flash recovery …` — the partition does not exist (explained in FLASH-GUIDE)
   - ❌ flash any image for **tornado/5G** or Android 16 (OS3.x) — wrong family
   - ❌ flash super/dynamic partitions from bootloader mode
   - ❌ MiFlash "clean all" as a fix for small problems — that is exactly what killed Vies-peter (the moment a bootloop appears: restore only the single offending partition from dew-stock/)
   - ❌ any pre-patched image made by someone else — a Magisk patch is made on your device only
   - ❌ any OTA/update — you are on Android 15 and the whole project is built on `OS2.0.217.0.VBNMIXM`
7. **If a bootloop happens after any flash:** one rule — **restore the same partition you flashed from the stock copy** (all in dew-stock/). No scenario in this plan ever needs more than that.

---

## §8 The emergency matrix (what maps to what)

| Problem | The fix, in order |
|---|---|
| bootloop after flashing init_boot (root) | `fastboot flash init_boot dew-stock/init_boot.img` → reboot |
| bootloop after flashing boot (kernel) | `fastboot flash boot dew-stock/boot.img` → reboot |
| The device no longer boots to system after a recovery flash | `fastboot flash vendor_boot dew-stock/vendor_boot.img` → reboot |
| Not sure which partition caused it | Restore all three above, one by one (all small and verified) |
| Those commands don't work | Full fastboot ROM via MiFlash **with our exact build** — but that is the last resort, on a UPS, with a good cable — and post the log in the chat first |
| Worst case (theoretical) | Restore partitions from the golden dd backup (Phase 2) — those are Xiaomi's own exact bytes |

---

## §9 Approved official references

| Reference | Link |
|---|---|
| The root recipe (local) | [ROOT.md](ROOT.md) |
| The correct flashing answer (local) | [FLASH-GUIDE.md](FLASH-GUIDE.md) |
| The partition map (local) | [PARTITIONS.md](PARTITIONS.md) |
| The POCO C85/dew ecosystem (local) | [ECOSYSTEM.md](ECOSYSTEM.md) |
| PTX64's post (fastboot flash init_boot) | [XDA post-90578841](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90578841) |
| NOSS8's warning (version matching) | [XDA post-90589552](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/page-2#post-90589552) |
| The warning story (the brick) | same page — post-90579533 → 90580423 |
| Official Magisk docs | [topjohnwu.github.io/Magisk/install](https://topjohnwu.github.io/Magisk/install.html) |
| Xiaomi's official kernel | [MiCode dew-v-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) |
| dew firmware | [mifirm.net/model/dew](https://mifirm.net/model/dew.ttt#global) |
| Device dumps | [PTX64/android_device_xiaomi_dew](https://github.com/PTX64/android_device_xiaomi_dew) |
| The ready OrangeFox | [kmoell/dew-fox](https://github.com/kmoell/dew-fox) |
| The recovery tree | [linastorvaldz/recovery_xiaomi_dew](https://github.com/linastorvaldz/recovery_xiaomi_dew) |
| XDA hub (the main thread) | [Information, code/sources — Redmi (Note) 15(C)](https://xdaforums.com/t/information-codesources-for-the-xiaomi-redmi-note-15-c-series.4776542/) |

---

## Summary (timeline)

| When | Event | Gate |
|---|---|---|
| **Today + tomorrow** | §0 — download everything + back up data + prepare | 0.3 |
| **Tuesday evening** | §1 — official unlock + documentation | 1 |
| **Tuesday night** | §2 — root + the golden dd backup | 2 |
| **Thursday/Friday** | §3 — test OrangeFox + restore stock | 3 |
| **Next week** | §4 — custom kernel (fastboot boot first) | 4 |

Every phase has a prepared, paid-in-advance way back — **there is no single moment in this plan where the device is left to luck.**
