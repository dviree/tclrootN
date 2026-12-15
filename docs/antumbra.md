# Antumbra / Penumbra (MediaTek)

Källa: <https://penumbra.itssho.my/> · repo: `github.com/shomykohai/penumbra`

- **Penumbra** = en WIP flash-tool-kärna (Rust-crate/bibliotek) för MediaTek-enheter (backend).
- **Antumbra** = CLI + TUI skriven i Rust som använder Penumbra (frontend).

Detta är den verifierade metoden från Reddit-tråden: `ant_tamer` låste upp en
TCL **Nxtpaper 14 (9491G)** med antumbra + DA/auth-filer när mtkclient inte kom åt
enheten. Relevant för NXTPAPER 11 Plus (också MediaTek).

## Förutsättningar

- En **Download Agent (DA)** för enheten (`--da DA.bin`). Källor i
  [`resurser.md`](resurser.md): `tcl_da-auth-firehose.zip` (MediaFire), eller
  **`shomykohai/mtk-payloads`** (samma författare som penumbra, öppet git-repo –
  lättare att granska). Båda **overifierade** tills granskade.
- Har enheten **DAA** krävs enhetens specifika DA. Har den **SLA** krävs engineering-
  preloader eller betald auth (penumbra har vissa SLA-nycklar, men inte för alla OEM).
- Enheten ansluts i **BROM/preloader**-läge.

### Drivrutiner

- **Windows:** `antumbra.exe` från GitHub releases. Drivrutiner via **Zadig**:
  stock MediaTek USB-drivrutin räcker normalt; för **Linecode-exploiten** krävs
  **WinUSB** eller **LibUSB**.
  ⚠️ **UsbDk stöds INTE av Penumbra** (instabilt/underhålls ej).
- **Linux:** release-binär + **udev-regler** (hämta från mtkclient) och gruppåtkomst
  till USB. Arch: `PKGBUILD` i repo. NixOS: `flake.nix` eller frostix.
- **Android/Termux:** bygg från källa med Rust nightly, kräver **root**; endast
  libusb-backend.

Installation (Arch-exempel, verbatim):

```sh
git clone github.com/shomykohai/penumbra.git
cd penumbra/app/res/arch
makepkg -si
```

## CLI – vanliga kommandon (verbatim)

Alla kommandon kräver `--da DA.bin`.

```sh
# Lista partitioner (alias: gpt)
antumbra pgpt --da DA.bin

# Läsa partition (alias: r, upload, up)
antumbra read boot_a boot.bin --da DA.bin
# Om read inte fungerar (alias: rf)
antumbra read-flash boot_a boot.bin --da DA.bin
# Dumpa alla utom valda
antumbra read-all --skip userdata,super --da DA.bin

# Skriva partition (alias: w, download, dl)
antumbra write boot_a boot.bin --da DA.bin
# Via write flash (alias: wf)
antumbra write-flash boot_a boot.bin --da DA.bin

# Radera / formatera (alias: e / ft)
antumbra erase boot_a --da DA.bin
antumbra format boot_a boot.bin --da DA.bin

# Omstart / avstängning
antumbra reboot <normal|home-screen|fastboot|meta|test> --da DA.bin
antumbra shutdown --da DA.bin

# Läs minne
antumbra peek 0x0 0x20000 brom.bin --da DA.bin
```

### Låsa upp / låsa bootloader

```sh
# Låser upp / låser seccfg-partitionen
antumbra seccfg <unlock|lock> --da DA.bin --auth AUTH.auth
```

> **OBS:** TCL-enheter med DAA/SLA kräver **både** `--da` och `--auth`. Portable-
> appen (`tclroot.py`) kör mot `assets/9469X1_X2/` med det dekrypterade DA+AUTH-
> paret och SHA-256-kontroll. Enbart `--da` räcker inte på dessa enheter.

⚠️ **Varningar (från dokumentationen):**
- `seccfg unlock` kräver att enheten kan **ladda DA-extensions** (annars händer
  inget – se efter meddelandet om att extensions bootat).
- Alla OEM går **inte** att låsa upp så här. Kommandot rör bara seccfg; vissa
  (OnePlus, Xiaomi) använder RPMB-lås.
- Flasha aldrig `preloader` med `write-flash` utan korrekt UFS_BOOT/EMMC_BOOT-header
  – då brickas enheten. Använd `write`/`download` för preloader.

## Vanliga fel (FAQ)

- **0x7017** (BROM): auth-fil krävs. **0x7024** (preloader): DA klarade inte
  signaturkontroll – DAA är på, skaffa rätt DA.
- **SendDA 0x1D0D / "No signer available" / DA SLA rejected**: SLA är på →
  betald/online-auth krävs. Inte en bugg.
