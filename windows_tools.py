"""Download official Windows dependencies on explicit user request."""
import hashlib
import os
from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

PLATFORM_URL = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
ANTUMBRA_URL = "https://github.com/shomykohai/penumbra/releases/download/v1.1.0/antumbra.exe"
ANTUMBRA_SHA = "d7f12b2d03687c79bb24cccd01e96cc5a9fb960fb9de42470b74ab788c61ecbb"

def tools_dir():
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "tclrootN" / "tools"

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
    root = tools_dir()
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        tmp = Path(temp)
        if not (platform_exe("adb") and platform_exe("fastboot")):
            archive = tmp / "platform.zip"
            _download(PLATFORM_URL, archive)
            stage = tmp / "platform-tools"
            stage.mkdir()
            with zipfile.ZipFile(archive) as z:
                for name in ("adb.exe", "fastboot.exe", "AdbWinApi.dll", "AdbWinUsbApi.dll", "NOTICE.txt"):
                    member = "platform-tools/" + name
                    if name == "NOTICE.txt" and member not in z.namelist():
                        continue
                    with z.open(member) as src, (stage / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
            dest = root / "platform-tools"
            dest.mkdir(exist_ok=True)
            for p in stage.iterdir():
                os.replace(p, dest / p.name)
        if not antumbra_exe():
            p = tmp / "antumbra.exe"
            _download(ANTUMBRA_URL, p)
            if hashlib.sha256(p.read_bytes()).hexdigest() != ANTUMBRA_SHA:
                raise ValueError("Antumbra SHA-256 mismatch; download rejected.")
            os.replace(p, root / "antumbra.exe")
    return {"status": "Windows tools ready", "adb": platform_exe("adb"), "fastboot": platform_exe("fastboot"), "antumbra": antumbra_exe(), "note": "USB drivers may still need installation. No device changes performed."}
