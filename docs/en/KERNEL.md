# Custom Kernel — the final goal: a ReSukiSU (BakaSU) + SUSFS kernel for dew

> [🇪🇬 العربية](../KERNEL.md) | **🇬🇧 English**

> **Dec 6, 2026 — the goal is now locked in:**
> a custom kernel containing **ReSukiSU** (renamed: **BakaSU** — [ReSukiSU/ReSukiSU](https://github.com/ReSukiSU/ReSukiSU)) root at the kernel level, which **serves SUSFS** — the same stack that worked successfully on your rosemary device.

---

## 1) Why KSU + SUSFS?

- **ReSukiSU/BakaSU** = a KernelSU fork with kernel-level su (root lives in the kernel) — better hiding and stability than app-side root
- **SUSFS** = a kernel-side layer that hides root artifacts (filesystem/shell namespace) — **it requires kernel patches** — without it there is no real hiding against root detectors
- The approved combination: **a kernel with CONFIG_KSU + susfs patches + the BakaSU manager** — which is exactly what worked on the sibling device:

> **A proven precedent inside the dew family itself** — [0xra0/Dew_Kernel](https://github.com/0xra0/Dew_Kernel): a **BakaSU + SUSFS v2.3.0 kernel on GKI 6.6.118** for a dew-family device (the EEA Android 16 build), packaged with AnyKernel3 which patches the active slot's `boot` — it actually worked. So the method is **proven on the dew family** — we apply it to our build (Android 15 / 6.6.58).

## 2) The hard constraints on dew (nothing changes here)

| Item | Value | Impact on the build |
|---|---|---|
| KMI | **android15-6.6** | the kernel must be built from an `android15-6.6` source — the sublevel (58 or a higher 6.6.x) may shift as 0xra0 did (118); the KMI itself is stable |
| Xiaomi's source | [MiCode dew-v-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) (6.6.58) | from it: the defconfig + dtb + any device-specific tweaks |
| Ramdisk | **empty** in boot | only the kernel is flashed — AnyKernel3 patches boot and installs the Image |
| Modules | ~140 `.ko` in vendor_boot (+ vendor_dlkm/system_dlkm) | they load from the device itself — the new kernel must keep KMI symbol-list compatibility |
| Header | v4 | modern AnyKernel3 packaging |

## 3) The build pipeline (MASTER-PLAN Phase 4)

1. **The base:** the GKI `android15-6.6` source (aosp) — merged with MiCode `dew-v-oss` tweaks if needed
2. **The patches:**
   - susfs (latest — the sibling precedent: v2.3.0)
   - the ReSukiSU/BakaSU kernel driver (`CONFIG_KSU` + its susfs integration path — the repo has a susfs feature flag)
3. **The config:** the real `config.gz` from the device (after root) + `CONFIG_KSU` + the susfs options
4. **Packaging:** AnyKernel3 → a zip or boot_custom.img (header v4)
5. **The zero-risk test:** `fastboot boot boot_custom.img` (from RAM — zero writes) → a full day of running → only then `fastboot flash boot`
6. **The manager:** the BakaSU manager app (a spoofed build — you already have the recipe from the rosemary project)

## 4) Notes from the rosemary experience (apply literally)

- Kernel builds happen in the cloud (GitHub Actions) — never locally
- **The golden rule:** the golden dd backup (MASTER-PLAN Phase 2) before the first kernel flash — if anything flips, restoring the stock `boot.img` from `dew-stock/` takes two minutes
- The manager spoof recipe + nightly source are documented in the project files (manager_spoof_build_recipe.md / resukisu_nightly_update_source.md) — used when we reach that phase
- **No OTA ever** — the custom kernel + SUSFS are built for `OS2.0.217.0.VBNMIXM` — any update throws everything away

## 5) The kernel-specific references

- [ReSukiSU/ReSukiSU (BakaSU)](https://github.com/ReSukiSU/ReSukiSU) — latest v4.2.0-rc3 — GKI + susfs support stated in the README
- [0xra0/Dew_Kernel](https://github.com/0xra0/Dew_Kernel) — **the proven precedent** in the dew family: BakaSU + SUSFS + GKI 6.6 + AnyKernel3
- [MiCode dew-v-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/dew-v-oss) — the official kernel (6.6.58)
- [plrine/android_device_xiaomi_dew-kernel](https://github.com/plrine/android_device_xiaomi_dew-kernel) — prebuilt Image + dtb + vendor_dlkm/system_dlkm (a reference for the correct build shape)
- the KernelSU/SUSFS official docs (via the BakaSU repo)
