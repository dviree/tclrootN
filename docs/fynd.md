# Viktigaste tekniska fynd

Sammanställt ur Reddit-tråden och dess kommentarer. Behandla som
arbetshypoteser – inget är verifierat på NXTPAPER 11 Plus.

## OEMBIN

- **Korrigerat värde: `7B3C01`** (inte `19BA02` som angavs tidigare).
- **NPRT** är en relevant datastruktur inuti OEMBIN.

## PROINFO

- Kan innehålla **ECID**-information.

## PLLK

- Kan innehålla en **ECID-unlocklista**.

## ECID

- Används i upplåsningsflödet; se även ECID-paste i [`resurser.md`](resurser.md).

## Flashverktyg

- **SP Flash Tool v6**: nyare TCL-enheter kan använda **XML** i stället för
  **SCA** (scatter). Kontrollera vilket format 11 Plus kräver.

## FOTA

- **FOTA-verktyget** (`vehoelite/tcl-fota-tool`) kan hämta originalfirmware
  utan det vanliga Mobile Upgrade-gränssnittet.

## Upplåsning

- **Fastbootd**: partiell upplåsning har rapporterats fungera på **TCL 40 NXTPAPER**.
- Författaren uppger att metoden *borde* fungera även på surfplattor, men har
  inte verifierat det själv.

### MediaTek-upplåsning (NXTPAPER-surfplattor) — från trådens kommentarer

- **mtkclient**: GamingMK uppger att om man får mtkclient att fungera går det
  att låsa upp direkt — "troligen `seccfg unlock`-alternativet" (ej själv testat).
  Kommando: `mtk da seccfg unlock` (lås igen: `mtk da seccfg lock`).
- **antumbra (penumbra-projektet) — verifierat av användare:** `ant_tamer`
  (TCL **Nxtpaper 14, 9491G**) fick *inte* mtkclient att komma åt enheten
  ordentligt, men **låste upp bootloadern med `antumbra` v1.1.0 + DA+auth-filerna**
  från tråden. antumbra kunde dessutom läsa och skriva partitioner utan problem.
- **Praktisk slutsats för 11 Plus (också MediaTek):** prova mtkclient
  (`seccfg unlock`) först; om BROM/DA inte går att nå, prova **antumbra** med
  samma DA+auth-filer (se [`resurser.md`](resurser.md): `tcl_da-auth-firehose.zip`).

## Öppna frågor för 11 Plus

- Chipplattform: MediaTek eller Qualcomm? (avgör verktygskedja)
- Vilken scatter/XML eller DA/AUTH/Firehose som matchar 11 Plus.
- Om partiell `fastbootd`-unlock räcker, eller om full metod krävs.
