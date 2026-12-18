#!/usr/bin/env python3
"""Program the mounted BRD4181A via the explicitly selected WSTK."""

import json
import os
from pathlib import Path
import subprocess


def main():
    serial = os.environ.get("WSTK_SN", "")
    if not serial.isdecimal() or int(serial) == 0:
        raise SystemExit("Set WSTK_SN to the numeric J-Link serial number")
    image = Path(__file__).resolve().parents[1] / "build/bt_ncp/bt_ncp.s37"
    if not image.is_file():
        raise SystemExit("Run make ncp first")
    directory = subprocess.check_output(
        ["slt", "where", "--ignore-slconf", "commander"], text=True
    ).strip()
    commander = Path(directory) / "commander"

    def run(*args):
        process = subprocess.run(
            [commander, *args, "--serialno", serial, "--json"],
            stdout=subprocess.PIPE, text=True, timeout=90
        )
        if process.returncode:
            raise SystemExit(process.stdout or "Commander failed")
        reply = json.loads(process.stdout)
        if not reply.get("success"):
            raise SystemExit(str(reply.get("error", "Commander failed")))
        return reply.get("result", {})

    probe = run("adapter", "probe")
    boards = {b["part_number"].split()[0] for b in probe["board_lists"]}
    if probe["kit_info"]["debug_mode"] != "MCU" or not {"BRD4181A", "BRD4001A"} <= boards:
        raise SystemExit("Expected BRD4181A on BRD4001A in MCU debug mode")
    part = run("device", "info")["device_info"]["part_number"]
    if part != "EFR32MG21A010F1024IM32":
        raise SystemExit(f"Unexpected MCU {part}")
    print(f"Programming {part} with {image.name}", flush=True)
    run("flash", image)
    run("verify", image)
    run("device", "reset")
    print("Flash, readback verification and reset succeeded")


if __name__ == "__main__":
    main()
