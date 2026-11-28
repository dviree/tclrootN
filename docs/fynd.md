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

## Öppna frågor för 11 Plus

- Chipplattform: MediaTek eller Qualcomm? (avgör verktygskedja)
- Vilken scatter/XML eller DA/AUTH/Firehose som matchar 11 Plus.
- Om partiell `fastbootd`-unlock räcker, eller om full metod krävs.
