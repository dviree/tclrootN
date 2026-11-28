# CLAUDE.md

Instruktioner som gäller varje tur i detta repo (`tclrootN`). Håll kort och
uppdatera över tid.

## Vad projektet är

Forsknings- och verktygsprojekt för att låsa upp (bootloader unlock) och rota
TCL-enheter, primärt **TCL NXTPAPER 11 Plus** (MediaTek). Innehåller:

- `docs/` – sammanställd research (länkar, fynd, verktyg, firmware).
- `mac-app/` – TCL Root Helper för macOS (Python/tkinter).
- `win-app/` – TCL Root Helper för Windows (Python/tkinter).

## trailcode (@trailhq/trail-code) – installerat

Det riktiga verktyget är installerat och wire:at i repot (Claude Code):
`.claude/settings.json` (SessionStart-hook) och `.trail/` (hooks-shim, kodkarta).
En ny session plockar upp det automatiskt. Verktyget bygger en **kodkarta**
(tree-sitter, cache i `.trail/cache/`) och sparar **learnings** i
`.trail/learnings/` som hela teamet läser.

Användbara kommandon (CLI `trail`):
- `trail ask "<fråga>"` – rangordnat svar med kod inlinad på file:line.
- `trail callers <symbol>` / `trail skeleton <fil>` / `trail grep <mönster>`.
- `trail note --title "<ämne>"` – spara en learning från sessionen.
- `trail check` – jämför din diff mot repots learnings.
- `trail build` – (åter)bygg kodkartan (teammedlemmar kör detta lokalt).

Obs: `.trail/hook.cjs`/`statusline.cjs` körs bara via Claude Codes hooks – kör
dem aldrig för hand. På en ny maskin: `npm install -g @trailhq/trail-code` och
`trail build` (eller `trail init` för full lokal integration inkl. skill/statusline).

## Minnes-/kontextfiler (kompletterar trailcode)

Detta repo har även tre handskrivna minnesfiler. **Läs dem i början av en uppgift**
i stället för att skanna hela repot, och **uppdatera dem när en uppgift är klar**:

- **CLAUDE.md** (denna fil) – stående instruktioner och arbetssätt.
- **SNAPSHOT.md** – aktuell arkitektur-blueprint. Uppdatera när struktur ändras.
- **BACKLOG.md** – buggar, stubbar, idéer och ett `>RESUME HERE`-block för
  uppgifter som spänner över flera sessioner. Uppdatera `>RESUME HERE` innan du
  avslutar om arbete återstår.

Kommandon:
- `/plan` – scopa ny arkitektur (gärna med Fable). Låt den skriva till BACKLOG
  så en billigare modell kan utföra arbetet.
- `/compact` – komprimera konversationen i långa scoping-sessioner.

## Arbetssätt / regler

- **Språk:** svara användaren på svenska. Kod, kommandon och commit-meddelanden
  på engelska.
- **Säkerhet först:** detta rör flashning som kan bricka enheter. Påstå aldrig
  att ett overifierat steg fungerar. Markera externa filer (firmware, DA/AUTH/
  Firehose) som **overifierade** tills de granskats. Ladda inte ner dem ospecifikt.
- **Ärlighet:** apparna orkestrerar riktiga verktyg – ingen "en-knapps-root".
- **Tester:** kärnlogiken i apparna ska vara testbar utan hårdvara. Kör
  `python3 <app>/tests/test_core.py` efter ändringar; håll dem gröna.
- **Håll mac-app/ och win-app/ i synk** när delad logik (runner/device/steps)
  ändras.
- **Git:** utveckla på grenen `claude/friendly-heisenberg-gsw4bg`. Skapa inte PR
  om användaren inte ber om det.

## När en uppgift är klar

1. Uppdatera SNAPSHOT.md om arkitekturen ändrats.
2. Uppdatera BACKLOG.md (bocka av, lägg till nya idéer/buggar, uppdatera
   `>RESUME HERE`).
3. Uppdatera denna fil om arbetssättet ändrats.
4. Committa och pusha.
