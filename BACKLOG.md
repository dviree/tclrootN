# BACKLOG.md

Buggar, stubbar, idéer och sessionsöverskridande arbete. Uppdatera `>RESUME HERE`
innan du avslutar om arbete återstår.

---

## >RESUME HERE

Antumbra (penumbra) är nu fullt integrerat i båda apparna. Nästa naturliga steg:

- Verifiera chipplattform för NXTPAPER 11 Plus (adb shell getprop ro.board.platform).
- Skaffa och checksummera DA/auth-filerna (tcl_da-auth-firehose.zip, se resurser.md).
- Testa hela flödet med hårdvara när enhet finns tillgänglig.

OBS för ny maskin: kör `npm install -g @trailhq/trail-code` och `trail init`
(eller minst `trail build`) för full lokal integration.

---

## Att göra

- [ ] **Verifiera 11 Plus-chipset.** Kör appens "Upptäck enhet" eller
      `adb shell getprop ro.board.platform`. Avgör mtkclient vs edl/Firehose.
- [x] **antumbra CLI-syntax.** Integrerat i båda apparna. Eget steg (3c+3d) med
      DA-filsväljare. Se docs/antumbra.md. Verifierad: ant_tamer, TCL Nxtpaper 14.
- [ ] **Verifiera externa filer.** Checksummor/innehåll för `tcl.zip`,
      `tcl_da-auth-firehose.zip`, scatter/XML. Lägg checksummor i `docs/`.
- [ ] **Hitta/länka boot.img-källa** för 11 Plus (FOTA-verktyg eller Mobile Upgrade).
- [ ] **Delad kärna?** Överväg att bryta ut gemensam logik så mac/win inte dubblas
      (t.ex. en `core/`-mapp + plattformsspecifik `tools.py`). Avväg mot enkelheten
      i att varje app är fristående.

## Idéer / framtida build-out

- [ ] Partiell `fastbootd`-unlock som eget flödessteg (rapporterat på TCL 40 NXTPAPER).
- [ ] DSU-Sideloader-steg (prova GSI utan permanent flash).
- [ ] Automatisk nedladdning av verktyg (platform-tools) från appen.
- [ ] Logg till fil + "exportera logg"-knapp.
- [ ] Linux-app (`linux-app/`) för komplett täckning.

## Kända begränsningar / risker

- GUI och flashning ej testade i byggmiljön (Linux, ingen hårdvara).
- TCL-upplåsning är enhetsspecifik; standard-fastboot nekas ofta.
- Externa nedladdningar är **overifierade** – behandla som otillförlitliga.

## Öppna frågor

- Är den andra skärmbilden (r/sweden, lönesamtal) relevant? Antas nej tills vidare.
- Ska `mac-app/` finnas kvar nu när fokus är Windows? Avvaktar svar; båda ligger kvar.

## Klart (logg)

- [x] Initial docs från Reddit-guiden.
- [x] macOS-app (TCL Root Helper).
- [x] MediaTek-unlock (mtkclient seccfg + antumbra) i docs och appar.
- [x] Windows-app (win-app/).
- [x] Minnesrutin (CLAUDE.md, SNAPSHOT.md, BACKLOG.md, /plan).
- [x] trailcode (@trailhq/trail-code) installerat + wire:at för Claude Code.
