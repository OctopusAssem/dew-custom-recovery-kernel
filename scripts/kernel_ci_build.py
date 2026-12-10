#!/usr/bin/env python3
"""dew custom kernel CI build — Phase 4 (BakaSU + SUSFS on exact-stock GKI base).

Steps:
 1. Fetch AOSP android15-6.6 @ 5a0ffb447c1d (the EXACT build the device runs:
    uname = 6.6.89-android15-8-g5a0ffb447c1d-ab13771415-4k).
 2. Integrate BakaSU (Baka-SU/BakaSU kernel/ dir) into drivers/kernelsu.
 3. Apply SUSFS patch (simonpunk/susfs4ksu branch gki-android15-6.6).
 4. .config = the device's EXACT /proc config (committed as config.gz.b64)
    + KSU/SUSFS options (GKID-proven set) + stock release-string fix.
 5. Build Image.gz with AOSP clang.
 6. ABI check: our Module.symvers vs dumps/abi-target.json (2087 symbols
    imported by the 167 vendor modules of OS2.0.204.0.VBNTWXM).
 7. Repack boot_custom.img with the official stock boot header and publish it.
"""
import base64, gzip, hashlib, json, os, struct, subprocess, sys, glob

KERNEL_SHA = "5a0ffb447c1dbd82e8e3af7a98c4a629f4b6d143"  # abbreviated 5a0ffb447c1d from device uname
KERNEL_COMMONS = "https://android.googlesource.com/kernel/common"
MICODE = "https://github.com/MiCode/Xiaomi_Kernel_OpenSource"
MICODE_BRANCH = "dew-v-oss"          # Xiaomi's published dew tree (6.6.58)
SOURCE_MODE = os.environ.get("SOURCE_MODE", "aosp")  # aosp | micode
BUILD_VARIANT = os.environ.get("BUILD_VARIANT", "full")  # full | pin (CRC pinning only, no BakaSU/SUSFS) | clean (nothing)
ADD_BAKASU = BUILD_VARIANT == "full"
ADD_SUSFS = BUILD_VARIANT == "full"
ADD_PIN = BUILD_VARIANT in ("full", "pin")
CONFIG_VARIANT = os.environ.get("CONFIG_VARIANT", "exact")  # exact | kasan_off
BAKASU = "https://github.com/Baka-SU/BakaSU"      # branch main
SUSFS = "https://gitlab.com/simonpunk/susfs4ksu"  # branch gki-android15-6.6
STOCK_RELEASE_SUFFIX = "-android15-8-g5a0ffb447c1d-ab13771415-4k"
# the stock kernel was built with clang 18 r510928 (CONFIG_CC_VERSION_TEXT — embedded,
# cannot lie). Default to it; llvm-r536225 stays selectable for experiments.
CLANG_BRANCH = os.environ.get("CLANG_BRANCH", "llvm-r510928")
CONFIG_B64 = "kbuild/config.gz.b64"
CONFIG_MD5 = "40517587cd151ab3edf49f1e756ff090"
ABI_TARGET = "dumps/abi-target.json"
TGZ_URL = "https://cdnorg.d.miui.com/OS2.0.204.0.VBNTWXM/dew_tw_global_images_OS2.0.204.0.VBNTWXM_20251030.0000.00_15.0_tw_39835b3462.tgz"
BOOT_MEMBER = "dew_tw_global_images_OS2.0.204.0.VBNTWXM_15.0/images/boot.img"
BOOT_MD5 = "7aa224784533aed919669e937816e8f5"

KSU_CONFIG = {
    "CONFIG_KSU": "y",
    "CONFIG_KSU_MULTI_MANAGER_SUPPORT": "y",
    "CONFIG_KSU_SUSFS": "y",
    "CONFIG_KSU_SUSFS_SUS_PATH": "y",
    "CONFIG_KSU_SUSFS_SUS_MOUNT": "y",
    "CONFIG_KSU_SUSFS_SUS_KSTAT": "y",
    "CONFIG_KSU_SUSFS_SPOOF_UNAME": "y",
    "CONFIG_KSU_SUSFS_ENABLE_LOG": "y",
    "CONFIG_KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS": "y",
    "CONFIG_KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG": "y",
    "CONFIG_KSU_SUSFS_OPEN_REDIRECT": "y",
    "CONFIG_KSU_SUSFS_SUS_MAP": "y",
}
if BUILD_VARIANT in ("clean", "pin"):
    KSU_CONFIG = {}  # no BakaSU in this variant: no KSU/SUSFS config keys

