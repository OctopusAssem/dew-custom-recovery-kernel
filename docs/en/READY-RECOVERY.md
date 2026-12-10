# 🦊 Ready-made Recovery — OrangeFox R12.0 for Redmi 15C / POCO C85 (dew)

> [🇪🇬 العربية](../READY-RECOVERY.md) | **🇬🇧 English**
> **This is a fully standalone page** — anyone with a Redmi 15C or POCO C85 (dew) can follow it with zero prior knowledge.

---

## ✅ Compatibility — read first

| Requirement | Details |
|---|---|
| Device | **Redmi 15C (4G) / POCO C85 (4G)** — codename `dew`, SoC **MT6768** |
| ❌ **Never on** | Redmi 15C **5G** / 15R / 17C / POCO C85 **5G** — those are a different family (`tornado`) with a different SoC; flashing can hard-brick them |
| OS | HyperOS **Android 15** (tested on `OS2.0.204.0.VBNTWXM` and `OS2.0.217.0.VBNMIXM`) |
| Bootloader | **Officially unlocked** (Mi Unlock) — required, and unlocking **wipes all data**, so back up before unlocking |

**What is this?** OrangeFox custom recovery (built on TWRP) — installs zips, makes backups, flashes ROMs and mods. This device has **no `recovery` partition** — the recovery is flashed to a partition named **`vendor_boot`**. That is why `fastboot flash recovery` **fails** — that is normal, not a mistake.

---

## 📥 Step 1 — Download & verify

Download the image (exactly 64 MB) — **from here (our release, fingerprint-verified):**

**https://github.com/OctopusAssem/dew-custom-recovery-kernel/releases/download/recovery-ready/fox.img**

The same file from the original developer:

**https://github.com/kmoell/dew-fox/releases/download/OrangeFox-R12.0-dew/OrangeFox-R12.0_A15-Unofficial-dew.img**

This is the same image tested in this project — match one of these fingerprints before anything else:

| Fingerprint | Value |
|---|---|
| **MD5** | `8aef0b5138882d6eb3090deaab5bf7cf` |
| **SHA-256** | `6ea8ca56a2f6c6db2d161a6c63d04be8fc5728612199e1a2c31b45121d68ce72` |
| Size | `67108864` bytes (64 MB) |

```bash
md5sum OrangeFox-R12.0_A15-Unofficial-dew.img      # must print 8aef0b51...
# if it differs → do NOT flash. Download again.
```

---

## 🧰 Step 2 — Prepare

1. **Back up your data** (photos, files) — flashing itself does not wipe, but any mistake afterwards might.
2. **ADB + Fastboot** working on your PC ([Platform Tools](https://developer.android.com/tools/releases/platform-tools)).
3. **Charge ≥ 30%.**
4. **USB debugging** enabled in developer options.
5. **Back up YOUR `vendor_boot` first** (your personal restore copy):
   ```bash
   adb shell su -c "dd if=/dev/block/by-name/vendor_boot of=/sdcard/vendor_boot_mine.img"
   adb pull /sdcard/vendor_boot_mine.img .
   ```
   (Requires root. Without root: extract `vendor_boot.img` from the fastboot package matching your exact firmware — download links in [docs/en/ECOSYSTEM.md](ECOSYSTEM.md).)

---

## ⚡ Step 3 — Flash (3 commands)

```bash
# 1) make sure the device is visible
fastboot devices

# 2) flash the recovery to vendor_boot (enter the bootloader first with: adb reboot bootloader)
fastboot flash vendor_boot OrangeFox-R12.0_A15-Unofficial-dew.img

# 3) boot straight into recovery
fastboot reboot recovery
```

**Manual entry** (phone off, no PC needed): hold **Volume+ + Power** together until the menu opens.

**A/B (VAB) note:** the flash goes to the currently active slot — that is correct, touch nothing else.

> ✅ **Our test result (Dec 9, 2026):** the recovery booted first try — touch and menus work 100% on `OS2.0.204.0.VBNTWXM` — and we restored stock afterwards using the commands below, successfully.

---

## 🔙 Back to stock (always available)

If you want to return, or you hit a bootloop — **flash the original vendor_boot image** from your backup (step 2.5) or from your firmware's fastboot package:

```bash
fastboot flash vendor_boot vendor_boot_mine.img     # or vendor_boot.img from the firmware
fastboot reboot
```

**Golden rule:** a loop after flashing recovery/kernel = restore **only the partition you flashed** — never MiFlash, never clean-all.

---

## 🛟 Common problems

| Problem | Fix |
|---|---|
| `partition 'recovery' not found` | Normal — the partition does not exist on this device. Use `vendor_boot` as above |
| `waiting for device` in fastboot | Not in the bootloader — run `adb reboot bootloader` first |
| Recovery opens but touch does not work | Make sure you downloaded the exact image (md5) — our tested build has working touch |
| Device loops after flashing | `fastboot flash vendor_boot <stock image>` — returns instantly |
| After an official OTA | The recovery gets overwritten — re-flash it with the same commands |

## ⚠️ Notes
- This ready recovery is **not root** — rooting is a separate topic ([docs/en/ROOT.md](ROOT.md)).
- Fastboot flash files must match **your exact firmware** (region + version) — mixing builds = bootloop.
- Never flash below 30% battery and never yank the cable during a flash (if it stops, wait 30 seconds before anything).

---
*Image from [kmoell/dew-fox](https://github.com/kmoell/dew-fox) — thanks for building it. Documentation and real-device testing in this project.*
