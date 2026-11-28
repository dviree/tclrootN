# Verktyg (open source)

Verktyg som är relevanta för tclrootN. `tcl-fota-tool` är direkt länkat i
tråden; de övriga är kompletterande projekt för de metoder som diskuteras.

| Repository | Funktion | Plattform |
|---|---|---|
| [vehoelite/tcl-fota-tool](https://github.com/vehoelite/tcl-fota-tool) | Hämta TCL-firmware (FOTA) | TCL |
| [bkerler/mtkclient](https://github.com/bkerler/mtkclient) | Kommunikation med MediaTek-chip (BROM/DA); `seccfg unlock` | MediaTek |
| antumbra (penumbra-projektet) | Alternativ MTK-upplåsning när mtkclient inte når enheten; kräver DA+auth. Verifierad på TCL Nxtpaper 14 (9491G) | MediaTek |
| [linux-msm/qdl](https://github.com/linux-msm/qdl) | Qualcomm Download Tool (Firehose/EDL) | Qualcomm |
| [topjohnwu/Magisk](https://github.com/topjohnwu/Magisk) | Root och patchning av boot-image | Android |
| [VegaBobo/DSU-Sideloader](https://github.com/VegaBobo/DSU-Sideloader) | Installation av GSI via Dynamic System Updates | Android |

## Val av verktygskedja

Beror på chipplattformen i NXTPAPER 11 Plus:

- **MediaTek** → `mtkclient` + SP Flash Tool (scatter `.sca` eller XML).
- **Qualcomm** → `qdl` + Firehose-programmer.

När enheten är upplåst:

- **Magisk** för root (patcha `boot.img`).
- **DSU-Sideloader** för att prova en GSI utan permanent flash.
