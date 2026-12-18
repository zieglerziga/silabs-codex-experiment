"""Hardware-independent checks for the NCP host tools."""

import json
from pathlib import Path
import socket
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_bt_ncp
import flash_bt_ncp


class BgapiTests(unittest.TestCase):
    def exchange(self, reply):
        host, target = socket.socketpair()
        with host, target:
            target.sendall(bytes.fromhex(reply))
            result = check_bt_ncp.system_command(host.fileno(), 0, 0)
            self.assertEqual(target.recv(4), bytes.fromhex("20 00 01 00"))
            return result

    def test_skip_event_before_hello(self):
        self.assertEqual(self.exchange("a0 01 01 00 ff 20 02 01 00 00 00"), b"")

    def test_reject_other_command(self):
        with self.assertRaisesRegex(ValueError, "header"):
            self.exchange("20 02 01 1b 00 00")

    def test_reject_error_status(self):
        with self.assertRaisesRegex(ValueError, "0x1234"):
            self.exchange("20 02 01 00 34 12")


class FlashTests(unittest.TestCase):
    def test_external_debug_port_cannot_be_flashed(self):
        probe = {
            "kit_info": {"debug_mode": "OUT"},
            "board_lists": [{"part_number": "BRD4181A"}, {"part_number": "BRD4001A"}],
        }
        with (
            patch.dict("os.environ", WSTK_SN="123"),
            patch.object(Path, "is_file", return_value=True),
            patch("subprocess.check_output", return_value="tools"),
            patch("subprocess.run") as run,
        ):
            run.return_value.returncode = 0
            run.return_value.stdout = json.dumps({"success": True, "result": probe})
            with self.assertRaisesRegex(SystemExit, "MCU debug mode"):
                flash_bt_ncp.main()
            run.assert_called_once()
            self.assertEqual(run.call_args.args[0][1:3], ["adapter", "probe"])
