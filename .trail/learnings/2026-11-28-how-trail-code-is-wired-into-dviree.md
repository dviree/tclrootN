---
title: How trail-code is wired into this repo and why
author: Dviree
date: 2026-11-28
branch: claude/friendly-heisenberg-gsw4bg
cost: { minutes: 12, tokens: 118454 }
id: l-f05b64b8
scope: repo
status: active
src: agent
touches:
  - CLAUDE.md
  - SNAPSHOT.md
  - BACKLOG.md
  - docs/antumbra.md
  - mac-app/app.py
  - mac-app/tclroot/steps.py
  - win-app/app.py
  - win-app/tclroot/steps.py
  - docs/resurser.md
---

Repot använder trail-code (@trailhq/trail-code) för kodkarta + learnings, plus
handskrivna minnesfiler (CLAUDE.md, SNAPSHOT.md, BACKLOG.md, /plan) som
komplement. De krockar inte: trail-code rör aldrig CLAUDE.md.
antumbra (penumbra) is the verified MTK unlock tool for TCL NXTPAPER devices.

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
- Use antumbra (shomykohai/penumbra, AGPL-3.0) as the primary MTK unlock path.
  Verified by user ant_tamer on TCL Nxtpaper 14 (9491G) with antumbra v1.1.0 +
  tcl_da-auth-firehose.zip DA/auth files, when mtkclient failed to connect.
- Command: antumbra seccfg unlock --da DA.bin  (device in BROM/preloader mode)
- DA file required: device-specific Download Agent from tcl_da-auth-firehose.zip
  (source: MediaFire link in docs/resurser.md -- UNVERIFIED until checksummed)

## Tried and ruled out
- --no-global innebär att maskin-nivå-skillen (under ~/.claude/skills/trail/) INTE
  installeras. På en ny maskin: npm install -g @trailhq/trail-code + trail init
  (eller minst trail build) för full lokal integration.
- mtkclient (mtk da seccfg unlock) is kept as fallback attempt first; antumbra
  is the confirmed fallback when mtkclient fails on TCL devices.

## Watch out
- Pre-bash-hooken blockerar bash-kommandon som nämner Trails shim-skript (de under
  .trail/ med js-ändelse) vid namn ("run only from the host's hooks"). Undvik att
  referera dem i shell-kommandon.
- .claude/settings.local.json är gitignored (personlig) - committa den inte.
- UsbDk is NOT supported by Penumbra (causes instability). On Windows use
  WinUSB or LibUSB via Zadig -- NOT UsbDk. This contradicts earlier mtkclient
  Windows docs that mentioned UsbDk.
- seccfg unlock only works if the device can load DA-extensions. If extensions
  do not boot, the command has no effect.
- antumbra error 0x7017: auth file needed. 0x7024: DAA is on, need signed DA.
  "No signer available" / "DA SLA rejected": SLA is on, paid auth required.

In the code:
- steps.unlock_antumbra(da_path, log) in both mac-app and win-app tclroot/steps.py
- GUI buttons "3c. Välj DA-fil" and "3d. Lås upp (antumbra)" in both app.py
- Full CLI reference: docs/antumbra.md
- Repo: github.com/shomykohai/penumbra (license: AGPL-3.0-or-later)
