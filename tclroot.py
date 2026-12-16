"""tclrootN: TCL diagnostics and guarded root workflows."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import os
import sys
import time
from pathlib import Path

VERSION = '0.4.2'
SOURCE = 'https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/'
PROPS = ('ro.product.model', 'ro.product.device', 'ro.build.fingerprint', 'ro.build.version.release', 'ro.build.version.security_patch', 'ro.boot.flash.locked', 'ro.boot.vbmeta.device_state', 'ro.boot.verifiedbootstate', 'ro.boot.slot_suffix', 'ro.oem_unlock_supported', 'sys.oem_unlock_allowed')
ANTUMBRA_V110_SHA256 = 'd7f12b2d03687c79bb24cccd01e96cc5a9fb960fb9de42470b74ab788c61ecbb'
ASSET_HASHES = {
 'decrypted_JRD_Bellona11.5VisionWifi_5006_V1.bin':'58d2a6d953c71b6b8ae16d93f30eddb4f80da6fc2ab8d2a8f4822b1a8798a4da',
 'JRD_Bellona11.5VisionWifi_5006_V1.bin':'5f582a481961468609431fbc6252dd35439b59cf1caaf01181dd6a27aa559b09',
 'decrypted_JRD_6577.auth':'ea6e4e361c8d8debea7674d6fb8e399d9cd3e711402437c2c2490b457d2ff830',
 'JRD_6577.auth':'f80d5e2f1b2ad5125abc2cb3401d25e3905230cf0d976460e224c5cba41987e8',
}

def file_sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def antumbra_files(exe, da, auth):
    exe,da,auth=map(Path,(exe,da,auth))
    for p in (exe,da,auth):
        if not p.is_file():raise ValueError(f'Missing file: {p}')
    if exe.name.lower()!='antumbra.exe' or file_sha256(exe)!=ANTUMBRA_V110_SHA256:
        raise ValueError('Select the official Antumbra v1.1.0 antumbra.exe; SHA-256 differs')
    for p in (da,auth):
        if ASSET_HASHES.get(p.name)!=file_sha256(p):
            raise ValueError(f'Unexpected DA/AUTH file or hash: {p.name}')
    if not da.name.endswith('.bin') or not auth.name.endswith('.auth'):
        raise ValueError('DA and AUTH must be distinct file types')
    return (str(exe.resolve()),str(da.resolve()),str(auth.resolve()))

def antumbra_command(exe, da, auth, command, output=None, cancel=None):
    x,d,a=antumbra_files(exe,da,auth)
    args=[x,*command,'--da',d,'--auth',a]
    if output is not None:
        from process_logs import run_live
        output("Antumbra: " + " ".join(command) + "\nWaiting for powered-off tablet in preloader mode.\n")
        rc, log = run_live(args, str(Path(x).parent), output, timeout=300 if cancel is not None else 180, cancel=cancel)
    else:
        try:
            p=subprocess.run(args,capture_output=True,text=True,errors='replace',timeout=180,
                             cwd=str(Path(x).parent),
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        except subprocess.TimeoutExpired as e:
            raise RuntimeError('Antumbra timed out; inspect the tablet and USB driver') from e
        rc, log = p.returncode, (p.stdout+'\n'+p.stderr).strip()
    return {'exit_code':rc,'output':log,
            'command':' '.join(command),'da_sha256':file_sha256(d),'auth_sha256':file_sha256(a)}

def antumbra_diagnostic(exe,da,auth,identity,stream=None,cancel=None):
    if not identity or not identity.get('target_model'):
        raise ValueError('Identify the 9469X tablet using ADB before entering preloader mode')
    result=antumbra_command(exe,da,auth,['pgpt'],output=stream,cancel=cancel) if stream is not None else antumbra_command(exe,da,auth,['pgpt'])
    output=result['output']
    result['compatible_probe']=(result['exit_code']==0 and
       bool(re.search(r'\bMT6789\b',output,re.I)) and
       bool(re.search(r'partition table',output,re.I)) and
       bool(re.search(r'\bseccfg\b',output,re.I)))
    result['checked_at']=time.time()
    result['model']=identity['properties']['ro.product.model']
    return result

def antumbra_backup(exe,da,auth,identity,diagnostic,destination,stream=None):
    if not identity or not identity.get('target_model') or not diagnostic or not diagnostic.get('compatible_probe'):
        raise ValueError('Identify the 9469X and run a successful partition diagnostic first')
    if time.time()-diagnostic.get('checked_at',0)>1800:
        raise ValueError('Diagnostic is older than 30 minutes; run it again')
    if diagnostic.get('model')!=identity['properties']['ro.product.model']:
        raise ValueError('Model changed since diagnostics')
    x,d,a=antumbra_files(exe,da,auth)
    if file_sha256(d)!=diagnostic.get('da_sha256') or file_sha256(a)!=diagnostic.get('auth_sha256'):
        raise ValueError('DA/AUTH changed since diagnostics')
    backup=Path(destination)
    if backup.suffix.lower()!='.bin' or not backup.parent.is_dir() or backup.exists():
        raise ValueError('Choose a new .bin backup path in an existing folder')
    cmd=['read','seccfg',str(backup.resolve())]
    result=antumbra_command(x,d,a,cmd,output=stream) if stream is not None else antumbra_command(x,d,a,cmd)
    if result['exit_code'] or not backup.is_file() or backup.stat().st_size!=0x80000:
        raise RuntimeError('seccfg backup failed or size differs from the 9469X scatter (524288 bytes); no unlock permitted. '+result['output'])
    result.update({'backup_file':str(backup.resolve()),'backup_sha256':file_sha256(backup),
                   'model':identity['properties']['ro.product.model'],'checked_at':time.time()})
    return result

def antumbra_unlock(exe,da,auth,identity,diagnostic,backup,confirmation,stream=None):
    if not identity or not identity.get('target_model') or not diagnostic or not diagnostic.get('compatible_probe'):
        raise ValueError('A successful 9469X ADB identification and Antumbra diagnostic are required')
    if time.time()-diagnostic.get('checked_at',0)>1800:
        raise ValueError('Run the Antumbra diagnostic again; it is older than 30 minutes')
    if diagnostic.get('model')!=identity['properties']['ro.product.model']:
        raise ValueError('Model changed since diagnostics')
    if not backup or backup.get('model')!=diagnostic.get('model') or time.time()-backup.get('checked_at',0)>1800:
        raise ValueError('A recent seccfg backup from the same tablet is required')
    saved=Path(backup.get('backup_file',''))
    if not saved.is_file() or saved.stat().st_size!=0x80000 or file_sha256(saved)!=backup.get('backup_sha256'):
        raise ValueError('seccfg backup missing, changed, or wrong size')
    if confirmation!='UNLOCK 9469X':
        raise ValueError('Type UNLOCK 9469X to confirm possible data loss')
    x,d,a=antumbra_files(exe,da,auth)
    if file_sha256(d)!=diagnostic.get('da_sha256') or file_sha256(a)!=diagnostic.get('auth_sha256'):
        raise ValueError('DA/AUTH differs from diagnostic run')
    result=antumbra_command(x,d,a,['seccfg','unlock'],output=stream) if stream is not None else antumbra_command(x,d,a,['seccfg','unlock'])
    result['extensions_loaded']=bool(re.search(r'DA Extensions booted successfully',result['output'],re.I))
    result['note']='Command returned. Check fastboot unlocked and Android verified boot state; a zero exit code does not prove unlock.'
    return result

def verify_unlock(identity):
    if not identity or not identity.get('target_model'):
        raise ValueError('Identify the 9469X tablet through ADB first')
    fb=probe('fastboot')
    checked=fb['checks']['unlocked']
    return {'serial_matches_adb':fb['serial']==identity['serial'],
            'fastboot_unlocked':checked['exit_code']==0 and bool(re.search(r'\bunlocked\s*:\s*yes\b',checked['output'],re.I)),
            'fastboot_output':checked['output'],
            'verified':fb['serial']==identity['serial'] and checked['exit_code']==0 and bool(re.search(r'\bunlocked\s*:\s*yes\b',checked['output'],re.I)),
            'note':'Root still requires Magisk and verification on Android.'}

def run(tool, args):
    executable = None
    if sys.platform == 'win32':
        from windows_tools import platform_exe
        executable = platform_exe(tool)
    executable = executable or shutil.which(tool)
    if not executable:
        for base in (Path.home()/'Library/Android/sdk/platform-tools', Path('/opt/homebrew/bin'), Path('/usr/local/bin')):
            candidate = base/tool
            if candidate.is_file() and os.access(candidate, os.X_OK):
                executable = str(candidate)
                break
    if not executable:
        raise RuntimeError(f'{tool} not found. Install Android SDK Platform-Tools.')
    result = subprocess.run([executable, *args], capture_output=True, text=True,
                            timeout=180 if args and args[0] == '-s' and 'flash' in args else 15,
                            errors='replace')
    return {'exit_code': result.returncode, 'output': (result.stdout + result.stderr).strip()}

def probe(mode='adb'):
    if mode == 'adb':
        devices = run('adb', ['devices'])
        rows = [line.split() for line in devices['output'].splitlines() if '\t' in line]
        ready = [row for row in rows if len(row) >= 2 and row[1] == 'device']
        if len(ready) != 1 or len(rows) != 1:
            raise RuntimeError('Connect exactly one authorized ADB device.')
        serial = ready[0][0]
        props = {p: run('adb', ['-s', serial, 'shell', 'getprop', p])['output'] for p in PROPS}
        model = props['ro.product.model'].upper()
        target = any(code in model for code in ('9469X', 'NXTPAPER 11 PLUS'))
        return {'mode': mode, 'serial': serial, 'properties': props,
                'target_model': target, 'root_method_verified': False}
    if mode == 'fastboot':
        result = run('fastboot', ['devices'])
        rows = [line.split() for line in result['output'].splitlines() if len(line.split()) >= 2 and line.split()[-1] == 'fastboot']
        if len(rows) != 1:
            raise RuntimeError('Connect exactly one fastboot device.')
        serial = rows[0][0]
        return {'mode': mode, 'serial': serial, 'checks': {p: run('fastboot', ['-s', serial, 'getvar', p]) for p in ('product', 'unlocked', 'current-slot', 'is-userspace')}, 'unlock_ability': run('fastboot', ['-s', serial, 'flashing', 'get_unlock_ability']), 'root_method_verified': False}
    raise ValueError('Unknown mode')

def magisk_flash(image, partition, adb_identity, confirmation):
    """Flash a user-supplied Magisk-patched image on a confirmed unlocked tablet."""
    if not adb_identity or not adb_identity.get('target_model'):
        raise ValueError('Run ADB diagnostics on the NXTPAPER 11 Plus first')
    if partition not in ('boot', 'init_boot'):
        raise ValueError('Only boot or init_boot is allowed')
    path = Path(image)
    if not path.is_file() or not path.name.startswith('magisk_patched') or path.stat().st_size < 1024:
        raise ValueError('Select a Magisk patched image exported from this tablet')
    if confirmation != 'FLASH ' + partition.upper():
        raise ValueError('Confirmation phrase does not match')
    fb = probe('fastboot')
    if fb['serial'] != adb_identity['serial']:
        raise ValueError('Fastboot serial differs from the ADB tablet. Flash blocked.')
    unlocked = fb['checks']['unlocked']
    if unlocked['exit_code'] != 0 or not re.search(r'\bunlocked\s*:\s*yes\b', unlocked['output'], re.I):
        raise ValueError('Fastboot does not confirm an unlocked bootloader. Flash blocked.')
    if re.search(r'is-userspace\s*:\s*yes', fb['checks']['is-userspace']['output'], re.I):
        raise ValueError('Reboot into bootloader fastboot, not fastbootd')
    result = run('fastboot', ['-s', fb['serial'], 'flash', partition, str(path.resolve())])
    if result['exit_code'] or not re.search(r'\bOKAY\b', result['output']):
        raise RuntimeError('Flash did not report success: ' + result['output'])
    return {'partition': partition, 'image_sha256': digest(path.read_bytes()), 'result': result['output'],
            'note': 'Reboot manually after checking the device. Root requires Magisk confirmation on-device.'}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def offsets(data, needle):
    if not needle:
        raise ValueError('Empty pattern')
    result = []
    cursor = 0
    while True:
        i = data.find(needle, cursor)
        if i < 0:
            return result
        result.append(i)
        cursor = i + 1

def inspect_image(path, pattern=''):
    data = Path(path).read_bytes()
    result = {'file': Path(path).name, 'size': len(data), 'sha256': digest(data)}
    if pattern.strip():
        result['matches'] = [hex(i) for i in offsets(data, bytes.fromhex(pattern))]
    return result

def patch_image(source, destination, offset, old, new, expected_sha256):
    """Patch a local COPY, with explicit offset, original bytes, and source hash."""
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError('Refusing to overwrite original image')
    data = source.read_bytes()
    if digest(data) != expected_sha256.lower().strip():
        raise ValueError('Source SHA-256 mismatch')
    old, new = bytes.fromhex(old), bytes.fromhex(new)
    if not old or len(old) != len(new):
        raise ValueError('Patterns must have the same nonzero length')
    if offset < 0 or offset + len(old) > len(data) or data[offset:offset+len(old)] != old:
        raise ValueError('Expected original bytes not present at selected offset')
    patched = data[:offset] + new + data[offset+len(old):]
    with destination.open('xb') as handle:
        handle.write(patched)
    return {'source_sha256': digest(data), 'output_sha256': digest(patched), 'offset': hex(offset), 'length': len(old), 'output': str(destination), 'device_written': False}

def ecid_hex(value):
    if not re.fullmatch(r'[0-9]{8}', value.strip()):
        raise ValueError('Expected an eight-digit decimal ECID')
    return int(value).to_bytes(4, 'little').hex(' ').upper()

def scan_log(path):
    content = Path(path).read_text(errors='replace')
    lines = content.splitlines()
    hits = []
    for i, line in enumerate(lines):
        if 'ecid_unlock_list' in line.lower():
            hits.append({'line': i+1, 'context': '\n'.join(lines[max(0,i-1):i+4])})
    return {'matches': hits, 'note': 'Inspect surrounding lines manually; no ECID is assumed valid.'}

def firmware_inventory(path):
    root = Path(path)
    if not root.is_dir():
        raise ValueError('Select a firmware directory')
    return [{'file': str(p.relative_to(root)), 'bytes': p.stat().st_size} for p in sorted(root.rglob('*')) if p.is_file() and (p.suffix.lower() in {'.sca','.xml','.mbn','.img','.bin','.auth','.elf'} or p.name.lower().startswith(('scatter','da_')))]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    s=sub.add_parser('probe'); s.add_argument('--mode',choices=['adb','fastboot'],default='adb')
    s=sub.add_parser('inspect'); s.add_argument('file'); s.add_argument('--pattern',default='')
    s=sub.add_parser('patch'); s.add_argument('source'); s.add_argument('destination'); s.add_argument('--offset',required=True,type=lambda s:int(s,0)); s.add_argument('--old',required=True); s.add_argument('--new',required=True); s.add_argument('--sha256',required=True)
    s=sub.add_parser('ecid'); s.add_argument('value')
    s=sub.add_parser('log'); s.add_argument('file')
    s=sub.add_parser('inventory'); s.add_argument('folder')
    a=p.parse_args()
    try:
        r={'probe':lambda:probe(a.mode),'inspect':lambda:inspect_image(a.file,a.pattern),'patch':lambda:patch_image(a.source,a.destination,a.offset,a.old,a.new,a.sha256),'ecid':lambda:ecid_hex(a.value),'log':lambda:scan_log(a.file),'inventory':lambda:firmware_inventory(a.folder)}[a.command]()
        print(json.dumps(r,indent=2))
    except (OSError,ValueError,RuntimeError,subprocess.TimeoutExpired) as e:
        p.exit(1,f'Error: {e}\n')
if __name__=='__main__': main()
