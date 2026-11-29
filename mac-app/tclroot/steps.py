"""Högnivåsteg i root-flödet.

Varje steg driver riktiga verktyg och returnerar ett resultat. Flera steg är
enhetsspecifika och kan inte automatiseras helt för TCL – de guidar i stället
användaren. Inget steg låtsas lyckas.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import device, runner, tools


@dataclass
class StepResult:
    ok: bool
    message: str
    manual: bool = False  # kräver manuell åtgärd av användaren


# ---------------------------------------------------------------------------
# 1. Boota till bootloader
# ---------------------------------------------------------------------------
def reboot_bootloader(dev: device.Device, log: runner.LogSink) -> StepResult:
    adb = tools.find_tool("adb")
    if dev.mode is device.Mode.ADB and adb:
        res = runner.run([adb, "reboot", "bootloader"], log=log)
        if res.ok:
            return StepResult(True, "Startar om till bootloader …")
        return StepResult(False, "Kunde inte starta om via adb.")
    if dev.mode is device.Mode.FASTBOOT:
        return StepResult(True, "Enheten är redan i fastboot-läge.")
    return StepResult(
        False,
        "Ingen enhet i adb-läge. Starta manuellt till bootloader "
        "(vanligen Volym ned + Ström).",
        manual=True,
    )


# ---------------------------------------------------------------------------
# 2. Kontrollera / låsa upp bootloader
# ---------------------------------------------------------------------------
def check_unlock_state(log: runner.LogSink) -> StepResult:
    fb = tools.find_tool("fastboot")
    if not fb:
        return StepResult(False, "fastboot saknas.", manual=True)
    res = runner.run([fb, "getvar", "unlocked"], log=log)
    state = device.is_unlocked(res.output)
    if state is True:
        return StepResult(True, "Bootloader är UPPLÅST.")
    if state is False:
        return StepResult(False, "Bootloader är LÅST – behöver låsas upp.")
    return StepResult(False, "Kunde inte avgöra upplåsningsstatus.", manual=True)


def unlock_bootloader(log: runner.LogSink) -> StepResult:
    """Försök standard fastboot-upplåsning.

    OBS: TCL använder ofta en enhetsspecifik upplåsning (ECID/OEMBIN/auth) som
    detta INTE täcker. Standardkommandot prövas, men kan nekas.
    """
    fb = tools.find_tool("fastboot")
    if not fb:
        return StepResult(False, "fastboot saknas.", manual=True)
    log("Provar fastboot flashing unlock (bekräfta på enhetens skärm) …")
    res = runner.run([fb, "flashing", "unlock"], log=log, timeout=120)
    if res.ok:
        return StepResult(True, "Upplåsningskommando skickat. Bekräfta på enheten.")
    log("Provar äldre kommando: fastboot oem unlock …")
    res = runner.run([fb, "oem", "unlock"], log=log, timeout=120)
    if res.ok:
        return StepResult(True, "Upplåsningskommando skickat. Bekräfta på enheten.")
    return StepResult(
        False,
        "Standardupplåsning nekades. På MediaTek (NXTPAPER) prova 'Lås upp (MTK)' "
        "nedan, eller antumbra med DA+auth-filerna. Se docs/fynd.md.",
        manual=True,
    )


def unlock_mediatek(log: runner.LogSink) -> StepResult:
    """MediaTek-upplåsning via mtkclient seccfg.

    Enheten ska vara i BROM/preloader (avstängd, håll volymknapp vid isättning
    av kabel). mtkclient väntar själv på enheten. Lyckas inte detta kan antumbra
    med DA+auth-filerna användas i stället (se docs/fynd.md).
    """
    mtk = tools.find_tool("mtk")
    if not mtk:
        return StepResult(
            False,
            "mtkclient (mtk) saknas. Installera det, eller använd antumbra "
            "(penumbra) med DA+auth-filerna – verifierad metod för NXTPAPER.",
            manual=True,
        )
    log("Kör mtkclient seccfg unlock. Anslut enheten i BROM/preloader-läge …")
    res = runner.run_streaming([mtk, "da", "seccfg", "unlock"], log=log, timeout=300)
    if res.ok:
        return StepResult(True, "seccfg unlock skickat. Starta om och kontrollera status.")
    return StepResult(
        False,
        "mtkclient kom inte åt enheten. Prova antumbra (v1.1.0+) med DA+auth: "
        "det fungerade på TCL Nxtpaper 14 (9491G). Se docs/fynd.md.",
        manual=True,
    )


# ---------------------------------------------------------------------------
# 3. Patcha boot.img med Magisk  (manuellt steg på enheten)
# ---------------------------------------------------------------------------
def unlock_antumbra(da_path: str, log: runner.LogSink) -> StepResult:
    """MediaTek-upplåsning via antumbra (penumbra): `antumbra seccfg unlock --da <DA>`.

    Verifierad metod på TCL Nxtpaper 14 (9491G). Kräver en Download Agent (DA)
    för enheten och att enheten kan ladda DA-extensions. Enheten ska vara i
    BROM/preloader. Se docs/antumbra.md.
    """
    ant = tools.find_tool("antumbra")
    if not ant:
        return StepResult(
            False,
            "antumbra saknas. Hämta den från github.com/shomykohai/penumbra "
            "(releases) och lägg i PATH. Se docs/antumbra.md.",
            manual=True,
        )
    if not da_path:
        return StepResult(False, "Ingen DA-fil vald (--da krävs).", manual=True)
    log("Kör antumbra seccfg unlock. Enheten ska vara i BROM/preloader …")
    res = runner.run_streaming(
        [ant, "seccfg", "unlock", "--da", da_path], log=log, timeout=300
    )
    if res.ok:
        return StepResult(True, "seccfg unlock skickat via antumbra. Starta om och kontrollera.")
    return StepResult(
        False,
        "antumbra seccfg unlock misslyckades. Kontrollera DA/auth, drivrutiner "
        "(WinUSB/LibUSB via Zadig, EJ UsbDk) och att DA-extensions bootade. Se docs/antumbra.md.",
        manual=True,
    )


def patch_instructions() -> StepResult:
    return StepResult(
        True,
        "Patcha boot.img med Magisk:\n"
        "  1. Installera Magisk-appen (APK) på enheten.\n"
        "  2. Lägg originalets boot.img på enheten.\n"
        "  3. Magisk → Installera → Välj och patcha en fil → välj boot.img.\n"
        "  4. Kopiera magisk_patched-xxx.img tillbaka till datorn.",
        manual=True,
    )


# ---------------------------------------------------------------------------
# 4. Flasha patchad boot
# ---------------------------------------------------------------------------
def flash_boot(patched_img: str, log: runner.LogSink, slot: str | None = None) -> StepResult:
    fb = tools.find_tool("fastboot")
    if not fb:
        return StepResult(False, "fastboot saknas.", manual=True)
    partition = "boot"
    if slot in ("a", "b"):
        partition = f"boot_{slot}"
    res = runner.run_streaming(
        [fb, "flash", partition, patched_img], log=log, timeout=600
    )
    if res.ok:
        return StepResult(True, f"Flashade {partition}. Starta om enheten.")
    return StepResult(False, f"Flash av {partition} misslyckades.")


def reboot(log: runner.LogSink) -> StepResult:
    fb = tools.find_tool("fastboot")
    if fb:
        runner.run([fb, "reboot"], log=log)
        return StepResult(True, "Startar om enheten …")
    return StepResult(False, "fastboot saknas.", manual=True)


# ---------------------------------------------------------------------------
# Översikt över flödet (visas i GUI:t)
# ---------------------------------------------------------------------------
FLOW = [
    ("Anslut & upptäck", "Hitta enheten i adb- eller fastboot-läge."),
    ("Till bootloader", "Starta om till bootloader/fastboot."),
    ("Kontrollera lås", "Läs av om bootloadern är låst eller upplåst."),
    ("Lås upp", "Försök låsa upp (TCL kan kräva enhetsspecifik metod)."),
    ("Patcha boot", "Patcha boot.img med Magisk (på enheten)."),
    ("Flasha boot", "Flasha den patchade boot.img."),
    ("Starta om", "Boota och verifiera root i Magisk."),
]
