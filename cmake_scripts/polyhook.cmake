include(FetchContent)

FetchContent_Declare(
	polyhook
	GIT_REPOSITORY https://github.com/stevemk14ebr/PolyHook_2_0.git
	GIT_TAG 8cd6cb4ef0f2a599f35bdd46ac5833843aea6523
)
FetchContent_MakeAvailable(polyhook)

# PolyHook_2's x64Detour.cpp uses std::ostream_iterator<string> without
# including <iterator>; mingw libstdc++ doesn't pull it in transitively.
set(_PH_FILE "${polyhook_SOURCE_DIR}/sources/x64Detour.cpp")
file(READ "${_PH_FILE}" _ph_content)
if(NOT _ph_content MATCHES "#include[[:space:]]*<iterator>")
    # insert after the first #include line
    string(REGEX REPLACE "^([[:space:]]*#[[:space:]]*include[^\n]*\n)" "\\1#include <iterator>\n" _ph_new "${_ph_content}")
    if(_ph_new STREQUAL "${_ph_content}")
        # no #include line found: prepend at top
        set(_ph_new "#include <iterator>\n${_ph_content}")
    endif()
    file(WRITE "${_PH_FILE}" "${_ph_new}")
endif()