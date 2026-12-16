"""Windows driver installation and passive USB monitoring."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import windows_tools

USBDK_URL = "https://github.com/daynix/UsbDk/releases/download/v1.00-22/UsbDk_1.0.22_x64.msi"
USBDK_SHA = "91f6f695e1e13c656024e6d3b55620bf08d8835ef05ee0496935ba6bb62466a5"
USBDK_REL = Path("drivers") / "UsbDk_1.0.22_x64.msi"

def verify_msi(path):
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != USBDK_SHA:
        raise ValueError("UsbDk MSI missing or SHA-256 mismatch.")
    return path

def prepare(root):
    path = root / USBDK_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    windows_tools._download(USBDK_URL, path)
    verify_msi(path)
    (path.parent / "SOURCE.txt").write_text(
        "UsbDk v1.00-22: https://github.com/daynix/UsbDk/tree/v1.00-22\n"
        "Installer hash from Microsoft winget-pkgs manifest for daynix.UsbDk 1.0.22.\n",
        encoding="utf-8")

def driver_status():
    if sys.platform != "win32":
        return "Windows only"
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\UsbDk"):
            return "UsbDk service registered"
    except FileNotFoundError:
        return "UsbDk not detected"
    except OSError as e:
        return "UsbDk status unknown: " + str(e)

def powershell(script, timeout=15, env=None):
    if sys.platform != "win32":
        raise RuntimeError("Windows only")
    exe = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    return subprocess.run([str(exe), "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

def install_usbdk():
    path = verify_msi(windows_tools.tools_dir() / USBDK_REL).resolve()
    env = dict(os.environ, TCLROOT_USBDK_MSI=str(path))
    script = r"""
$ErrorActionPreference = 'Stop'
$p = Start-Process -FilePath "$env:SystemRoot\System32\msiexec.exe" -ArgumentList @('/i', ('"' + $env:TCLROOT_USBDK_MSI + '"'), '/norestart') -Verb RunAs -Wait -PassThru
exit $p.ExitCode
"""
    result = powershell(script, timeout=600, env=env)
    if result.returncode not in (0, 1641, 3010):
        raise RuntimeError(f"UsbDk installer exit {result.returncode}: {result.stderr}")
    return {"installer_exit": result.returncode, "restart_required": result.returncode in (1641,3010),
            "driver_status": driver_status()}

def usb_snapshot():
    script = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$devices = @(Get-PnpDevice -PresentOnly | Where-Object {
  $_.InstanceId -match '^USB\\VID_(0E8D|1BBB|18D1)' -or
  $_.FriendlyName -match 'MediaTek|PreLoader|BROM|Android.*ADB|Android.*Bootloader|Fastboot'
} | Select-Object FriendlyName, InstanceId, Status)
ConvertTo-Json -InputObject $devices -Compress
"""
    result = powershell(script)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "PnP query failed")
    rows = json.loads(result.stdout.strip().lstrip("\ufeff") or "[]")
    if isinstance(rows, dict): rows = [rows]
    return [{"name": x.get("FriendlyName") or "Unknown USB device",
             "id": (x.get("InstanceId") or "").split("\\")[1] if "\\" in (x.get("InstanceId") or "") else "",
             "status": x.get("Status") or "Unknown"} for x in rows]


def classify_usb_id(instance):
    """Recognize relevant VID/PIDs without exposing the device serial."""
    parts = instance.upper().split("\\")
    if len(parts) < 2 or parts[0] != "USB":
        return None
    hwid = parts[1]
    if hwid.startswith("VID_0E8D"):
        name = "MediaTek USB"
        if "PID_2000" in hwid:
            name += " (possible Preloader)"
        elif "PID_0003" in hwid:
            name += " (possible BROM)"
    elif hwid.startswith("VID_1BBB"):
        name = "TCL USB"
    elif hwid.startswith("VID_18D1"):
        name = "Android/Google USB"
    elif hwid.startswith("VID_0000") or "DEVICE_DESCRIPTOR_FAILURE" in hwid:
        name = "USB enumeration error (possibly unrelated)"
    else:
        return None
    return {"name": name, "id": hwid, "status": "Present"}

def fast_usb_snapshot():
    """Use native Configuration Manager, avoiding a PowerShell launch per poll."""
    if sys.platform != "win32":
        raise RuntimeError("Windows only")
    import ctypes
    from ctypes import wintypes
    cm = ctypes.WinDLL("cfgmgr32")
    ulong = wintypes.ULONG
    size_fn = cm.CM_Get_Device_ID_List_SizeW
    size_fn.argtypes = [ctypes.POINTER(ulong), wintypes.LPCWSTR, ulong]
    size_fn.restype = ulong
    list_fn = cm.CM_Get_Device_ID_ListW
    list_fn.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, ulong, ulong]
    list_fn.restype = ulong
    locate = cm.CM_Locate_DevNodeW
    locate.argtypes = [ctypes.POINTER(ulong), wintypes.LPWSTR, ulong]
    locate.restype = ulong
    status_fn = cm.CM_Get_DevNode_Status
    status_fn.argtypes = [ctypes.POINTER(ulong), ctypes.POINTER(ulong), ulong, ulong]
    status_fn.restype = ulong
    # CM_GETIDLIST_FILTER_ENUMERATOR | CM_GETIDLIST_FILTER_PRESENT
    flags = 0x101
    for _ in range(3):
        length = ulong()
        result = size_fn(ctypes.byref(length), "USB", flags)
        if result:
            raise OSError("CM_Get_Device_ID_List_SizeW returned " + hex(result))
        buf = ctypes.create_unicode_buffer(max(length.value, 2))
        result = list_fn("USB", buf, len(buf), flags)
        if result == 0:
            break
        if result != 0x1A:  # CR_BUFFER_SMALL; a device may have arrived
            raise OSError("CM_Get_Device_ID_ListW returned " + hex(result))
    else:
        raise OSError("USB devices changed during enumeration")
    rows = []
    for instance in buf[:].split("\0"):
        row = classify_usb_id(instance)
        if row is None:
            continue
        devinst, status, problem = ulong(), ulong(), ulong()
        if locate(ctypes.byref(devinst), instance, 0) == 0:
            if status_fn(ctypes.byref(status), ctypes.byref(problem), devinst, 0) == 0:
                if status.value & 0x400:  # DN_HAS_PROBLEM
                    row["status"] = f"Windows device problem {problem.value}"
                elif status.value & 0x8:  # DN_STARTED
                    row["status"] = "Driver started"
        if row not in rows:
            rows.append(row)
    return sorted(rows, key=lambda row: (row["id"], row["status"]))
