// Empty bodies for functions that are called but not decompiled yet,
// so the recompiled exe links and reccmp can compare what is done.
//
// This file is built WITHOUT /GL (see CMakeLists.txt). With /GL the linker
// could inline these empty bodies into their callers, changing the callers'
// code and hiding real matches. Delete each stub once the real function exists.

#include "../unknown.h"

void FUN_004d0910() {}
void __stdcall FUN_004e0380(const char*) {}
void FUN_004da7d0() {}
void FUN_004e0440() {}
void FUN_004ee070() {}
void FUN_004e0200() {}
void FUN_004e0820() { for (;;) {} }
