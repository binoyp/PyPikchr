cmake_minimum_required(VERSION 3.20)
project(pypikchr LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# --- Locate Python ------------------------------------------------------------
if(NOT DEFINED Python_EXECUTABLE AND DEFINED PYTHON_EXECUTABLE)
  set(Python_EXECUTABLE ${PYTHON_EXECUTABLE})
endif()

find_package(Python 3.13
  REQUIRED COMPONENTS Interpreter Development.Module
  OPTIONAL_COMPONENTS Development.SABIModule)

# --- Fetch nanobind -----------------------------------------------------------
# Pulls the nanobind source tree at a pinned tag so the C++ build does not
# depend on a pip-installed copy. (The Python module is still required at
# build time for nanobind_add_stub below; it is declared as a build-system
# requirement in pyproject.toml.)
set(NANOBIND_GIT_TAG "v2.12.0" CACHE STRING
    "Tag/branch/commit of nanobind to fetch")

include(FetchContent)
FetchContent_Declare(
  nanobind
  GIT_REPOSITORY https://github.com/wjakob/nanobind.git
  GIT_TAG        ${NANOBIND_GIT_TAG}
  GIT_SHALLOW    TRUE
)
FetchContent_MakeAvailable(nanobind)

# --- Build the nanobind extension ---------------------------------------------
# pikchr.c is pre-generated (by Lemon) and self-contained; we vendor it under
# vendor/ so no parser-generator is needed at build time.
set(PIKCHR_VENDOR_DIR "${CMAKE_SOURCE_DIR}/vendor")

nanobind_add_module(
  _pikchr_ext
  STABLE_ABI
  NB_STATIC
  src/pypikchr_ext.cpp
  "${PIKCHR_VENDOR_DIR}/pikchr.c"
)

target_include_directories(_pikchr_ext PRIVATE "${PIKCHR_VENDOR_DIR}")

if(MSVC)
  target_compile_definitions(_pikchr_ext PRIVATE
    _CRT_SECURE_NO_WARNINGS _CRT_NONSTDC_NO_DEPRECATE)
  set_source_files_properties("${PIKCHR_VENDOR_DIR}/pikchr.c" PROPERTIES
    COMPILE_FLAGS "/wd4244 /wd4267 /wd4146 /wd4018 /wd4101 /wd4996")
else()
  set_source_files_properties("${PIKCHR_VENDOR_DIR}/pikchr.c" PROPERTIES
    COMPILE_FLAGS "-Wno-unused -Wno-sign-compare -Wno-implicit-fallthrough")
  target_link_libraries(_pikchr_ext PRIVATE m)
endif()

install(TARGETS _pikchr_ext
  LIBRARY DESTINATION pypikchr   # .so / .dylib
  RUNTIME DESTINATION pypikchr)  # .pyd on Windows

# --- Generate .pyi stub via nanobind.stubgen ----------------------------------
nanobind_add_stub(
  _pikchr_ext_stub
  MODULE _pikchr_ext
  OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/_pikchr_ext.pyi"
  PYTHON_PATH $<TARGET_FILE_DIR:_pikchr_ext>
  DEPENDS _pikchr_ext
  MARKER_FILE "${CMAKE_CURRENT_BINARY_DIR}/py.typed"
)

install(FILES
  "${CMAKE_CURRENT_BINARY_DIR}/_pikchr_ext.pyi"
  "${CMAKE_CURRENT_BINARY_DIR}/py.typed"
  DESTINATION pypikchr)

# Mirror the generated stub into the source package so editors/type-checkers
# see it without installing the wheel.
add_custom_command(TARGET _pikchr_ext_stub POST_BUILD
  COMMAND ${CMAKE_COMMAND} -E copy_if_different
    "${CMAKE_CURRENT_BINARY_DIR}/_pikchr_ext.pyi"
    "${CMAKE_CURRENT_BINARY_DIR}/py.typed"
    "${CMAKE_SOURCE_DIR}/pypikchr"
  COMMENT "Copying _pikchr_ext.pyi and py.typed to ${CMAKE_SOURCE_DIR}/pypikchr")
