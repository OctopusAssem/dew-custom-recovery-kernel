# PLAN — unlock-day steps (Tuesday, Dec 8, evening) and beyond

> [🇪🇬 العربية](../PLAN.md) | **🇬🇧 English**

> ⚠️ **The comprehensive plan: [MASTER-PLAN.md](MASTER-PLAN.md)** — this file is the short version; the main plan holds the verification gates, emergencies, and rules.
> The governing rule: **the official unlock only** (we are already inside the 72h Mi Unlock wait).
> Forbidden: any SIM swap or Mi account logout before the unlock completes.

## Phase 0 — before unlock (today)
- [x] Study the XDA hub + collect sources (this repo)
- [x] Understand the GKI/VAB structure and answer the flashing questions
- [x] Research and document the correct root method → **[ROOT.md](ROOT.md)**
- [ ] Download the dew fastboot ROM `OS2.0.217.0.VBNMIXM` (7.3GB) and keep it — from [mifirm](https://mifirm.net/model/dew.ttt#global) (it holds the stock `init_boot.img` for rollback and patching)
- [ ] Prepare the PC: platform-tools (latest adb + fastboot) + MTK drivers

## Phase 1 — unlock day (Tuesday evening)
1. [ ] **A full backup** of everything (the official unlock wipes the device!)
   - important photos/files → PC or Drive
   - app lists (WhatsApp backup etc.)
2. [ ] Complete the unlock with Mi Unlock Tool on Windows (the wait already passed)
3. [ ] Verify: `fastboot oem device-info` → `unlocked: yes` (or `getvar unlocked`)
4. [ ] Document the final reference (or just run the ready `scripts/document-device.sh`, which does all of it automatically):
   ```bash
   fastboot getvar all 2>&1 | tee getvar-all.txt
   adb shell ls -l /dev/block/by-name > by-name.txt
   ```
   → upload to `dumps/` in this repo
5. [ ] Set the device up again (no OTA updates — staying on 15 + enable USB debugging)

## Phase 2 — root (same day or after)
- [ ] Download the stock `init_boot.img` from the fastboot ROM (exactly our build — a different one is fatal)
- [ ] Patch with Magisk **on the phone** → flash to **init_boot** (not boot!) — details and emergencies in [ROOT.md](ROOT.md)
- [ ] Test: the device boots + Magisk working
- [ ] Pull `/proc/config.gz` + the stock `vendor_boot` (for documentation and matching)

## Phase 3 — the custom recovery
- [ ] Test the ready OrangeFox R12.0 A15 image (see [RECOVERY-BUILD.md](RECOVERY-BUILD.md))
- [ ] Flash + test `fastboot reboot recovery`
- [ ] The first full backup from the recovery (boot/init_boot/vendor_boot/vbmeta/super)

## Phase 4 — the custom kernel (ReSukiSU/BakaSU + SUSFS)
- [ ] Clone the MiCode `dew-v-oss` source + set up the build
- [ ] First tweaks (conservative): light undervolt / scheduler tuning / logging off
- [ ] Build + package AnyKernel3 + test `fastboot boot` before flashing
- [ ] Flash to boot + watch stability for two days

## The permanent rules
- 🚫 No OTA ever — staying on `OS2.0.217.0.VBNMIXM`
- 🚫 Never `fastboot flash recovery` — the partition does not exist
- 🚫 Never flash super from bootloader mode (fastbootd only — and we don't need it anyway)
- ✅ Any flash → a copy of the stock image first
- ✅ Any new phase → documented here + the status updated

## A final note (from studying the Vies-peter story on XDA)
A bricked dew has no known rescue. Whatever happens, **the backups and the saved stock firmware are the only safety line**.
