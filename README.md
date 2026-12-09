# Starblis

A decompilation of **StarCraft: Brood War 1.16.1** (`StarCraft.exe`) for Windows.

The goal is C++ source that, built with the original compiler, produces functions
byte-identical to the shipped game. Progress is measured per function with
[reccmp](https://github.com/isledecomp/reccmp).

This repo contains **no game files**. You need your own copy of StarCraft: Brood War
patched to 1.16.1.

## Status

Early setup. The target is identified, the toolchain is known, all ~5,500 game
functions are listed, and `WinMain` is written as the first annotated function.
Nothing has been compiled with the original toolchain yet.

| | |
|---|---|
| Game functions | 5,511 (~880 KB of code) |
| Decompiled | 1 (`WinMain`, unverified) |
| Matching | 0 |

See [docs/target.md](docs/target.md) for the binary analysis.

## Requirements

- **StarCraft.exe 1.16.1**, SHA-1 `20594ab98a85d1ae02dc1fe29fa257b5f64f0d1f`.
  Check yours with `python tools/check_original.py path/to/StarCraft.exe`.
- **Visual Studio .NET 2003** C++ compiler and linker (cl 13.10.3077, link 7.10.3077).
  Not included; you need your own licensed copy. Other compilers build the project
  but nothing will match.
- CMake 3.20+ and Python 3.10+.
- `pip install -r requirements.txt` (pefile, capstone, reccmp).
- radare2, only for regenerating the function list.

## Layout

| Path | What |
|---|---|
| `src/` | Decompiled source. Each function is annotated with its original address. |
| `src/unknown.h` | Declarations for functions not named or decompiled yet. |
| `src/stubs/` | Empty bodies so the exe links. Built without `/GL` so they don't get inlined. |
| `data/functions.csv` | Every function in the original: address, size, region (`game`/`crt`/`thunk`), status, imports it calls. |
| `docs/target.md` | Binary analysis: hashes, sections, toolchain, code layout, known addresses. |
| `tools/check_original.py` | Verifies your StarCraft.exe and prints its Rich header. |
| `tools/find_functions.py` | Regenerates `data/functions.csv` from the original exe. |
| `reccmp-project.yml` | reccmp target config (`STARCRAFT`). |

## Building and comparing

1. Point reccmp at your original exe. Create `reccmp-user.yml` (it's gitignored):
   ```yaml
   targets:
     STARCRAFT:
       path: C:/Starcraft/StarCraft.exe
   ```
2. Build with the VS2003 toolchain from a VS .NET 2003 command prompt:
   ```
   cmake -B build -G "NMake Makefiles" -DCMAKE_BUILD_TYPE=Release
   cmake --build build
   ```
3. Compare:
   ```
   cd build
   reccmp-reccmp --target STARCRAFT
   reccmp-reccmp --target STARCRAFT --verbose 0x004e0ae0
   ```

## Annotating functions

reccmp matches source to the original through comments:

```cpp
// FUNCTION: STARCRAFT 0x004e0ae0
int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow)
{
    ...
}

// GLOBAL: STARCRAFT 0x0051bfac
HINSTANCE g_hInstance;
```

Check annotations with `reccmp-decomplint --warnfail src`. Full syntax is in the
[reccmp annotation docs](https://github.com/isledecomp/reccmp/blob/master/docs/annotations.md).

When you decompile a function:

1. Write it in `src/` with its `// FUNCTION:` annotation.
2. Delete its stub from `src/stubs/stubs.cpp` and move its declaration out of `src/unknown.h`.
3. Update its `status` in `data/functions.csv`.

## Matching with /GL

Blizzard built the game code with link-time code generation, so the linker generates
the final machine code for the whole program at once. Functions are compared in the
linked exe, not object by object, and a function's code can change because of what
it calls or what calls it. `docs/target.md` has the details.

## Prior work

- [OpenBW](https://github.com/OpenBW/openbw): a clean-room reimplementation of the
  1.16.1 engine that matches the game's behaviour exactly. Useful for understanding
  logic and data structures. Not Blizzard's code and not byte-matching.
- [BWAPI](https://github.com/bwapi/bwapi): memory offsets and structures for 1.16.1.

## Legal

Starblis is an unofficial, non-commercial fan project and is not affiliated with
Blizzard Entertainment. StarCraft and Brood War are trademarks of Blizzard
Entertainment. No game binaries or assets are included or distributed. The source
code in this repository is MIT licensed (see `LICENSE`).
