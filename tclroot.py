"""tclrootN: experimental local firmware research helper. No device writes."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

VERSION = '0.1.0'
SOURCE = 'https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/'
PROPS = ('ro.product.model', 'ro.product.device', 'ro.build.fingerprint', 'ro.build.version.release', 'ro.build.version.security_patch', 'ro.boot.flash.locked', 'ro.boot.vbmeta.device_state', 'ro.boot.verifiedbootstate', 'ro.boot.slot_suffix', 'ro.oem_unlock_supported', 'sys.oem_unlock_allowed')

def run(tool, args):
    executable = shutil.which(tool)
    if not executable:
        raise RuntimeError(f'{tool} not found. Install Android SDK Platform-Tools.')
    result = subprocess.run([executable, *args], capture_output=True, text=True, timeout=15, errors='replace')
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
        return {'mode': mode, 'properties': props, 'target_model': '9469X' in model, 'root_method_verified': False}
    if mode == 'fastboot':
        result = run('fastboot', ['devices'])
        rows = [line.split() for line in result['output'].splitlines() if len(line.split()) >= 2 and line.split()[-1] == 'fastboot']
        if len(rows) != 1:
            raise RuntimeError('Connect exactly one fastboot device.')
        serial = rows[0][0]
        return {'mode': mode, 'checks': {p: run('fastboot', ['-s', serial, 'getvar', p]) for p in ('product', 'unlocked', 'current-slot', 'is-userspace')}, 'unlock_ability': run('fastboot', ['-s', serial, 'flashing', 'get_unlock_ability']), 'root_method_verified': False}
    raise ValueError('Unknown mode')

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
