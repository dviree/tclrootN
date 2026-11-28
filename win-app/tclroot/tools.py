"""Upptäckt och installation av externa verktyg på Windows."""
from __future__ import annotations

import os
import shutil
from dataclasses import dataclass

from . import runner

# Extra platser att leta på utöver PATH (typiska Windows-installationer).
_LOCALAPPDATA = os.environ.get("LOCALAPPDATA", os.path.expanduser("~\\AppData\\Local"))
_PROGRAMFILES = os.environ.get("ProgramFiles", "C:\\Program Files")
_USERPROFILE = os.environ.get("USERPROFILE", os.path.expanduser("~"))

EXTRA_DIRS = [
    os.path.join(_USERPROFILE, "platform-tools"),
    os.path.join(_USERPROFILE, "Downloads", "platform-tools"),
    os.path.join(_LOCALAPPDATA, "Android", "Sdk", "platform-tools"),
    os.path.join(_PROGRAMFILES, "platform-tools"),
    os.path.join(_USERPROFILE, "scoop", "shims"),
    os.path.join(_LOCALAPPDATA, "Microsoft", "WindowsApps"),
]

# Körbara filändelser att prova (PATHEXT), så 'adb' hittar 'adb.exe'/'adb.bat'.
EXE_EXTS = [e.lower() for e in os.environ.get("PATHEXT", ".EXE;.BAT;.CMD").split(";") if e]


@dataclass
class Tool:
    name: str
    purpose: str
    install_hint: str
    required: bool = True


# Verktygen appen kan driva på Windows.
TOOLS: dict[str, Tool] = {
    "adb": Tool(
        "adb",
        "Prata med enheten i Android/recovery",
        "winget install Google.PlatformTools  (eller ladda ner platform-tools)",
    ),
    "fastboot": Tool(
        "fastboot",
        "Lås upp bootloader och flasha partitioner",
        "winget install Google.PlatformTools  (eller ladda ner platform-tools)",
    ),
    "mtk": Tool(
        "mtk",
        "MediaTek BROM/DA (mtkclient), inkl. 'seccfg unlock'",
        "pip install git+https://github.com/bkerler/mtkclient  (kräver UsbDk/libusb-drivrutin)",
        required=False,
    ),
    "edl": Tool(
        "edl",
        "Qualcomm EDL/Firehose (bkerler/edl) — Windows-motsvarighet till qdl",
        "pip install edlclient  (kräver Qualcomm 9008-drivrutin)",
        required=False,
    ),
    "antumbra": Tool(
        "antumbra",
        "Alternativ MTK-upplåsning (penumbra), kräver DA+auth; verifierad på TCL Nxtpaper 14",
        "Hämta antumbra (v1.1.0+) från penumbra-projektet och lägg i PATH",
        required=False,
    ),
}


def find_tool(name: str) -> str | None:
    """Returnera full sökväg till ett verktyg (prövar .exe/.bat), annars None."""
    found = shutil.which(name)
    if found:
        return found
    candidates = [name] + [name + ext for ext in EXE_EXTS]
    search_dirs = EXTRA_DIRS + os.environ.get("PATH", "").split(os.pathsep)
    for directory in search_dirs:
        if not directory:
            continue
        for cand in candidates:
            path = os.path.join(directory, cand)
            if os.path.isfile(path):
                return path
    return None


def tool_status() -> dict[str, dict]:
    status: dict[str, dict] = {}
    for name, tool in TOOLS.items():
        path = find_tool(name)
        status[name] = {"found": path is not None, "path": path, "tool": tool}
    return status


def missing_required() -> list[Tool]:
    return [
        info["tool"]
        for info in tool_status().values()
        if info["tool"].required and not info["found"]
    ]


def check_winget(log: runner.LogSink | None = None) -> bool:
    return runner.run(["winget", "--version"], log=log).ok
