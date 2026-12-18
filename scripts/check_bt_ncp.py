#!/usr/bin/env python3
"""Check a Silicon Labs UART NCP using two read-only BGAPI system commands."""

import argparse
import os
import select
import struct
import termios
import time
import tty


def read_exact(fd, length, deadline):
    data = bytearray()
    while len(data) < length:
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not select.select([fd], [], [], remaining)[0]:
            raise TimeoutError("No complete BGAPI response within 3 seconds")
        chunk = os.read(fd, length - len(data))
        if not chunk:
            raise OSError("VCOM disconnected")
        data.extend(chunk)
    return bytes(data)


def system_command(fd, command, size):
    # Bluetooth BGAPI, no payload, system class 0x01.
    if os.write(fd, bytes((0x20, 0, 1, command))) != 4:
        raise OSError("Short BGAPI write")
    deadline = time.monotonic() + 3
    while True:
        kind, low, cls, cmd = read_exact(fd, 4, deadline)
        length = ((kind & 7) << 8) | low
        payload = read_exact(fd, length, deadline)
        if (kind & 0xF8) == 0xA0:
            continue  # Asynchronous Bluetooth event, e.g. system_boot.
        if (kind, cls, cmd, length) != (0x20, 1, command, size + 2):
            raise ValueError("Unexpected BGAPI response header")
        status = int.from_bytes(payload[:2], "little")
        if status:
            raise ValueError(f"BGAPI system command {command:#x} returned {status:#x}")
        return payload[2:]


def check(port):
    fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        original = termios.tcgetattr(fd)
        try:
            tty.setraw(fd, termios.TCSANOW)
            attrs = termios.tcgetattr(fd)
            attrs[2] &= ~termios.CSTOPB
            attrs[2] |= termios.CLOCAL | termios.CREAD | termios.CRTSCTS
            attrs[4] = attrs[5] = termios.B115200
            termios.tcsetattr(fd, termios.TCSANOW, attrs)
            termios.tcflush(fd, termios.TCIFLUSH)
            system_command(fd, 0x00, 0)
            print("BGAPI system_hello OK")
            version = system_command(fd, 0x1B, 16)
            major, minor, patch, build, _, _ = struct.unpack("<4H2I", version)
            print(f"BGAPI system_get_version OK, Bluetooth {major}.{minor}.{patch} build {build}")
        finally:
            termios.tcsetattr(fd, termios.TCSANOW, original)
    finally:
        os.close(fd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", help="WSTK VCOM device path")
    try:
        check(parser.parse_args().port)
    except (OSError, ValueError, termios.error) as error:
        raise SystemExit(str(error)) from error
