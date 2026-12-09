#!/usr/bin/env python3
"""Discover functions in the original StarCraft.exe (1.16.1) and write data/functions.csv.

Uses radare2 (`aaa`) for function discovery and capstone to record which
imported APIs each function calls. Each function is tagged with a region:

  game  - Blizzard game code (C++ built with /GL; functions start 16-byte aligned)
  crt   - statically linked MSVC 7.1 C runtime (C/asm, mostly unaligned starts)
  thunk - import jump thunks (jmp dword [IAT])

The region boundaries come from the layout analysis in docs/target.md. They are
heuristics; refine them as functions get identified.

Usage:
  python tools/find_functions.py path/to/StarCraft.exe [-o data/functions.csv]

Requires: radare2 on PATH, `pip install pefile capstone`.
"""
import argparse
import csv
import json
import subprocess
import sys

import capstone
import pefile

# Address ranges (start inclusive, end exclusive) - see docs/target.md
REGIONS = [
    (0x00401000, 0x00404C21, "game"),
    (0x00404C21, 0x0041003A, "crt"),
    (0x0041003A, 0x00411E90, "thunk"),
    (0x00411E90, 0x004F7B00, "game"),
    (0x004F7B00, 0x004FE000, "crt"),
]


def region_of(addr):
    for lo, hi, name in REGIONS:
        if lo <= addr < hi:
            return name
    return "unknown"


def run_r2(exe):
    out = subprocess.run(
        ["r2", "-q", "-e", "bin.cache=true", "-e", "scr.color=0",
         "-e", "anal.hasnext=true",
         "-c", "aaa; aflj", exe],
        check=True, capture_output=True, text=True,
    ).stdout
    # aflj prints a single JSON array on the last non-empty line
    line = [l for l in out.splitlines() if l.startswith("[")][-1]
    return json.loads(line)


def import_usage(pe, funcs):
    base = pe.OPTIONAL_HEADER.ImageBase
    iat = {}
    for entry in pe.DIRECTORY_ENTRY_IMPORT:
        dll = entry.dll.decode().lower()
        for imp in entry.imports:
            name = imp.name.decode() if imp.name else f"ord{imp.ordinal}"
            iat[imp.address] = f"{dll}!{name}"
    text = pe.sections[0]
    data = text.get_data()
    start = base + text.VirtualAddress
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    usage = {}
    for f in funcs:
        off = f["offset"] - start
        if not 0 <= off < len(data):
            continue
        used = set()
        for ins in md.disasm(data[off:off + max(f["realsz"], 1)], f["offset"]):
            if "dword ptr [0x" in ins.op_str:
                addr = int(ins.op_str.split("[0x")[1].split("]")[0], 16)
                if addr in iat:
                    used.add(iat[addr])
        usage[f["offset"]] = sorted(used)
    return usage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exe")
    ap.add_argument("-o", "--output", default="data/functions.csv")
    args = ap.parse_args()

    pe = pefile.PE(args.exe)
    funcs = sorted(run_r2(args.exe), key=lambda f: f["offset"])
    funcs = [f for f in funcs if 0x00401000 <= f["offset"] < 0x004FE000]
    # anal.hasnext also picks up int3/nop padding between functions; drop it
    base = pe.OPTIONAL_HEADER.ImageBase
    funcs = [f for f in funcs
             if set(pe.get_data(f["offset"] - base, max(f["realsz"], 1))) - {0xCC, 0x90}]
    usage = import_usage(pe, funcs)

    with open(args.output, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["address", "size", "region", "name", "status", "imports"])
        for f in funcs:
            name = f["name"]
            if name.startswith("fcn."):
                name = "FUN_%08x" % f["offset"]
            w.writerow([
                "0x%08x" % f["offset"], f["realsz"], region_of(f["offset"]),
                name, "todo", " ".join(usage.get(f["offset"], [])),
            ])
    counts = {}
    for f in funcs:
        r = region_of(f["offset"])
        counts[r] = counts.get(r, 0) + 1
    print(f"wrote {len(funcs)} functions to {args.output}: {counts}", file=sys.stderr)


if __name__ == "__main__":
    main()
