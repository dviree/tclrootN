"""Prepare Windows dependencies at build time; install embedded copies offline."""
import hashlib
import os
import sys
import json
from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

PLATFORM_URL = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
ANTUMBRA_URL = "https://github.com/shomykohai/penumbra/releases/download/v1.1.0/antumbra.exe"
ANTUMBRA_SHA = "d7f12b2d03687c79bb24cccd01e96cc5a9fb960fb9de42470b74ab788c61ecbb"

def tools_dir():
    base = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "tclrootN" / "tools"
    manifest = bundled_dir() / "manifest.json"
    return base / ("offline-" + hashlib.sha256(manifest.read_bytes()).hexdigest()[:16]) if manifest.is_file() else base

def bundled_dir():
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "bundled_tools"

def install_bundled():
    source = bundled_dir()
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    root = tools_dir()
    for rel, expected in manifest.items():
        src = source / rel
        dst = root / rel
        if hashlib.sha256(src.read_bytes()).hexdigest() != expected:
            raise ValueError("Embedded tool hash mismatch: " + rel)
        if dst.is_file() and hashlib.sha256(dst.read_bytes()).hexdigest() == expected:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False) as f:
            temp = Path(f.name)
        try:
            shutil.copyfile(src, temp)
            os.replace(temp, dst)
        finally:
            temp.unlink(missing_ok=True)
    if not (platform_exe("adb") and platform_exe("fastboot") and antumbra_exe()):
        raise RuntimeError("Bundled tools incomplete")
    from usb_tools import USBDK_REL, verify_msi
    verify_msi(root / USBDK_REL)
    return {"status": "Offline tools ready", "adb": platform_exe("adb"), "fastboot": platform_exe("fastboot"), "antumbra": antumbra_exe(), "note": "Install embedded UsbDk from the GUI; OEM drivers may still be needed."}


def platform_exe(tool):
    p = tools_dir() / "platform-tools" / (tool + ".exe")
    return str(p) if p.is_file() else None

def antumbra_exe():
    p = tools_dir() / "antumbra.exe"
    return str(p) if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == ANTUMBRA_SHA else None

def _download(url, path):
    with urllib.request.urlopen(url, timeout=60) as response, path.open("wb") as out:
        shutil.copyfileobj(response, out)

def setup():
    if bundled_dir().is_dir():
        return install_bundled()
    if getattr(sys, "frozen", False):
        raise RuntimeError("Offline bundle missing; obtain a complete release.")
    return download_tools(tools_dir())

def download_tools(root):
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        tmp = Path(temp)
        if not all((root / "platform-tools" / name).is_file() for name in ("adb.exe", "fastboot.exe", "AdbWinApi.dll", "AdbWinUsbApi.dll", "NOTICE.txt")):
            archive = tmp / "platform.zip"
            _download(PLATFORM_URL, archive)
            stage = tmp / "platform-tools"
            stage.mkdir()
            with zipfile.ZipFile(archive) as z:
                for name in ("adb.exe", "fastboot.exe", "AdbWinApi.dll", "AdbWinUsbApi.dll", "NOTICE.txt"):
                    member = "platform-tools/" + name
                    with z.open(member) as src, (stage / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
            dest = root / "platform-tools"
            dest.mkdir(exist_ok=True)
            for p in stage.iterdir():
                os.replace(p, dest / p.name)
        if not (root / "antumbra.exe").is_file() or hashlib.sha256((root / "antumbra.exe").read_bytes()).hexdigest() != ANTUMBRA_SHA:
            p = tmp / "antumbra.exe"
            _download(ANTUMBRA_URL, p)
            if hashlib.sha256(p.read_bytes()).hexdigest() != ANTUMBRA_SHA:
                raise ValueError("Antumbra SHA-256 mismatch; download rejected.")
            os.replace(p, root / "antumbra.exe")
    return {"status": "Windows tools ready", "directory": str(root)}

def prepare_bundle():
    root = Path(__file__).resolve().parent / "bundled_tools"
    download_tools(root)
    from usb_tools import prepare
    prepare(root)
    _download("https://raw.githubusercontent.com/shomykohai/penumbra/v1.1.0/LICENSE", root / "ANTUMBRA-LICENSE.txt")
    (root / "SOURCES.txt").write_text(
        "Antumbra v1.1.0 (AGPL-3.0-or-later): https://github.com/shomykohai/penumbra/tree/v1.1.0\n"
        "Android open source platform tools: https://android.googlesource.com/platform/packages/modules/adb/ and https://android.googlesource.com/platform/system/core/\n"
        "Google binary download: " + PLATFORM_URL + "\nSee platform-tools/NOTICE.txt.\n", encoding="utf-8")
    files = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in root.rglob("*") if p.is_file() and p.name != "manifest.json"}
    (root / "manifest.json").write_text(json.dumps(files, indent=2), encoding="utf-8")

if __name__ == "__main__":
    prepare_bundle()

