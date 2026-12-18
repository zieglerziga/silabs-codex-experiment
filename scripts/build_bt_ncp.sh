#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
# The bundled hardware database service can crash in the system resolver on
# CachyOS. Use Go's resolver only for this build and its child processes.
export GODEBUG="${GODEBUG:+$GODEBUG,}netdns=go"
out="$root/build/bt_ncp"
mkdir -p "$out"
# SLC keeps previously generated configuration headers on regeneration.
# Start fresh so the checked-in component settings always take effect.
stage=$(mktemp -d "$out/project.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
cd "$root/firmware/bt_ncp"
cp app.c app.h bt_ncp.slcp pkg.slt "$stage/"
cd "$stage"
slt install --non-interactive -f pkg.slt
slc=$(slt where --ignore-slconf slc-cli/6.0.25)
"$slc/slc" generate --no-daemon --no-cache -p bt_ncp.slcp -d . -o cmake -cpproj
grep -q '^#define SL_CATALOG_BLUETOOTH_NCP_TRANSPORT_IOSTREAM_PRESENT' autogen/sl_component_catalog.h || {
  echo "Generated project is missing the Bluetooth NCP UART transport" >&2
  exit 1
}
grep -q 'EFR32MG21A010F1024IM32' cmake_gcc/bt_ncp.cmake || {
  echo "Generated project does not target EFR32MG21A010F1024IM32" >&2
  exit 1
}

ARM_GCC_DIR=$(slt where gcc-arm-none-eabi)
cmake=$(slt where cmake)
ninja=$(slt where ninja)
export ARM_GCC_DIR PATH="$ninja:$cmake/bin:$PATH"
cd cmake_gcc
cmake --preset project
cmake --build --preset default_config --parallel "${JOBS:-6}"
cd build/base
"$ARM_GCC_DIR/bin/arm-none-eabi-size" bt_ncp.out
cp bt_ncp.out bt_ncp.bin bt_ncp.hex bt_ncp.s37 bt_ncp.map "$out/"
echo "Built $out/bt_ncp.s37"
