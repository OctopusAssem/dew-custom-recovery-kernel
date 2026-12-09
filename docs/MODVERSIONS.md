# MODVERSIONS wall — why AOSP-GKI kernels cannot boot dew (2026-12-09)

## The finding

The 167 vendor modules in `vendor_boot` of `OS2.0.204.0.VBNTWXM` carry
`__versions` tables (modversions) and `vermagic=6.6.89-android15-8-gbacbca08604e-4k
SMP preempt mod_unload modversions aarch64`.

We built BakaSU+SUSFS kernels from **two independent sources** and compared
`Module.symvers` against the modules' recorded CRCs (2087 imported symbols,
extracted from the `__versions` ELF sections, 64-byte stride: crc@0, pad@4,
name@8 — zero cross-module conflicts, memset=0xdcb764ad, _printk=0x92997ed8):

| source tree | crc match | missing | mismatch |
|---|---|---|---|
| AOSP android15-6.6 @ 5a0ffb447c1d (the kernel the device runs) | 459 | 550 | 1078 |
| MiCode `dew-v-oss` (Xiaomi's published tree, 6.6.58) | 459 | 551 | 1077 |

The per-symbol CRCs are **identical between the two public trees** and
**identically different from the modules** for every mismatched symbol.

## The smoking gun

`__arch_copy_from_user(void *to, const void __user *from, unsigned long n)`
takes no struct at all — its genksyms CRC must be identical for any build of
the same kernel version. Both public trees produce `0x12a4e128`; the modules
record `0x2be0c009`. Since the modules DO load on the running stock kernel,
the **running kernel must export `0x2be0c009`** — i.e. Xiaomi's internal
build uses a different CRC convention/toolchain than anything public
(private patches, different clang/genksyms pipeline, or pinned ABI table).

Also missing: 550 symbols exist in NO public tree (MTK/MIUI private exports:
`DAL_*`, `adapter_dev_*`, `mtk_*` tracepoints, `mi_*`…).

## Consequences

1. A custom kernel from ANY public source cannot load the stock vendor
   modules → the device boots with no touch/storage/etc. This is exactly why
   the GKID 6.6.144 GKI kernel bootlooped (not a bad flash).
2. Pinning our CRCs to the modules' values (`__crc_` override) would make
   modules load, but if the real ABI (struct layouts) genuinely differs the
   result is memory corruption — russian roulette, not a fix.
3. `uname -r` (5a0ffb447c1d) matching AOSP does NOT mean the ABI matches.

## Open question (needs one device command)

    adb shell su -c "grep -E '__crc_(arch_copy_from_user|memset|alloc_pages)\$' /proc/kallsyms"

- If the running kernel shows `0x2be0c009` for __arch_copy_from_user →
  Xiaomi's private tree really differs → the only full-custom path is
  **rebuilding the 167 vendor modules from the same tree as the kernel**
  (kernel + custom vendor_boot with rebuilt modules — weeks of work).
- If it shows `0x12a4e128` (our value) → the modules' table values for such
  symbols are never checked → CRC pinning becomes safe → a pin-build of the
  BakaSU+SUSFS kernel would boot with stock modules.

## What works already

- CI pipeline (`scripts/kernel_ci_build.py` + `.github/workflows/boot-custom.yml`,
  `source_mode` = `aosp` | `micode`): fetches the tree, integrates BakaSU
  (full clone with `.git` at `drivers/kernelsu/kernel`), applies SUSFS
  (`gki-android15-6.6` patch + `kbuild/susfs-fixup.patch`), builds with
  AOSP clang r536225 (llvm-r536225 branch), runs the 2087-symbol ABI check
  with detailed report, repacks `boot_custom.img` with the official stock
  header (page size 4096, header v4). Both modes complete green.
- `kbuild/abi_symbollist.raw` (the 2087 symbols) feeds both
  `TRIM_UNUSED_KSYMS` and `gki_module_unprotected.h` (`MODULE_SIG_PROTECT`).
- Stock fallback proven: flash `boot_a.img` from the golden dump to restore.
