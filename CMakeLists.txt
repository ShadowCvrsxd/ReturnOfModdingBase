cmake_minimum_required(VERSION 3.20)

set(CMAKE_POLICY_VERSION_MINIMUM 3.5)

set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

project(ReturnOfModdingBase CXX C)

set(SRC_DIR "${PROJECT_SOURCE_DIR}/src")

# Fix ImGui x86 compilation
add_compile_definitions(ImTextureID=ImU64)

# Fetch modules
message("\nFetching modules")
find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(CMAKE_CXX_STANDARD 20)
include(cmake_scripts/async-logger.cmake)
include(cmake_scripts/cpp-semver.cmake)
include(cmake_scripts/hashmap.cmake)
include(cmake_scripts/imgui.cmake)
include(cmake_scripts/json.cmake)
include(cmake_scripts/lua.cmake)
include(cmake_scripts/magic_enum.cmake)
include(cmake_scripts/polyhook.cmake)
include(cmake_scripts/pugixml.cmake)
include(cmake_scripts/toml.cmake)

message(STATUS "ReturnOfModdingBase")
file(GLOB_RECURSE SRC_MAIN
    "${SRC_DIR}/**.hpp"
    "${SRC_DIR}/**.h"
    "${SRC_DIR}/**.cpp"
    "${SRC_DIR}/**.cc"
    "${SRC_DIR}/**.cxx"
    "${SRC_DIR}/**.asm"
)

set(CMAKE_CXX_STANDARD 20)

add_compile_options("$<$<C_COMPILER_ID:MSVC>:/bigobj>")
add_compile_options("$<$<C_COMPILER_ID:MSVC>:/utf-8>")
add_compile_options("$<$<CXX_COMPILER_ID:MSVC>:/utf-8>")

# Workaround: missing includes in source files (compiler-only, not linker)
if (CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    # GCC-only tree-optimization flags (not supported by Clang)
    add_compile_options(-fno-tree-vrp -fno-tree-ccp -fno-tree-dominator-opts -fno-keep-inline-dllexport)
endif()

if (CMAKE_CXX_COMPILER_ID STREQUAL "GNU" OR CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
    # mingw-w64 win32 threads: define _WIN32_WINNT >= Vista (0x0600) so that
    # __gthread_cond_t / std::condition_variable are available. Without this,
    # std::mutex, std::shared_mutex, std::condition_variable all fail with
    # "unknown type name '__gthread_cond_t'".
    add_compile_options(-D_WIN32_WINNT=0x0600 -I/usr/x86_64-w64-mingw32/include -fpermissive -O0 -g0 -fno-use-cxa-atexit -fno-threadsafe-statics -pthread)
endif()

#add_executable(ReturnOfModdingBase WIN32 "${SRC_MAIN}")
add_library(ReturnOfModdingBase STATIC "${SRC_MAIN}")

set_property(GLOBAL PROPERTY USE_FOLDERS ON)
set_property(TARGET ReturnOfModdingBase PROPERTY CXX_STANDARD 23)

source_group(TREE ${SRC_DIR} PREFIX "src" FILES ${SRC_MAIN})

target_include_directories(ReturnOfModdingBase PUBLIC
    "${SRC_DIR}"
    "${json_SOURCE_DIR}/single_include"
    "${imgui_SOURCE_DIR}"
    "${polyhook_SOURCE_DIR}"
    "${cpp-semver_SOURCE_DIR}/include"
    "${toml++_SOURCE_DIR}"
    "${sol2_SOURCE_DIR}/include"
    "${magic_enum_SOURCE_DIR}/include"
)

if (LUA_USE_LUAJIT)
    target_link_libraries(ReturnOfModdingBase PUBLIC libluajit)
else()

    target_include_directories(ReturnOfModdingBase PUBLIC
        ${LUA_INCLUDE_DIR}
    )

    target_link_libraries(ReturnOfModdingBase PUBLIC lua_static)
endif()
target_link_libraries(ReturnOfModdingBase PUBLIC unordered_dense::unordered_dense pugixml AsyncLogger dbghelp imgui sol2 tomlplusplus::tomlplusplus magic_enum PolyHook_2)

# Windows headers for MinGW cross-compile (asi_loader, directory_watcher include Windows.h)
if (CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    target_compile_options(ReturnOfModdingBase PRIVATE -fpermissive)
    target_include_directories(ReturnOfModdingBase PRIVATE /usr/x86_64-w64-mingw32/include)
endif()

# Warnings as errors (disabled for MinGW cross-compile)
if (NOT (CMAKE_CXX_COMPILER_ID STREQUAL "GNU" OR CMAKE_CXX_COMPILER_ID STREQUAL "Clang"))
    set_property(TARGET ReturnOfModdingBase PROPERTY COMPILE_WARNING_AS_ERROR ON)
endif()

add_compile_definitions(ReturnOfModdingBase
    "_CRT_SECURE_NO_WARNINGS"
    "NOMINMAX"
    "WIN32_LEAN_AND_MEAN"
)