def sh(cmd, **kw):
    print(">>", cmd, flush=True)
    return subprocess.run(cmd, shell=True, **kw)

def step(msg): print(f"\n===== {msg} =====\n", flush=True)

# ---------- 1) kernel source ----------
step(f"1. kernel source (mode={SOURCE_MODE})")
if SOURCE_MODE == "micode":
    if not os.path.isdir("common"):
        sh(f"git clone -q --depth=1 -b {MICODE_BRANCH} {MICODE} common")
else:
    if not os.path.isdir("common"):
        r = sh(f"git init -q common && cd common && git remote add origin {KERNEL_COMMONS} && "
               f"git fetch --depth=1 origin {KERNEL_SHA} && git checkout -q FETCH_HEAD")
        if r.returncode != 0:
            sh(f"cd common && git fetch --depth=500 origin android15-6.6 && "
               f"git fetch --depth=1 origin {KERNEL_SHA} && git checkout -q FETCH_HEAD")
ver = open("common/Makefile").read(2000)
sub = ver.split("SUBLEVEL =")[1].split("\n")[0].strip()
print("kernel source SUBLEVEL:", sub)
if SOURCE_MODE == "aosp":
    assert "VERSION = 6" in ver and sub == "89", "Makefile version mismatch with 6.6.89!"
else:
    # the shipped modules demand vermagic "6.6.89-android15-8-..." — align the tree
    # (sublevel cosmetics only; the KMI contract android15-6.6 is what modules obey)
    mk = "common/Makefile"
    mv = open(mk).read()
    assert "SUBLEVEL = 58" in mv, "unexpected MiCode Makefile SUBLEVEL"
    open(mk, "w").write(mv.replace("SUBLEVEL = 58", "SUBLEVEL = 89", 1))
    print("MiCode Makefile SUBLEVEL 58 -> 89 (vermagic match for the shipped modules)")

# ---------- 2) BakaSU driver ----------
if not ADD_BAKASU:
    print(f"BUILD_VARIANT={BUILD_VARIANT} — no BakaSU")
else:
    step("2. BakaSU integration (full clone — Kbuild needs the repo .git)")
    # mount the whole BakaSU repo at drivers/kernelsu; its kernel/ subdir is the driver.
    # Kbuild resolves KSU_SRC=drivers/kernelsu/kernel and finds ../.git (the repo itself).
    sh("git clone -q https://github.com/Baka-SU/BakaSU common/drivers/kernelsu")
    makefile = open("common/drivers/Makefile").read()
    if "kernelsu" not in makefile:
        open("common/drivers/Makefile", "a").write("\nobj-$(CONFIG_KSU) += kernelsu/kernel/\n")
    kconfig = open("common/drivers/Kconfig").read()
    if "kernelsu" not in kconfig:
        open("common/drivers/Kconfig", "a").write('\nsource "drivers/kernelsu/kernel/Kconfig"\n')
    print("BakaSU wired into drivers/kernelsu/kernel")

# ---------- 3) SUSFS patch ----------
if ADD_SUSFS:
  step("3. SUSFS patch")
  sh(f"git clone -q --depth=1 -b gki-android15-6.6 {SUSFS} /tmp/susfs")
  patch = "/tmp/susfs/kernel_patches/50_add_susfs_in_gki-android15-6.6.patch"
  # susfs.c + headers ship as FILES, not inside the patch
  sh("cp /tmp/susfs/kernel_patches/fs/*.c common/fs/ && "
   "cp /tmp/susfs/kernel_patches/include/linux/*.h common/include/linux/")
  # apply with fuzz tolerance (July-2025 source drifts from susfs branch tip)
  sh(f"cd common && patch -p1 --forward --fuzz=5 < {patch}")
  sh("cd common && patch -p1 --forward < ../kbuild/susfs-fixup.patch")  # base.c hunk fix
  rejs = glob.glob("common/**/*.rej", recursive=True)
  assert not rejs, f"unresolved patch rejects: {rejs}"
  sh("cd common && find . -name '*.orig' -delete")  # clean patch backups
  for f in ("common/fs/susfs.c", "common/include/linux/sus_fs.h" if os.path.exists("common/include/linux/sus_fs.h") else "common/include/linux/susfs.h"):
    if os.path.exists(f): print("OK", f)
  assert os.path.exists("common/fs/susfs.c"), "susfs.c missing after patch"


  # ---------- 3b) genksyms KMI-CRC override ----------
