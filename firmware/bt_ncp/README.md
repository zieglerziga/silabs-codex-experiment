# Bluetooth NCP for BRD4181A

This bare-metal project runs the Silicon Labs Bluetooth stack on the
EFR32MG21A010F1024IM32 radio board. A host controls it over BGAPI through the
BRD4001A virtual COM port at 115200 baud, 8N1 with RTS/CTS. A freshly booted
NCP waits for commands. Advertising and scanning require host commands.

## Build on Linux x86-64

Install [Silicon Labs Tool (SLT)](https://docs.silabs.com/simplicity-installer-slt/latest/slt-cli/install-slt)
on your PATH. From the repository root, run

```sh
slt install --no-lock slc-cli/6.0.25 commander tool-locator-mcp ai_sdk_local_helpers build_tool_mcp slc_mcp skill_workflow_intake sl-bgapi sdm
make ncp
```

The first command includes the Simplicity AI SDK tools. The installer can
register skills and MCP servers in your coding assistants. For a build alone,
install just `slc-cli/6.0.25` and `commander` with SLT. The first build needs
network access. The recipe selects Simplicity SDK 2026.6.2 and its toolchain.
This setup was tested with SLT 1.2.3, Arm GCC 14.2.rel1, CMake 3.30.2 and
Ninja 1.12.1. The scanner uses its own SDK and build commands.

The build stages a fresh copy of the project and generates CMake files there.
The flash image is `build/bt_ncp/bt_ncp.s37`. The same directory contains
the ELF (`.out`), map, Intel HEX and raw binary.

## Project origin

The public Simplicity AI SDK tool locator ran SLC example discovery with
`--filter-board brd4181a --filter-label ncp`, then created the stock `bt_ncp`
example. Its build MCP server used the generated GCC CMake presets. The
checked-in project keeps the generated component selection and UART settings,
omits the example screenshots and uses the SDK's default NCP handlers. Change
the project inputs here and run `make ncp` to regenerate the firmware.

On this CachyOS host the bundled hardware database service crashed in the
system resolver. The build scopes `GODEBUG=netdns=go` to its subprocesses and
disables the SLC cache. For fresh example discovery on a similarly affected
host, set that variable before starting the tool locator. Check that the
generated project includes the radio board, MCU and NCP transport even if
SLC reports success.

## Program and check the WSTK

Use the mounted radio board with the power switch on AEM, the debugger in
MCU mode, and read/write access to the J-Link USB device and VCOM. Close
terminal programs using the serial port. Both targets require Python 3.
After a successful `make ncp`, identify the probe and VCOM from the repository
root.

```sh
"$(slt where commander)/commander" adapter list
ls -l /dev/serial/by-id/
```

Set `probe_serial` to the numeric J-Link serial and `vcom_path` to its full
VCOM device path. Then run

```sh
make ncp-flash WSTK_SN="$probe_serial"
make ncp-check NCP_PORT="$vcom_path"
```

`ncp-flash` writes the last successful NCP build, verifies it and resets the
MCU. It refuses to flash the external debug port or a different board or part.
The separate `make flash` target programs the scanner.

The Linux check uses Python 3 and the standard library. It issues
`system_hello` and `system_get_version`, avoiding changes to the Bluetooth
configuration. On the tested kit the stack returned 11.1.2 build 0.

## Observations on CachyOS

SLC 6.0.25 logged `Unknown peripheral None` during pin generation and
the generated CMake toolchain invoked `slt where` without a package ID.
The build specifies the Arm GCC directory explicitly. The generated UART
settings and live BGAPI responses confirmed the VCOM path. The optional
`mcp-config init-project` step rejected the installed packages because
their manifests lacked configuration hooks. The user-level MCP servers
handled project discovery, generation and compilation.
