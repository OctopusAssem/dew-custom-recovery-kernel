#!/usr/bin/env python3
"""Extract the KMI pinned CRCs from android/abi_gki_aarch64.stg -> kmi_crcs.txt"""
import re, sys

stg_path = sys.argv[1] if len(sys.argv) > 1 else "android/abi_gki_aarch64.stg"
out_path = sys.argv[2] if len(sys.argv) > 2 else "/tmp/kmi_crcs.txt"

stg = open(stg_path).read()
syms = {}
for m in re.finditer(r'elf_symbol \{([^}]*)\}', stg):
    b = m.group(1)
    nm = re.search(r'name: "([^"]+)"', b)
    crc = re.search(r'crc: (0x[0-9a-f]+)', b)
    if nm and crc:
        syms[nm.group(1)] = crc.group(1)

with open(out_path, "w") as f:
    for s, c in sorted(syms.items()):
        f.write(f"{c} {s}\n")
print("KMI table:", len(syms), "symbols ->", out_path)
