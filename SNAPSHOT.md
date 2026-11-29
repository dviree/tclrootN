# SNAPSHOT.md

Arkitektur-blueprint för `tclrootN`. Uppdatera när strukturen ändras så att nya
sessioner slipper skanna hela repot.

_Senast uppdaterad: 2026-11-28_

## Översikt

```
tclrootN/
├── CLAUDE.md            # stående instruktioner + minnesrutin
├── BACKLOG.md           # uppgifter, buggar, idéer, >RESUME HERE
├── SNAPSHOT.md          # denna fil
├── README.md            # projektöversikt + varningar
├── .claude/
│   ├── settings.json    # trailcode SessionStart-hook (delad)
│   ├── settings.local.json # trailcode statusline + allowlist (personlig, gitignored)
│   └── commands/plan.md # /plan-kommandot
├── .trail/              # trailcode: hooks-shim, README, learnings/, cache/ (ignorerad)
├── docs/                # research (källa: r/androidroot-guide)
│   ├── resurser.md      #   alla länkar, ordnade (overifierade)
│   ├── fynd.md          #   tekniska fynd (OEMBIN, PROINFO, ECID, MTK-unlock)
│   ├── verktyg.md       #   verktyg (mtkclient, antumbra, qdl/edl, Magisk, DSU)
│   ├── antumbra.md      #   antumbra/penumbra CLI-referens (verbatim) + varningar
│   └── firmware.md      #   firmware-länkar (TCL Tab 8 9048S m.fl.)
├── mac-app/             # TCL Root Helper (macOS)
└── win-app/             # TCL Root Helper (Windows)
```

## Apparna (mac-app/ och win-app/)

Samma arkitektur på båda plattformarna. En Python-pakethjärna + tkinter-GUI.

```
<app>/
├── app.py               # tkinter-GUI: stegknappar + live-logg, bakgrundstrådar
├── tclroot/
│   ├── __init__.py
│   ├── runner.py        # subprocess-körning (run / run_streaming), CommandResult
│   ├── tools.py         # verktygsupptäckt + installationstips (PLATTFORMSSPECIFIK)
│   ├── device.py        # enhetsupptäckt + parsning av adb/fastboot/getprop
│   └── steps.py         # högnivåsteg: bootloader/unlock/MTK/patch/flash/reboot
├── tests/test_core.py   # hårdvarufria enhetstester (12 st)
└── README.md
```

Paketering:
- macOS: `build_app.sh` → `dist/TCL Root Helper.app`.
- Windows: `run.bat` (starta), `build_exe.bat` → `dist/TCLRootHelper.exe` (PyInstaller).

### Modulansvar

| Modul | Ansvar | Plattformsberoende? |
|---|---|---|
| `runner` | Köra kommandon, fånga/strömma utdata | Nej (mac använder shlex, win egen quote) |
| `device` | Upptäcka enhet, parsa utdata, gissa chipset | Nej |
| `steps` | Orkestrera root-flödet | Nej (slår upp verktyg via `tools`) |
| `tools` | Hitta verktyg (`.exe` på win) + installtips | **Ja** |
| `app` | GUI | Nej i logik, ja i typsnitt/texter |

### Skillnader win-app vs mac-app

- `tools.py`: win hanterar `.exe/.bat` (PATHEXT), Windows-sökvägar, winget/pip,
  `edl` i stället för `qdl`, plus `antumbra`.
- `runner.py`: win har egen enkel citering (ej shlex).
- `app.py`: Segoe UI/Consolas, ASCII-loggmarkörer, drivrutinsvarning.
- Paketering: `.bat`/PyInstaller i stället för `.app`.

## Root-flöde (båda apparna)

1. Upptäck enhet (adb → fastboot).
2. Starta om till bootloader.
3. Kontrollera lås (`fastboot getvar unlocked`).
4. Lås upp: fastboot standard **eller** MediaTek `mtk da seccfg unlock`
   **eller** antumbra `seccfg unlock --da DA.bin` (verifierat på TCL Nxtpaper 14).
5. Patcha boot.img med Magisk (manuellt på enheten).
6. Flasha boot (`fastboot flash boot`).
7. Starta om, verifiera root.

## Status

- Kärnlogik: testad, 12/12 per app.
- GUI + faktisk flashning: ej körd i byggmiljö (Linux, ingen hårdvara).
- TCL-specifik unlock för 11 Plus: **ej verifierad** end-to-end.
- trailcode: installerat (v0.30.5), kodkarta byggd (138 noder, 245 edges).
