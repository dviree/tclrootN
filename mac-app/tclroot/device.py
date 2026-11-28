"""Enhetsupptäckt och tolkning av verktygens utdata.

Logiken för att parsa adb/fastboot-utdata är ren och testbar utan hårdvara.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from . import runner, tools


class Mode(str, Enum):
    ADB = "adb"            # bootad i Android/recovery
    FASTBOOT = "fastboot"  # bootloader/fastbootd
    NONE = "none"          # ingen enhet hittad


@dataclass
class Device:
    mode: Mode
    serial: str | None = None
    props: dict[str, str] | None = None

    @property
    def connected(self) -> bool:
        return self.mode is not Mode.NONE


def parse_adb_devices(output: str) -> list[str]:
    """Plocka ut serienummer från 'adb devices'-utdata (status 'device')."""
    serials: list[str] = []
    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            serials.append(parts[0])
    return serials


def parse_fastboot_devices(output: str) -> list[str]:
    """Plocka ut serienummer från 'fastboot devices'-utdata."""
    serials: list[str] = []
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        # format: "<serial>\tfastboot"
        if len(parts) >= 2 and parts[1] == "fastboot":
            serials.append(parts[0])
    return serials


def parse_getvar(output: str, name: str) -> str | None:
    """Läs ut ett värde ur 'fastboot getvar <name>'-utdata.

    Fastboot skriver 'name: value' till stderr.
    """
    prefix = f"{name}:"
    for line in output.splitlines():
        line = line.strip()
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return None


def is_unlocked(getvar_output: str) -> bool | None:
    """Tolka 'fastboot getvar unlocked'. None om okänt."""
    val = parse_getvar(getvar_output, "unlocked")
    if val is None:
        return None
    return val.lower() in ("yes", "true", "1")


def detect(log: runner.LogSink | None = None) -> Device:
    """Upptäck ansluten enhet via adb först, sedan fastboot."""
    adb = tools.find_tool("adb")
    if adb:
        res = runner.run([adb, "devices"], log=log)
        serials = parse_adb_devices(res.output)
        if serials:
            return Device(Mode.ADB, serials[0])

    fb = tools.find_tool("fastboot")
    if fb:
        res = runner.run([fb, "devices"], log=log)
        serials = parse_fastboot_devices(res.output)
        if serials:
            return Device(Mode.FASTBOOT, serials[0])

    return Device(Mode.NONE)


def read_props(serial: str | None = None, log: runner.LogSink | None = None) -> dict[str, str]:
    """Läs viktiga getprop-värden i ADB-läge (modell, chipset m.m.)."""
    adb = tools.find_tool("adb")
    if not adb:
        return {}
    args = [adb]
    if serial:
        args += ["-s", serial]
    args += ["shell", "getprop"]
    res = runner.run(args, log=log)
    return parse_getprop(res.output)


def parse_getprop(output: str) -> dict[str, str]:
    """Parsa 'getprop'-utdata på formen '[key]: [value]'."""
    props: dict[str, str] = {}
    for line in output.splitlines():
        line = line.strip()
        if not line.startswith("[") or "]: [" not in line:
            continue
        key, _, value = line.partition("]: [")
        key = key[1:]
        value = value.rstrip("]")
        props[key] = value
    return props


def guess_platform(props: dict[str, str]) -> str:
    """Gissa chipplattform (mediatek/qualcomm/unknown) från props."""
    hay = " ".join(
        props.get(k, "")
        for k in ("ro.board.platform", "ro.hardware", "ro.product.board", "ro.soc.manufacturer")
    ).lower()
    if any(s in hay for s in ("mt", "mediatek")):
        return "mediatek"
    if any(s in hay for s in ("qcom", "qualcomm", "msm", "sm", "snapdragon")):
        return "qualcomm"
    return "unknown"
