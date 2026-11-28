"""Upptäckt och installation av de externa verktyg appen förlitar sig på."""
from __future__ import annotations

import os
import shutil
from dataclasses import dataclass

from . import runner

# Extra platser att leta på utöver PATH (Homebrew, Android platform-tools).
EXTRA_DIRS = [
    "/opt/homebrew/bin",
    "/usr/local/bin",
    os.path.expanduser("~/Library/Android/sdk/platform-tools"),
    os.path.expanduser("~/platform-tools"),
]


@dataclass
class Tool:
    name: str            # kommandots namn
    purpose: str         # vad det används till
    install_hint: str    # hur man installerar det på macOS
    required: bool = True


# Verktygen appen kan driva. Jämför docs/verktyg.md.
TOOLS: dict[str, Tool] = {
    "adb": Tool(
        "adb",
        "Prata med enheten i Android/recovery",
        "brew install --cask android-platform-tools",
    ),
    "fastboot": Tool(
        "fastboot",
        "Lås upp bootloader och flasha partitioner",
        "brew install --cask android-platform-tools",
    ),
    "mtk": Tool(
        "mtk",
        "MediaTek BROM/DA (mtkclient)",
        "pip3 install --user git+https://github.com/bkerler/mtkclient",
        required=False,
    ),
    "qdl": Tool(
        "qdl",
        "Qualcomm EDL/Firehose",
        "brew install qdl  # eller bygg från github.com/linux-msm/qdl",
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
    """Returnera full sökväg till ett verktyg, eller None om det saknas."""
    found = shutil.which(name)
    if found:
        return found
    for directory in EXTRA_DIRS:
        candidate = os.path.join(directory, name)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def tool_status() -> dict[str, dict]:
    """Status för varje känt verktyg: {namn: {found, path, tool}}."""
    status: dict[str, dict] = {}
    for name, tool in TOOLS.items():
        path = find_tool(name)
        status[name] = {"found": path is not None, "path": path, "tool": tool}
    return status


def missing_required() -> list[Tool]:
    """Nödvändiga verktyg som saknas."""
    return [
        info["tool"]
        for info in tool_status().values()
        if info["tool"].required and not info["found"]
    ]


def check_homebrew(log: runner.LogSink | None = None) -> bool:
    return runner.run(["brew", "--version"], log=log).ok
