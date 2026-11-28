---
title: How trail-code is wired into this repo and why
author: Dviree
date: 2026-11-28
branch: claude/friendly-heisenberg-gsw4bg
cost: { minutes: 1, tokens: 3176 }
id: l-f05b64b8
scope: repo
status: active
src: agent
touches:
  - CLAUDE.md
  - SNAPSHOT.md
  - BACKLOG.md
---

Repot använder trail-code (@trailhq/trail-code) för kodkarta + learnings, plus
handskrivna minnesfiler (CLAUDE.md, SNAPSHOT.md, BACKLOG.md, /plan) som
komplement. De krockar inte: trail-code rör aldrig CLAUDE.md.

## Decided
- Wire:a bara Claude Code och håll allt i repot.
- Behåll de handskrivna minnesfilerna vid sidan av trail-codes learnings.
- Telemetri avstängd under setup.

In the code:
- Init-kommando: trail init --agents claude --no-global (Claude-only, inga
  skrivningar utanför repot).
- Telemetri: körde allt med DO_NOT_TRACK=1.
- Committat (delat): .claude/settings.json och de delade filerna under .trail/.
- Ignorerat (personligt/lokalt): .claude/settings.local.json, statusline-shimen
  och cachen under .trail/.

## Tried and ruled out
- --no-global innebär att maskin-nivå-skillen (under ~/.claude/skills/trail/) INTE
  installeras. På en ny maskin: npm install -g @trailhq/trail-code + trail init
  (eller minst trail build) för full lokal integration.

## Watch out
- Pre-bash-hooken blockerar bash-kommandon som nämner Trails shim-skript (de under
  .trail/ med js-ändelse) vid namn ("run only from the host's hooks"). Undvik att
  referera dem i shell-kommandon.
- .claude/settings.local.json är gitignored (personlig) - committa den inte.
