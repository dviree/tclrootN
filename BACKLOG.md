# BACKLOG.md

Buggar, stubbar, idéer och sessionsöverskridande arbete. Uppdatera `>RESUME HERE`
innan du avslutar om arbete återstår.

---

## >RESUME HERE

**Sammanslagning klar (lokalt):** grenen `portable-complete` (GPT:s enhetliga
offline-AIO + overifierade DA/AUTH-assets, ursprung ej bekräftat) är inslagen i
`claude/friendly-heisenberg-gsw4bg`. Primär app är `app.py` + `tclroot.py` i
roten, riktad mot 9469X (11 Plus) med `assets/9469X1_X2/` (DA+AUTH, SHA-256 i
manifest). De gamla `mac-app/`/`win-app/`-prototyperna är borttagna.

Viktig korrigering: antumbra-unlock kräver **`--da` OCH `--auth`** (portable-appen
gör rätt; legacy-apparna hade bara `--da`).

**Status: pushat** till origin/claude/friendly-heisenberg-gsw4bg (inkl. assets).
Konsoliderade även `main`s info-panel-commit; `offline-aio`/`mtkclient-offline`
är innehållsmässigt ersatta av portable-complete.

Nästa naturliga steg:
- Klargör DA/AUTH-filernas ursprung (användaren uppger att de inte är dennes).
- Verifiera DA/AUTH mot verklig 9469X-firmware (manifestet bevisar bara filhash).
- Testa hela flödet med hårdvara när enhet finns.

OBS för ny maskin: kör `npm install -g @trailhq/trail-code` och `trail init`
(eller minst `trail build`) för full lokal integration.

---

## Att göra

- [ ] **Verifiera 11 Plus-chipset.** Kör appens "Upptäck enhet" eller
      `adb shell getprop ro.board.platform`. Avgör mtkclient vs edl/Firehose.
- [x] **antumbra CLI-syntax.** Portable-appen kör `seccfg unlock --da ... --auth ...`
      mot assets/9469X1_X2/. Se docs/antumbra.md. (Legacy-apparna hade bara `--da`.)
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
- Vad är `assets/`-filernas verkliga ursprung? (Ej användarens egna enligt denne.)

## Klart (logg)

- [x] Initial docs från Reddit-guiden.
- [x] MediaTek-unlock (mtkclient seccfg + antumbra) i docs.
- [x] Minnesrutin (CLAUDE.md, SNAPSHOT.md, BACKLOG.md, /plan).
- [x] trailcode (@trailhq/trail-code) installerat + wire:at för Claude Code.
- [x] Sammanslaget med portable-AIO (GPT); gamla mac-app/win-app borttagna.