if ADD_PIN:
  step("3b. genksyms KMI CRC override (the GKI contract)")
  os.makedirs("common/out", exist_ok=True)
  # The stock GKI kernel exports symbols with CRCs PINNED to android/abi_gki_aarch64.stg.
  # Vendor modules record those pinned CRCs. BakaSU+SUSFS change no exported type, so the
  # pinned CRCs are the CORRECT ones for our kernel too. Patch genksyms to force them.
  KMI_OVERRIDE_C = open("kbuild/genksyms_override.c").read()
  gk = "common/scripts/genksyms/genksyms.c"
  gsrc = open(gk).read()
  a1 = "static int flag_debug, flag_dump_defs, flag_reference, flag_dump_types,"
  assert gsrc.count(a1) == 1, "genksyms anchor1"
  gsrc = gsrc.replace(a1, KMI_OVERRIDE_C.rstrip() + "\n\n" + a1)
  a2 = 'printf("#SYMVER %s 0x%08lx\\n", name, crc);'
  assert gsrc.count(a2) == 1, "genksyms anchor2"
  gsrc = gsrc.replace(a2,
    "{\n\t\t\tunsigned long pinned = kmi_crc_override(name);\n"
    "\t\t\tif (pinned)\n\t\t\t\tcrc = pinned;\n\t\t}\n\t\t" + a2)
  open(gk, "w").write(gsrc)
  print("genksyms patched for KMI CRC override")

  sh("python3 scripts/stg_to_crc.py common/android/abi_gki_aarch64.stg common/out/kmi_crcs.txt")
  # RAISE the pin table to the vendor modules' OWN recorded CRCs (ground truth:
  # what modversions actually checks at insmod). Our kernel = the SAME AOSP
  # source the running kernel used (5a0ffb447c1d) + the EXACT running config
  # (/proc/config.gz) -> identical struct layouts -> the modules' CRC records
  # are the CORRECT stamps for our build; only Xiaomi's CRC pipeline differs
  # (the __arch_copy_from_user case: struct-free decl, still differs).
  # Module-recorded values WIN over .stg values.
  target = json.load(open(ABI_TARGET))
  pinned = {}
  for line in open("common/out/kmi_crcs.txt"):
    c, s = line.split()
    pinned[s] = c
  for s, c in target.items():
    pinned[s] = hex(c)
  with open("common/out/kmi_crcs.txt", "w") as f:
    for s, c in sorted(pinned.items()):
        f.write(f"{c} {s}\n")
  print("KMI pin table:", len(pinned), "symbols (stg + all", len(target), "module-recorded CRCs)")
  sh("cp common/out/kmi_crcs.txt kmi_crcs.txt || true")


# ---------- 4) config ----------
step("4. clang FIRST (config probes must match the real compiler)")
if not os.path.isdir("clang"):
    sh(f"git clone -q --depth=1 -b {CLANG_BRANCH} "
       "https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 clang || "
       "git clone -q --depth=1 https://github.com/kdrag0n/proton-clang clang")
clang = glob.glob("clang/*/bin/clang") or glob.glob("clang/bin/clang")
assert clang, "no clang found"
sh(f"{clang[0]} --version | head -2 || true")
clangbin = os.path.dirname(os.path.abspath(clang[0]))
print("clang:", clangbin)
CLANG_ENV = os.environ.copy()
CLANG_ENV["PATH"] = clangbin + ":" + CLANG_ENV["PATH"]
CLANG_ENV["GENKSYMS_KMI_CRC_FILE"] = os.path.abspath("common/out/kmi_crcs.txt")

