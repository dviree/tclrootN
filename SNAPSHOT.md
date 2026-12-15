# SNAPSHOT.md

Arkitektur-blueprint för `tclrootN`. Uppdatera när strukturen ändras så att nya
sessioner slipper skanna hela repot.

_Senast uppdaterad: 2026-12-15_

## Översikt

Projektet har två linjer som nu är sammanslagna på grenen
`claude/friendly-heisenberg-gsw4bg`:

1. **Portable AIO (primär)** – en enhetlig app i repo-roten, riktad mot
   NXTPAPER 11 Plus (9469X1/X2), med **overifierade** DA/AUTH-filer i `assets/`
   (ursprung ej bekräftat – se not nedan).
2. **Research/docs + minnesfiler** – `docs/`, `.trail/`, minnesfiler.
3. **Legacy-prototyper** – `mac-app/`, `win-app/` (ersatta, kvar som referens).

```
tclrootN/
├── app.py               # PRIMÄR: Tkinter-GUI (portable AIO)
├── tclroot.py           # PRIMÄR: CLI + kärnlogik (unlock/flash/patch/ecid/sha)
├── mtk_tools.py         # MTKClient-integration (bygge/launch/seccfg-backup)
├── mtk_gui_launcher.py  # startar upstream MTKClient GUI/CLI
├── usb_tools.py         # Windows PnP/USB-status, UsbDk offline-installer-hash
├── windows_tools.py     # offline-cache: verifiera/extrahera bundlade verktyg
├── process_logs.py      # avbrytbar live-logg-läsare för subprocess
├── assets/              # DA/AUTH-filer per modell (OVERIFIERADE) + manifest.json (SHA-256)
│   ├── 9469X1_X2/       #   NXTPAPER 11 Plus (MT6789) – appens målmodell
│   ├── 9466X/           #   NXTPAPER 11 (MT6771)
│   ├── 9465X/           #   NXTPAPER 11 Gen 2 (MT6768)
│   └── 9465X6_X7/       #   NXTPAPER 11 Gen 2 (MT6768)
├── build_windows.cmd / run_windows.cmd / build_windows... # Windows-paketering
├── build_mtkclient.ps1  # bygger officiell MTKClient från källa
├── build_macos_app.sh   # → dist/tclrootN.app
├── .github/workflows/windows.yml  # CI: testar bundlade verktyg utan hårdvara
├── tests/
│   ├── test_core.py     #   kärnlogik + flash-spärrar (6 st)
│   └── test_portable.py #   offline-verktyg, USB, live-logg (4 st)
├── docs/                # research (källa: r/androidroot-guide)
│   ├── resurser.md      #   alla länkar, ordnade (overifierade)
│   ├── fynd.md          #   tekniska fynd (OEMBIN 7B3C01, PROINFO, ECID, MTK-unlock)
│   ├── verktyg.md       #   verktyg (mtkclient, antumbra, qdl/edl, Magisk, DSU)
│   ├── antumbra.md      #   antumbra/penumbra CLI-referens (verbatim) + varningar
│   ├── firmware.md      #   firmware-länkar (TCL Tab 8 9048S m.fl.)
│   └── upstream.md      #   upstream-noteringar
├── CLAUDE.md            # stående instruktioner + minnesrutin
├── BACKLOG.md           # uppgifter, buggar, idéer, >RESUME HERE
├── SNAPSHOT.md          # denna fil
├── README.md            # projektöversikt + varningar + docs-pekare
├── .claude/             # trailcode SessionStart-hook + /plan
├── .trail/              # trailcode: hooks-shim, README, learnings/, cache/ (ignorerad)
├── mac-app/             # LEGACY: TCL Root Helper (macOS, tkinter) – ersatt
└── win-app/             # LEGACY: TCL Root Helper (Windows, tkinter) – ersatt
```

## Portable AIO (primär app)

Enhetlig Python-app i roten. `app.py` är Tkinter-GUI:t, `tclroot.py` är CLI +
kärnlogik. Riktad specifikt mot **9469X (11 Plus)**: väljer den modellens
dekrypterade DA+AUTH-par ur `assets/9469X1_X2/` med SHA-256-kontroll.

Antumbra-anropet är `antumbra seccfg unlock --da <DA> --auth <AUTH>` (BÅDE da
och auth – det är skillnaden mot den gamla legacy-appen som bara hade `--da`).

Säkerhetsspärrar (i `tclroot.py`):
- Flashar patchad Magisk-img endast om fastboot rapporterar olåst **och**
  serienumret matchar den ADB-identifierade plattan.
- Kräver bekräftelsefras (t.ex. `UNLOCK 9469X`) och en komplett seccfg-backup
  (524288 byte) med verifierad SHA-256 innan write erbjuds.
- `pgpt`-diagnostik måste rapportera `compatible_probe: true` (MT6789 + seccfg).

Paketering: `dist/tclrootN.exe` (Windows, PyInstaller) och `dist/tclrootN.app`
(macOS). Offline-AIO bundlar adb/fastboot, antumbra v1.1.0 (pinnad SHA-256),
MTKClient (byggd från tag v2.1.4.1) och UsbDk x64-installer med verifierad hash.

## Root-flöde (portable AIO)

1. Identifiera plattan via ADB (serienummer sparas).
2. Antumbra-diagnostik (`pgpt`) i preloader – måste rapportera kompatibelt probe.
3. Backup av seccfg (komplett 524288 byte, SHA-256-verifierad).
4. `antumbra seccfg unlock --da ... --auth ...` efter hash-/backup-/bekräftelse.
5. Verifiera **riktig** fastboot-unlock (exitkod 0 räcker inte som bevis).
6. Patcha stock boot/init_boot med Magisk på enheten.
7. Guardad fastboot-flash (serien måste matcha) → verifiera root.

## Legacy-appar (mac-app/ och win-app/)

Tidigare fristående tkinter-prototyper, en Python-pakethjärna (`tclroot/` med
runner/tools/device/steps) + GUI per plattform. **Ersatta** av portable-appen.
Deras antumbra-steg hade bara `--da` (ofullständigt). 12 hårdvarufria tester per
app fungerar fortfarande. Tas bort när portable-appen bekräftats räcka.

## Status

- Portable kärnlogik: 12/12 tester gröna (6 core + 4 portable + legacy 12+12).
- GUI + faktisk flashning: ej körd i byggmiljö (Linux, ingen hårdvara).
- TCL-specifik unlock för 11 Plus (9469X): **ej verifierad** på hårdvara.
- DA/AUTH i `assets/`: **overifierade** filer som GPT la in. `manifest.json`
  påstår källan `tcl_da-auth-firehose(1).zip`, men proveniens och äkthet är
  **inte bekräftade** (användaren uppger att de inte är dennes egna). SHA-256
  finns i manifestet, men filerna är **inte bevisade** att ladda/låsa upp.
- trailcode: installerat (v0.30.5), wire:at för Claude Code.
