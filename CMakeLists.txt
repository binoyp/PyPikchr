cmake_minimum_required(VERSION 3.20)
project(pypikchr LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# --- Locate Python + nanobind --------------------------------------------------
if(NOT DEFINED Python_EXECUTABLE AND DEFINED PYTHON_EXECUTABLE)
  set(Python_EXECUTABLE ${PYTHON_EXECUTABLE})
endif()

find_package(Python 3.13
  REQUIRED COMPONENTS Interpreter Development.Module
  OPTIONAL_COMPONENTS Development.SABIModule)

execute_process(
  COMMAND "${Python_EXECUTABLE}" -m nanobind --cmake_dir
  OUTPUT_STRIP_TRAILING_WHITESPACE OUTPUT_VARIABLE NB_DIR)
list(APPEND CMAKE_PREFIX_PATH "${NB_DIR}")
find_package(nanobind CONFIG REQUIRED)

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
