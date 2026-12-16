import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
import usb_tools
from process_logs import run_live
from child_process import child_env
import offline_test
import os

class PortableTests(unittest.TestCase):
    def test_driver_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "driver.msi"
            p.write_bytes(b"fixture")
            with patch.object(usb_tools, "USBDK_SHA", hashlib.sha256(b"fixture").hexdigest()):
                self.assertEqual(usb_tools.verify_msi(p), p)
                p.write_bytes(b"modified")
                with self.assertRaises(ValueError):
                    usb_tools.verify_msi(p)

    def test_usb_snapshot(self):
        data = '[{"FriendlyName":"MTK Preloader","InstanceId":"USB\\\\VID_0E8D&PID_2000\\\\private","Status":"OK"}]'
        with patch.object(usb_tools, "powershell", return_value=subprocess.CompletedProcess([],0,data,"")):
            self.assertEqual(usb_tools.usb_snapshot(), [{"name":"MTK Preloader","id":"VID_0E8D&PID_2000","status":"OK"}])

    def test_native_usb_id_classification(self):
        row = usb_tools.classify_usb_id(r"USB\VID_0E8D&PID_2000\secret-serial")
        self.assertEqual(row["id"], "VID_0E8D&PID_2000")
        self.assertIn("Preloader", row["name"])
        self.assertNotIn("secret", str(row).lower())
        self.assertIsNone(usb_tools.classify_usb_id(r"USB\VID_1234&PID_0001\other"))
        self.assertIn("error", usb_tools.classify_usb_id(r"USB\VID_0000&PID_0002\private")["name"])

    def test_child_environment(self):
        before = os.environ.get("PYINSTALLER_RESET_ENVIRONMENT")
        self.assertEqual(child_env()["PYINSTALLER_RESET_ENVIRONMENT"], "1")
        self.assertEqual(os.environ.get("PYINSTALLER_RESET_ENVIRONMENT"), before)

    def test_offline_smoke_requires_gui_marker(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            marker = root / "offline-ok.txt"
            paths = {tool: str(root / (tool + ".exe")) for tool in ("adb", "fastboot", "antumbra")}
            with patch.object(offline_test.windows_tools, "install_bundled", return_value=paths), \
                 patch.object(offline_test.windows_tools, "tools_dir", return_value=root), \
                 patch.object(offline_test.mtk_tools, "executable", return_value=root / "mtkclient.exe"), \
                 patch.object(offline_test.usb_tools, "fast_usb_snapshot", return_value=[]), \
                 patch.object(offline_test, "run_logged") as run:
                self.assertEqual(offline_test.self_test(marker), 1)
                self.assertFalse(marker.exists())
                self.assertIn("success marker", marker.with_suffix(".log").read_text())
                def fake_run(args, *_):
                    if "--ui-self-test" in args:
                        Path(args[-1]).write_text("gui-ok", encoding="utf-8")
                run.side_effect = fake_run
                self.assertEqual(offline_test.self_test(marker), 0)
                self.assertEqual(marker.read_text(), "offline-ok")

    def test_live_output(self):
        lines = []
        rc, output = run_live([sys.executable, "-u", "-c", "print('hello')"], None, lines.append, timeout=10)
        self.assertEqual(rc, 0)
        self.assertEqual(output, "hello")
        self.assertEqual(lines, ["hello\n"])

    def test_cancel(self):
        cancel = threading.Event()
        cancel.set()
        with self.assertRaisesRegex(RuntimeError, "cancelled"):
            run_live([sys.executable, "-c", "import time; time.sleep(20)"], None, lambda _:None, timeout=30, cancel=cancel)

if __name__ == "__main__":
    unittest.main()