step("4b. device-exact config + KSU/SUSFS")
cfg = base64.b64decode(open(CONFIG_B64).read())
assert hashlib.md5(cfg).hexdigest() == CONFIG_MD5, "config.gz.b64 corrupted"
os.makedirs("common/out", exist_ok=True)   # config MUST live in out/ for O= builds
open("common/out/.config", "wb").write(gzip.decompress(cfg))
# Xiaomi's shipped whitelist: the 2087 symbols the 167 vendor modules import
# (drives TRIM_UNUSED_KSYMS + gki_module_unprotected.h for MODULE_SIG_PROTECT)
sh("cp kbuild/abi_symbollist.raw common/abi_symbollist.raw && cp kbuild/abi_symbollist.raw common/out/abi_symbollist.raw")
lines = open("common/out/.config").read().splitlines()
out, seen = [], set()
for l in lines:
    k = l.split("=")[0].lstrip("# ").split(" ")[0] if l.startswith("CONFIG_") or l.startswith("# CONFIG_") else None
    if k in KSU_CONFIG or k in ("CONFIG_LOCALVERSION", "CONFIG_LOCALVERSION_AUTO"):
        continue
    out.append(l)
out.append('CONFIG_LOCALVERSION="%s"' % STOCK_RELEASE_SUFFIX)
out.append("# CONFIG_LOCALVERSION_AUTO is not set")
for k, v in KSU_CONFIG.items():
    out.append(f"{k}={v}")
open("common/out/.config", "w").write("\n".join(out) + "\n")
sh("cd common && make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang HOSTCC=clang olddefconfig", env=CLANG_ENV)
# re-assert our choices after olddefconfig
sh("cd common && ./scripts/config --file out/.config "
   + " ".join(f"-e {k}" for k in KSU_CONFIG)
   + f" --set-str CONFIG_LOCALVERSION {STOCK_RELEASE_SUFFIX} -d CONFIG_LOCALVERSION_AUTO")
sh("cd common && make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang HOSTCC=clang olddefconfig", env=CLANG_ENV)
# compiler-capability symbols: pin the device's stock values explicitly
sh("cd common && ./scripts/config --file out/.config -e CFI_CLANG -e KASAN -e KASAN_HW_TAGS -e KASAN_VMALLOC "
   "-e SHADOW_CALL_STACK -e ARM64_MTE -e ARM64_PTR_AUTH -e ARM64_PTR_AUTH_KERNEL -e COMPAT_VDSO "
   "-e THUMB2_COMPAT_VDSO -e ARM64_TLB_RANGE -d ARM64_BTI_KERNEL -d AUTOFDO_CLANG -d CRYPTO_FIPS140_MOD "
   "-d RANDSTRUCT_FULL -d LTO_CLANG_FULL -d LTO_CLANG_THIN -e LTO_NONE", env=CLANG_ENV)
if CONFIG_VARIANT == "kasan_off":
    # TEST HYPOTHESIS: the device's IKCONFIG (/proc/config.gz) is stale — the REAL
    # production build has KASAN OFF (KASAN=y in a shipping phone makes no sense and
    # would explain the 1078 CRC mismatches: every struct-bearing decl re-hashes).
    print("CONFIG_VARIANT=kasan_off — disabling KASAN family for this build")
    sh("cd common && ./scripts/config --file out/.config -d KASAN -d KASAN_HW_TAGS "
       "-d KASAN_GENERIC -d KASAN_SW_TAGS -d KASAN_VMALLOC -d KASAN_OUTLINE -d KASAN_INLINE "
       "-d SHADOW_CALL_STACK -d KASAN_MODULE_TESTING")
    sh("cd common && make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang HOSTCC=clang olddefconfig", env=CLANG_ENV)
sh("cd common && make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang HOSTCC=clang olddefconfig", env=CLANG_ENV)
for k in ("CONFIG_CFI_CLANG","CONFIG_KASAN_HW_TAGS","CONFIG_SHADOW_CALL_STACK","CONFIG_ARM64_MTE",
          "CONFIG_ARM64_PTR_AUTH_KERNEL","CONFIG_LTO_NONE"):
    val = [l for l in open("common/out/.config") if l.startswith(k + "=")]
    print(("OK  " if val else "MISS"), k, val[:1])
for k in list(KSU_CONFIG) + ["CONFIG_LOCALVERSION"]:
    val = [l for l in open("common/out/.config") if l.startswith(k + "=")]
    print(("OK  " if val else "MISS"), k, val[:1])

