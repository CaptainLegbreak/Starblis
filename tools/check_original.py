#!/usr/bin/env python3
"""Check that a StarCraft.exe is the exact 1.16.1 build Starblis targets,
and print its Rich header (the compiler/linker versions that built it).

Usage: python tools/check_original.py path/to/StarCraft.exe
Requires: pip install pefile
"""
import hashlib
import sys

import pefile

EXPECTED_SHA1 = "20594ab98a85d1ae02dc1fe29fa257b5f64f0d1f"
EXPECTED_SHA256 = "ad6b58b27b8948845ccfa69bcfcc1b10d6aa7a27a371ee3e61453925288c6a46"

# Rich header product IDs seen in StarCraft.exe 1.16.1
PRODIDS = {
    0: "Unmarked objects",
    1: "Imports (count of imported functions)",
    15: "MASM 7.10 [ASM]",
    25: "Import library (VS2002 build 9210)",
    90: "Linker 7.10 [LNK]",
    93: "Implib 7.10 [IMP]",
    94: "Cvtres 7.10 [RES]",
    95: "Utc1310_C [C]",
    96: "Utc1310_CPP [C++]",
    100: "Utc1310_LTCG_CPP [C++ compiled with /GL]",
    105: "AliasObj 7.10",
}


def main():
    path = sys.argv[1]
    blob = open(path, "rb").read()
    sha1 = hashlib.sha1(blob).hexdigest()
    sha256 = hashlib.sha256(blob).hexdigest()
    ok = sha1 == EXPECTED_SHA1 and sha256 == EXPECTED_SHA256
    print(f"sha1   {sha1}")
    print(f"sha256 {sha256}")
    print("MATCH: this is StarCraft.exe 1.16.1" if ok else "MISMATCH: not the expected 1.16.1 build")

    rich = pefile.PE(data=blob).parse_rich_header()
    if rich:
        vals = rich["values"]
        print("\nRich header:")
        for i in range(0, len(vals), 2):
            comp, count = vals[i], vals[i + 1]
            prodid, build = comp >> 16, comp & 0xFFFF
            desc = PRODIDS.get(prodid, "?")
            print(f"  prodid {prodid:3d}  build {build:5d}  x{count:<4d} {desc}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
