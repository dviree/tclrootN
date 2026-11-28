# tclrootN

Forsknings- och dokumentationsprojekt för att låsa upp (bootloader unlock) och
rota TCL-enheter, med **TCL NXTPAPER 11 Plus** som primärt mål.

Materialet bygger på den sammanställande Reddit-guiden *"Guide to unlocking TCL
devices and additional info"* (u/GamingMK, publicerad 2025-09-01) i
[r/androidroot](https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/),
samt kompletterande open source-verktyg.

> ⚠️ **Varning**
> Att låsa upp bootloader och flasha firmware kan göra enheten obrukbar
> (brickad), radera all data och upphäva garantin. Gör ingenting mot en enhet
> du inte äger, och säkerhetskopiera allt först.
>
> **Ingen av de externa nedladdningarna (firmware, DA/AUTH/Firehose, scatter,
> EXE-filer m.m.) är verifierad i detta projekt** – varken innehåll,
> säkerhet eller kompatibilitet med NXTPAPER 11 Plus. Behandla dem som
> otillförlitliga tills de granskats. Flera scatter-/XML-filer gäller
> dessutom andra modeller än 11 Plus.

## Status

| Område | Läge |
|---|---|
| Målenhet | TCL NXTPAPER 11 Plus (ej verifierad kompatibilitet) |
| Nedladdade filer granskade | ❌ Nej |
| Metod verifierad på 11 Plus | ❌ Nej |
| Partiell unlock rapporterad | ✅ på TCL 40 NXTPAPER (av andra) |

## Innehåll

- [`docs/resurser.md`](docs/resurser.md) – samtliga länkar från tråden, ordnade.
- [`docs/fynd.md`](docs/fynd.md) – de viktigaste tekniska fynden (OEMBIN, PROINFO, ECID m.m.).
- [`docs/verktyg.md`](docs/verktyg.md) – open source-verktyg och vad de används till.
- [`docs/firmware.md`](docs/firmware.md) – firmware-länkar (TCL Tab 8 9048S m.fl.).
- [`win-app/`](win-app/) – **TCL Root Helper för Windows** (GUI, run.bat, .exe-bygge).
- [`mac-app/`](mac-app/) – TCL Root Helper för macOS (GUI, .app-bygge).

## Nästa steg

1. Verifiera checksummor och innehåll i de nedladdade arkiven innan de används.
2. Bekräfta vilken chipplattform NXTPAPER 11 Plus använder (MediaTek → mtkclient/SP Flash Tool, Qualcomm → qdl/Firehose).
3. Lokalisera rätt scatter/XML eller DA/AUTH/Firehose för just 11 Plus.
4. Testa partiell unlock via `fastbootd` innan fullständig metod prövas.
