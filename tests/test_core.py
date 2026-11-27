import tempfile
import unittest
from pathlib import Path
from tclroot import digest, offsets, patch_image, inspect_image, ecid_hex, scan_log, firmware_inventory

class CoreTests(unittest.TestCase):
    def test_ecid(self):
        self.assertEqual(ecid_hex('22000000'),'80 B1 4F 01')
        self.assertEqual(ecid_hex('32208001'),'81 74 EB 01')
        with self.assertRaises(ValueError):ecid_hex('not a number')
    def test_offsets(self):
        self.assertEqual(offsets(b'aaaa',b'aa'),[0,1,2])
    def test_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'orig.img',Path(tmp)/'out.img'; raw=b'\x00\x19\xba\x02\x00'; a.write_bytes(raw)
            self.assertEqual(inspect_image(a,'19ba02')['matches'],['0x1'])
            with self.assertRaises(ValueError):patch_image(a,b,1,'19ba02','7b3c01','wrong')
            with self.assertRaises(ValueError):patch_image(a,b,0,'19ba02','7b3c01',digest(raw))
            with self.assertRaises(ValueError):patch_image(a,a,1,'19ba02','7b3c01',digest(raw))
            result=patch_image(a,b,1,'19ba02','7b3c01',digest(raw))
            self.assertFalse(result['device_written']); self.assertEqual(a.read_bytes(),raw); self.assertEqual(b.read_bytes(),b'\x00\x7b\x3c\x01\x00')
            with self.assertRaises(FileExistsError):patch_image(a,b,1,'19ba02','7b3c01',digest(raw))
    def test_log_and_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'pllk.txt'; p.write_text('header\necid_unlock_list\n32208001\n')
            self.assertEqual(scan_log(p)['matches'][0]['line'],2)
            (Path(tmp)/'stock.sca').write_text('test')
            self.assertEqual(firmware_inventory(tmp)[0]['file'],'stock.sca')
if __name__=='__main__':unittest.main()