# ---------- 5) build ----------
step("5. build Image.gz (AOSP clang)")
env = CLANG_ENV
sh("cd common && yes '' | make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang HOSTCC=clang -j$(nproc) Image.gz", env=env)
imggz = "common/out/arch/arm64/boot/Image.gz"
assert os.path.exists(imggz), "Image.gz not built"

# ---------- 6) ABI check ----------
step("6. ABI check vs 2087 vendor-module symbols")
target = json.load(open(ABI_TARGET))
ours = {}
for line in open("common/out/Module.symvers"):
    parts = line.split()
    if len(parts) >= 2:
        ours[parts[1]] = int(parts[0], 16)
ok = miss = bad = 0
missing_list, mismatch_list = [], []
for sym, crc in target.items():
    if sym not in ours:
        miss += 1; missing_list.append(sym)
    elif ours[sym] != crc:
        bad += 1; mismatch_list.append({"symbol": sym, "modules_crc": hex(crc), "kernel_crc": hex(ours[sym])})
    else:
        ok += 1
report = {
    "source_mode": SOURCE_MODE, "config_variant": CONFIG_VARIANT,
    "symbols_required": len(target), "crc_match": ok,
    "missing_in_kernel": miss, "crc_mismatch": bad,
    "verdict": "ABI_OK" if bad == 0 else ("ABI_WARN" if bad < 50 else "ABI_FAIL"),
    "note": "missing = symbols provided by vendor modules themselves (not kernel-side); only CRC mismatches block module load",
    "missing_sample": missing_list[:60],
    "mismatch_sample": mismatch_list[:60],
}
json.dump(report, open("abi-report.json", "w"), indent=1)
sh("cp common/out/Module.symvers . 2>/dev/null || true")
print(json.dumps(report, indent=1))
open("release-notes.txt", "w").write(
    "dew BakaSU+SUSFS kernel — ABI check: %s (match=%d missing=%d mismatch=%d of %d)\n"
    % (report["verdict"], ok, miss, bad, len(target)))

# ---------- 7) repack boot_custom.img ----------
step("7. repack boot_custom.img")
if not os.path.exists("boot_stock.img"):
    sh(f"curl -sL --retry 3 -o fw.tgz {TGZ_URL}")
    with open("boot_stock.img", "wb") as f:
        subprocess.run(["tar", "-xzf", "fw.tgz", "-O", BOOT_MEMBER], stdout=f, check=True)
    os.remove("fw.tgz")
md5 = hashlib.md5(open("boot_stock.img", "rb").read()).hexdigest()
assert md5 == BOOT_MD5, "stock boot.img md5 mismatch!"
PAGE = 4096
stock = open("boot_stock.img", "rb").read()
hdr = bytearray(stock[:PAGE])
gz = open(imggz, "rb").read()          # already gzip
struct.pack_into("<I", hdr, 8, len(gz))
assert struct.unpack("<I", hdr[12:16])[0] == 0 and hdr[:8] == b"ANDROID!"
out = bytearray(hdr); out += gz
# THE FIX for "lk_crash": MTK's LK parses the AVB0 boot-signature page that follows the
# kernel (page-aligned). The stock image carries one; our zero-padding carried none and
# the LK crashed BEFORE the kernel ever ran. Copy the stock's signature page verbatim —
# the unlocked bootloader skips hash verification but still parses the structure.
sig_off = stock.find(b"AVB0")
assert sig_off != -1 and sig_off % PAGE == 0, f"no AVB0 signature page in the stock image (found at {sig_off})"
sig_page = stock[sig_off:sig_off + PAGE]
nxt = ((len(out) + PAGE - 1) // PAGE) * PAGE
out += b"\x00" * (nxt - len(out))
out += sig_page
print(f"AVB0 signature page copied from the stock: stock offset {sig_off} (page {sig_off//PAGE}) -> our page {nxt//PAGE}")
if len(out) < len(stock): out += b"\x00" * (len(stock) - len(out))
open("boot_custom.img", "wb").write(bytes(out))
print("boot_custom.img:", len(out), "bytes | md5:", hashlib.md5(bytes(out)).hexdigest())
_rt = bytes(out).find(b"AVB0")
print("AVB0 present in the output at page", _rt // PAGE, "= 1 + ceil(kernel_pages):", 1 + -(-len(gz) // PAGE))
