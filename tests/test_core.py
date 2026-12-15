import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tclroot import digest, offsets, patch_image, inspect_image, ecid_hex, scan_log, firmware_inventory
from tclroot import magisk_flash, antumbra_diagnostic, antumbra_backup, antumbra_unlock, antumbra_command, verify_unlock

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
    def test_magisk_flash_guards_and_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            image=Path(tmp)/'magisk_patched-123.img'; image.write_bytes(b'x'*2048)
            identity={'target_model':True,'serial':'tablet-1'}
            fb={'serial':'tablet-1','checks':{'unlocked':{'exit_code':0,'output':'(bootloader) unlocked: yes'},
                                           'is-userspace':{'output':'(bootloader) is-userspace: no'}}}
            with patch('tclroot.probe',return_value=fb), patch('tclroot.run',return_value={'exit_code':0,'output':'OKAY'}) as execute:
                with self.assertRaises(ValueError):magisk_flash(image,'boot',identity,'wrong')
                execute.assert_not_called()
                fb['checks']['unlocked']['output']='(bootloader) unlocked: no'
                with self.assertRaises(ValueError):magisk_flash(image,'boot',identity,'FLASH BOOT')
                execute.assert_not_called()
                fb['checks']['unlocked']['output']='(bootloader) unlocked: yes'
                fb['serial']='another-tablet'
                with self.assertRaises(ValueError):magisk_flash(image,'boot',identity,'FLASH BOOT')
                execute.assert_not_called()
                fb['serial']='tablet-1'
                result=magisk_flash(image,'boot',identity,'FLASH BOOT')
                self.assertEqual(result['partition'],'boot')
                self.assertEqual(execute.call_args.args[1][:4],['-s','tablet-1','flash','boot'])
    def test_antumbra_diagnostic_and_unlock_guards(self):
        identity={'target_model':True,'properties':{'ro.product.model':'9469X2'}}
        output={'exit_code':0,'output':'Chip: MT6789\nPartition Table:\nName: seccfg',
                'da_sha256':'da-hash','auth_sha256':'auth-hash'}
        with tempfile.TemporaryDirectory() as tmp:
            saved=Path(tmp)/'seccfg.bin'
            def fake_command(exe,da,auth,command):
                if command[:2]==['read','seccfg']:Path(command[2]).write_bytes(b'\x00'*0x80000)
                return dict(output)
            from tclroot import file_sha256
            def fake_hash(path):
                if str(path) in ('da.bin','auth.auth'):
                    return {'da.bin':'da-hash','auth.auth':'auth-hash'}[str(path)]
                return file_sha256(path)
            with patch('tclroot.antumbra_command',side_effect=fake_command) as command, patch('tclroot.antumbra_files',return_value=('antumbra.exe','da.bin','auth.auth')), patch('tclroot.file_sha256',side_effect=fake_hash):
                diagnostic=antumbra_diagnostic('antumbra.exe','da.bin','auth.auth',identity)
                self.assertTrue(diagnostic['compatible_probe'])
                with self.assertRaises(ValueError):antumbra_unlock('antumbra.exe','da.bin','auth.auth',identity,diagnostic,None,'UNLOCK 9469X')
                backup=antumbra_backup('antumbra.exe','da.bin','auth.auth',identity,diagnostic,saved)
                self.assertEqual(backup['backup_sha256'],file_sha256(saved))
                with self.assertRaises(ValueError):antumbra_unlock('antumbra.exe','da.bin','auth.auth',identity,diagnostic,backup,'wrong')
                self.assertEqual(command.call_count,2)
                result=antumbra_unlock('antumbra.exe','da.bin','auth.auth',identity,diagnostic,backup,'UNLOCK 9469X')
                self.assertFalse(result['extensions_loaded'])
                self.assertEqual(command.call_args.args[3],['seccfg','unlock'])
                saved.write_bytes(b'tampered')
                with self.assertRaises(ValueError):antumbra_unlock('antumbra.exe','da.bin','auth.auth',identity,diagnostic,backup,'UNLOCK 9469X')
                self.assertEqual(command.call_count,3)
    def test_antumbra_command_is_argument_list(self):
        import subprocess
        fake=subprocess.CompletedProcess([],0,'Chip: MT6789\nPartition Table:', '')
        with patch('tclroot.antumbra_files',return_value=('C:/tool/antumbra.exe','C:/da.bin','C:/auth.auth')), patch('tclroot.file_sha256',return_value='sha'), patch('tclroot.subprocess.run',return_value=fake) as execute:
            output=antumbra_command('x','d','a',['pgpt'])
            self.assertEqual(output['exit_code'],0)
            self.assertEqual(execute.call_args.args[0],['C:/tool/antumbra.exe','pgpt','--da','C:/da.bin','--auth','C:/auth.auth'])
    def test_verify_unlock_requires_matching_serial(self):
        identity={'target_model':True,'serial':'tablet-1'}
        fb={'serial':'tablet-2','checks':{'unlocked':{'exit_code':0,'output':'(bootloader) unlocked: yes'}}}
        with patch('tclroot.probe',return_value=fb):
            self.assertFalse(verify_unlock(identity)['verified'])
            fb['serial']='tablet-1'
            self.assertTrue(verify_unlock(identity)['verified'])
if __name__=='__main__':unittest.main()
