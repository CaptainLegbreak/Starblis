cmake_minimum_required(VERSION 3.20)
project(Starblis CXX)

# The original was built with Visual Studio .NET 2003 (cl 13.10.3077, link 7.10).
# Any other compiler builds, but nothing will byte-match.
if(NOT MSVC OR NOT CMAKE_CXX_COMPILER_VERSION VERSION_EQUAL "13.10.3077")
    message(WARNING
        "Starblis targets MSVC 7.1 (cl 13.10.3077); found "
        "${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}. "
        "The build will work but functions will not match.")
endif()

# Game code: the Rich header shows 289 C++ objects compiled with /GL (LTCG).
# /O2 is a starting assumption - confirm it as functions start matching.
set(STARBLIS_GAME_FLAGS /O2 /GL)

# Placeholder bodies for functions not decompiled yet. Built without /GL so
# the linker cannot inline them into real functions.
add_library(starblis_stubs STATIC src/stubs/stubs.cpp)
target_compile_options(starblis_stubs PRIVATE /O2)

add_executable(STARCRAFT WIN32
    src/main.cpp
)
target_compile_options(STARCRAFT PRIVATE ${STARBLIS_GAME_FLAGS})
target_link_libraries(STARCRAFT PRIVATE starblis_stubs)
target_link_options(STARCRAFT PRIVATE /LTCG /DEBUG)
set_target_properties(STARCRAFT PROPERTIES
    OUTPUT_NAME "StarCraft"
    PREFIX ""
    SUFFIX ".exe"
)

# Write reccmp-build.yml next to the built exe so `reccmp-reccmp --target
# STARCRAFT` can find the recompiled binary and its PDB.
set(_build_yml "project: '${CMAKE_SOURCE_DIR}'\ntargets:\n  STARCRAFT:\n    path: '$<TARGET_FILE:STARCRAFT>'\n")
if(MSVC)
    string(APPEND _build_yml "    pdb: '$<TARGET_PDB_FILE:STARCRAFT>'\n")
endif()
if(CMAKE_CONFIGURATION_TYPES)
    file(GENERATE OUTPUT "${CMAKE_BINARY_DIR}/$<CONFIG>/reccmp-build.yml" CONTENT "${_build_yml}")
else()
    file(GENERATE OUTPUT "${CMAKE_BINARY_DIR}/reccmp-build.yml" CONTENT "${_build_yml}")
endif()
