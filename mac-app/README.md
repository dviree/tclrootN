# TCL Root Helper (macOS)

En liten Mac-app som **guidar och orkestrerar** processen att låsa upp och rota
en TCL-enhet. Den driver riktiga verktyg (adb/fastboot, mtkclient, qdl, Magisk)
och loggar allt — den utför ingen magi och "rotar inte med ett klick".

> ⚠️ **Varning:** Att låsa upp bootloader och flasha RADERAR all data och kan
> bricka enheten och upphäva garantin. Gör det bara på en enhet du äger, och
> säkerhetskopiera först. Flera steg (särskilt TCL:s bootloader-upplåsning) är
> enhetsspecifika och **ännu inte verifierade** för t.ex. NXTPAPER 11 Plus –
> appen är då ärlig och säger att steget måste göras manuellt.

## Varför ingen "en-knapp-root"

Root kräver i praktiken två saker:

1. **Upplåst bootloader.** På TCL är detta ofta enhetsspecifikt
   (ECID/OEMBIN/auth via MediaTek BROM eller Qualcomm Firehose), inte bara
   `fastboot flashing unlock`. Se [`../docs/fynd.md`](../docs/fynd.md).
2. **Patchad boot.img** med Magisk, som flashas tillbaka.

Appen automatiserar det som säkert går och guidar resten.

## Körning (utan att bygga .app)

```bash
cd mac-app
python3 app.py
```

Kräver macOS Python med tkinter. Saknas tkinter:

```bash
brew install python-tk
```

## Bygga en .app

```bash
cd mac-app
./build_app.sh
open "dist/TCL Root Helper.app"
```

## Nödvändiga verktyg

Appen letar efter dessa och visar installationstips om de saknas:

| Verktyg | Syfte | Installation |
|---|---|---|
| `adb` / `fastboot` | Prata med / flasha enheten | `brew install --cask android-platform-tools` |
| `mtk` (mtkclient) | MediaTek BROM/DA | `pip3 install --user git+https://github.com/bkerler/mtkclient` |
| `qdl` | Qualcomm EDL/Firehose | `brew install qdl` eller bygg från källa |
| Magisk (på enheten) | Patcha boot.img | APK från [topjohnwu/Magisk](https://github.com/topjohnwu/Magisk) |

## Flöde i appen

1. **Till bootloader** – startar om enheten till fastboot.
2. **Kontrollera lås** – läser `fastboot getvar unlocked`.
3. **Lås upp (fastboot)** – provar standardupplåsning.
   **3b. Lås upp (MTK)** – MediaTek `seccfg unlock` via mtkclient; fungerar inte
   det, använd **antumbra** (penumbra) med DA+auth-filerna (verifierat på TCL
   Nxtpaper 14). Se [`../docs/fynd.md`](../docs/fynd.md).
4. **Patcha boot (guide)** – instruktioner för Magisk-patchning.
5. **Välj patchad img** – peka ut `magisk_patched-*.img`.
6. **Flasha boot** – `fastboot flash boot <img>`.
7. **Starta om** – boota och verifiera root i Magisk.

## Tester

Kärnlogiken (parsning av verktygsutdata m.m.) har enhetstester utan hårdvara:

```bash
python3 mac-app/tests/test_core.py
```

## Status och begränsningar

- Testad: ren kärnlogik (12/12 tester). GUI och verktygskörning kräver en Mac
  med enhet ansluten och har **inte** kunnat köras i byggmiljön (Linux, utan
  hårdvara).
- TCL-specifik bootloader-upplåsning är inte implementerad end-to-end eftersom
  rätt DA/AUTH/Firehose/ECID för målenheten inte är verifierat. Se projektets
  `docs/`.
