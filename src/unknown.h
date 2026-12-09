// Declarations for functions that are called but not decompiled or named yet.
// Move each one into a proper header once you know what it does.
//
// Calling conventions are guesses until the function matches: with /GL (LTCG)
// the linker may give internal functions custom conventions, so check the
// call sites in the original before trusting these.

#ifndef STARBLIS_UNKNOWN_H
#define STARBLIS_UNKNOWN_H

// Sits next to the SetUnhandledExceptionFilter callers at 0x004d0920;
// probably installs the crash handler.
void FUN_004d0910();

// Takes the window class name "SWarClass". No caller stack cleanup in
// WinMain, so callee-cleaned (stdcall) or an LTCG register convention.
void __stdcall FUN_004e0380(const char* className);

void FUN_004da7d0();
void FUN_004e0440();
void FUN_004ee070();

// Uses AllocateAndInitializeSid / AddAccessAllowedAce / AddAccessDeniedAce:
// probably sets the process security descriptor.
void FUN_004e0200();

// Main loop; never returns.
__declspec(noreturn) void FUN_004e0820();

#endif // STARBLIS_UNKNOWN_H
