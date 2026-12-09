# Target: StarCraft.exe 1.16.1

What the original binary is, how it was built, and how its code is laid out.

## Identity

| | |
|---|---|
| File | `StarCraft.exe`, Brood War 1.16.1 (FileVersion `1.16.1`) |
| Size | 1,220,608 bytes |
| SHA-1 | `20594ab98a85d1ae02dc1fe29fa257b5f64f0d1f` |
| SHA-256 | `ad6b58b27b8948845ccfa69bcfcc1b10d6aa7a27a371ee3e61453925288c6a46` |
| Link timestamp | 2009-01-08 05:06:18 UTC |
| Image base | `0x00400000`, no ASLR (no relocations) |
| Entry point | `0x00404c21` (CRT startup) |
| PDB path (not shipped) | `C:\projects\Legacy\trunk\Starcraft\Starcraft1.16.1.build\Build\DebugInfo\BroodWar.pdb` |

Run `python tools/check_original.py path/to/StarCraft.exe` to check your copy.

The exe is not packed or encrypted (`.text` entropy is 6.76). StarCraft: Remastered
is a different case: its code is encrypted on disk, so it is not a target.

## Sections

| Section | Address | Virtual size | Notes |
|---|---|---|---|
| `.text` | `0x00401000` | `0xfcf85` | Code |
| `.rdata` | `0x004fe000` | `0xd52c` | Import table at the start, constants, strings |
| `.data` | `0x0050c000` | `0x1d1694` | Only `0x10000` bytes on disk; the rest is zero-initialised globals |
| `.rsrc` | `0x006de000` | `0xdc28` | Icons, dialogs, version info |

## Toolchain (from the Rich header)

| Objects | Tool |
|---|---|
| 289 | C++ compiled with `/GL` (link-time code generation), cl 13.10.3077 |
| 152 | C, cl 13.10.3077 |
| 37 | MASM 7.10 (build 3077) |
| 1 | Linker 7.10.3077 |
| 373 | Imported functions |

That is **Visual Studio .NET 2003** (MSVC 7.1). The 152 C and 37 assembly objects
are almost all the statically linked C runtime (libcmt), so the game itself is
the 289 `/GL` C++ objects.

What `/GL` means for matching:

- The `.obj` files hold intermediate code, not machine code. The linker generates
  the final code for the whole program at once.
- So you can't compare object files one at a time. Compare functions in the linked
  exe instead (reccmp does this).
- The linker inlines across files and can give internal functions custom calling
  conventions, so a function's code can depend on code in other files.
- Placeholder stubs must be built without `/GL`, or they get inlined into the
  functions you're trying to match. `src/stubs/` is set up that way.

Other flags known so far:

- **No `/GS`** in game code. Only C runtime functions call the stack-cookie check
  (`__security_check_cookie` at `0x0040651c`).
- `/O2` is assumed, not confirmed.

## Code layout

From `tools/find_functions.py` (radare2 function discovery):

| Range | Contents | Functions |
|---|---|---|
| `0x00401000`-`0x00404c21` | Game code | (included below) |
| `0x00404c21`-`0x0041003a` | C runtime: startup, heap, locale, string functions | ~420 total CRT |
| `0x0041003a`-`0x00411e90` | Import jump thunks (storm.dll and others) | 182 |
| `0x00411e90`-`0x004f7b00` | Game code | **5,511 game functions, ~880 KB** |
| `0x004f7b00`-`0x004fe000` | More C runtime (EH, math, I/O) | (CRT, above) |

How the regions were found: the game's `/GL` C++ functions start on 16-byte
boundaries (5,104 of 5,327 in the main block), while the C runtime functions
mostly don't (45 of 288 in the first block). The C runtime block also contains
every caller of HeapCreate, GetCommandLineA, TlsAlloc, LCMapString and the other
startup and locale APIs. The boundaries are approximate, especially at
`0x004f7b00`.

## Known addresses

| Address | What |
|---|---|
| `0x00404c21` | CRT entry point (`WinMainCRTStartup`) |
| `0x004e0ae0` | `WinMain` (65 bytes) |
| `0x0051bfac` | `HINSTANCE` saved by WinMain |
| `0x006cdfd0` | Main thread ID saved by WinMain |
| `0x004ff8bc` | String `"SWarClass"`, the main window class |
| `0x0040651c` | `__security_check_cookie` (C runtime) |
