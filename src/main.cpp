// Starblis - StarCraft: Brood War 1.16.1 decompilation
//
// Program entry point. The CRT startup code (0x00404c21) calls WinMain
// after GetStartupInfoA / GetModuleHandleA.

#include <windows.h>

#include "unknown.h"

// GLOBAL: STARCRAFT 0x0051bfac
HINSTANCE g_hInstance;

// GLOBAL: STARCRAFT 0x006cdfd0
DWORD g_mainThreadId;

// "SWarClass" (0x004ff8bc) is the main window class name.

// FUNCTION: STARCRAFT 0x004e0ae0
int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow)
{
    g_hInstance = hInstance;
    FUN_004d0910();
    g_mainThreadId = GetCurrentThreadId();
    FUN_004e0380("SWarClass");
    FUN_004da7d0();
    FUN_004e0440();
    FUN_004ee070();
    FUN_004e0200();
    FUN_004e0820(); // never returns: the original has no epilogue after this call
}
