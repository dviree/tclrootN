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
