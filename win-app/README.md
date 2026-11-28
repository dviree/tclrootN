# TCL Root Helper (Windows)

Windows-version av appen som **guidar och orkestrerar** processen att låsa upp
och rota en TCL-enhet. Den driver riktiga verktyg (adb/fastboot, mtkclient,
edl, Magisk, antumbra) och loggar allt — ingen "root med ett klick".

> ⚠️ **Varning:** Att låsa upp bootloader och flasha RADERAR all data och kan
> bricka enheten och upphäva garantin. Gör det bara på en enhet du äger, och
> säkerhetskopiera först. TCL:s bootloader-upplåsning är ofta enhetsspecifik och
> **inte verifierad** för t.ex. NXTPAPER 11 Plus – appen är då ärlig och säger
> att steget måste göras manuellt.

## Körning (enklast)

1. Installera **Python 3** från <https://www.python.org/downloads/> och kryssa i
   *"Add python.exe to PATH"* (tkinter ingår som standard).
2. Dubbelklicka **`run.bat`** (eller kör `python app.py` i mappen).

## Bygga en fristående .exe

```bat
pip install pyinstaller
build_exe.bat
```

Resultat: `dist\TCLRootHelper.exe` (kräver ingen installerad Python).

## Nödvändiga verktyg + drivrutiner

Appen letar efter verktygen och visar installationstips om de saknas.

| Verktyg | Syfte | Installation |
|---|---|---|
| `adb` / `fastboot` | Prata med / flasha enheten | `winget install Google.PlatformTools` |
| `mtk` (mtkclient) | MediaTek BROM/DA, `seccfg unlock` | `pip install git+https://github.com/bkerler/mtkclient` |
| `edl` (edlclient) | Qualcomm EDL/Firehose | `pip install edlclient` |
| `antumbra` | MTK-upplåsning (penumbra) + DA/auth | Hämta från penumbra-projektet, lägg i PATH |
| Magisk (på enheten) | Patcha boot.img | APK från [topjohnwu/Magisk](https://github.com/topjohnwu/Magisk) |

**Drivrutiner på Windows (viktigt):**

- **Google USB-drivrutin** för adb/fastboot (Android SDK, eller tillverkarens).
- **MediaTek**: för mtkclient krävs **UsbDk** eller libusb (installeras via
  mtkclients `setup`-skript); enheten ansluts i **BROM/preloader**-läge.
- **Qualcomm**: **Qualcomm HS-USB QDLoader 9008**-drivrutin för EDL.

## Flöde i appen

1. **Till bootloader** – startar om enheten till fastboot.
2. **Kontrollera lås** – läser `fastboot getvar unlocked`.
3. **Lås upp (fastboot)** – provar standardupplåsning.
   **3b. Lås upp (MTK)** – `mtk da seccfg unlock`; fungerar inte det, använd
   **antumbra** (penumbra) med DA+auth-filerna (verifierat på TCL Nxtpaper 14).
   Se [`../docs/fynd.md`](../docs/fynd.md).
4. **Patcha boot (guide)** – Magisk-patchning.
5. **Välj patchad img** – peka ut `magisk_patched-*.img`.
6. **Flasha boot** – `fastboot flash boot <img>`.
7. **Starta om** – boota och verifiera root i Magisk.

## Tester

```bat
python win-app\tests\test_core.py
```

## Status och begränsningar

- Testad: ren kärnlogik (12/12 tester). GUI och verktygskörning kräver en
  Windows-dator med enhet ansluten och har **inte** kunnat köras i byggmiljön
  (Linux, utan hårdvara).
- TCL-specifik bootloader-upplåsning är inte implementerad end-to-end eftersom
  rätt DA/AUTH/Firehose/ECID för målenheten inte är verifierat. Se `docs/`.
