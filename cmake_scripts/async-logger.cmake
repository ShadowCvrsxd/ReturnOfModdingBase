include(FetchContent)

message("AsyncLogger")
FetchContent_Declare(
    AsyncLogger
    GIT_REPOSITORY https://github.com/xiaoxiao921/AsyncLogger.git
    GIT_TAG 6a52a826cd5f615beed167aa097baa0533c122b6
)
FetchContent_MakeAvailable(AsyncLogger)

# AsyncLogger shared_queue.hpp uses std::condition_variable, which mingw-w64
# win32 threads does not support (__gthread_cond_t undefined). Patch it to use
# a spin-wait + yield loop instead. Apply after FetchContent so we patch the
# fetched source.
execute_process(
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/cmake_scripts/patch_async_logger.py
            "${AsyncLogger_SOURCE_DIR}/src/concurrency/shared_queue.hpp"
    RESULT_VARIABLE _AL_PATCH_RESULT
    OUTPUT_VARIABLE _AL_PATCH_OUTPUT
    ERROR_VARIABLE _AL_PATCH_ERROR)
if(NOT _AL_PATCH_RESULT EQUAL 0)
    message(FATAL_ERROR
        "AsyncLogger shared_queue.hpp patch failed (result=${_AL_PATCH_RESULT}):\n"
        "${_AL_PATCH_OUTPUT}\n${_AL_PATCH_ERROR}")
endif()

set_property(TARGET AsyncLogger PROPERTY CXX_STANDARD 20)
target_compile_definitions(AsyncLogger PRIVATE _WIN32_WINNT=0x0600)
