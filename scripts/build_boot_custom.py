#!/usr/bin/env python3
"""Rebuild boot_custom.img (dew BakaSU+SUSFS kernel test image) in CI.
Extracts stock boot.img from the OFFICIAL TW 2.0.204.0 package (md5-verified),
gzips the GKID BakaSU+SuSFS arm64 Image and repacks it with the stock header.
Output: boot_custom.img (full 64MB partition image, header v4 byte-identical to stock except kernel_size)."""
import gzip, hashlib, struct, subprocess, sys, os

TGZ_URL = "https://cdnorg.d.miui.com/OS2.0.204.0.VBNTWXM/dew_tw_global_images_OS2.0.204.0.VBNTWXM_20251030.0000.00_15.0_tw_39835b3462.tgz"
MEMBER  = "dew_tw_global_images_OS2.0.204.0.VBNTWXM_15.0/images/boot.img"
BOOT_MD5 = "7aa224784533aed919669e937816e8f5"   # user-verified stock boot.img (PC==phone==package)
GKID_URL = "https://github.com/ahmed-alnassif/GKID-Kernels/releases/download/v26.10.25-r663/GKID-BakaSU%2BSuSFS-v26.10.25-r663-6.6.144.zip"
PAGE = 4096

def sh(*cmd):
    print(">>", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=True).returncode

# 1) official package -> stock boot.img (streamed member extract, no full unpack)
if not os.path.exists("fw.tgz"):
    sh("curl", "-sL", "--retry", "3", "-o", "fw.tgz", TGZ_URL)
sh("tar", "-xzf", "fw.tgz", "-O", MEMBER)
with open("boot_stock.img", "wb") as f:
    p = subprocess.run(["tar", "-xzf", "fw.tgz", "-O", MEMBER], stdout=f)
md5 = hashlib.md5(open("boot_stock.img", "rb").read()).hexdigest()
print("stock boot.img md5:", md5)
assert md5 == BOOT_MD5, "stock boot.img md5 mismatch!"
os.remove("fw.tgz")

# 2) GKID kernel Image (raw arm64)
if not os.path.exists("gkid.zip"):
    sh("curl", "-sL", "--retry", "3", "-o", "gkid.zip", GKID_URL)
with open("Image", "wb") as f:
    subprocess.run(["unzip", "-p", "gkid.zip", "Image"], stdout=f, check=True)
raw = open("Image", "rb").read()
assert raw[0x38:0x3C] == b"ARMd", "not an arm64 Image!"
print("GKID Image:", len(raw), "bytes")

# 3) repack: stock header page with patched kernel_size + gzipped kernel + zero pad to 64MB
stock = open("boot_stock.img", "rb").read()
hdr = bytearray(stock[:PAGE])
gz = gzip.compress(raw, 9, mtime=0)
struct.pack_into("<I", hdr, 8, len(gz))
assert struct.unpack("<I", hdr[12:16])[0] == 0 and hdr[:8] == b"ANDROID!"
out = bytearray(hdr)
out += gz
if len(out) % PAGE: out += b"\x00" * (PAGE - len(out) % PAGE)
if len(out) < len(stock): out += b"\x00" * (len(stock) - len(out))
open("boot_custom.img", "wb").write(bytes(out))

# 4) verify: parse back + decompress
d = bytes(out)
ks = struct.unpack("<I", d[8:16])[0]
back = gzip.decompress(d[PAGE:PAGE+ks])
assert back == raw and back[0x38:0x3C] == b"ARMd"
print("boot_custom.img OK:", len(d), "bytes | md5:", hashlib.md5(d).hexdigest())
print("gz-kernel md5:", hashlib.md5(gz).hexdigest())
