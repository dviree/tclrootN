# tclrootN

## TCL NXTPAPER 11 family files

The `assets/` folder contains four model-labeled DA/AUTH pairs. `manifest.json` claims they come from a `tcl_da-auth-firehose(1).zip`, but their **provenance and authenticity are unverified** — treat them as untrusted external files. See [`assets/manifest.json`](assets/manifest.json) for the recorded SHA-256 hashes and scatter-derived `seccfg` sizes. The current GUI's guided unlock workflow is **only for 9469X1/X2**. Use the upstream [Penumbra / Antumbra](https://github.com/shomykohai/penumbra) project directly for research on other models. No model has been verified on connected hardware by this repository.

| Product | Model in source archive | DA/AUTH folder | `seccfg` size |
| --- | --- | --- | ---: |
| NXTPAPER 11 | 9466X | `9466X` | 8 MiB |
| NXTPAPER 11 Gen 2 | 9465X | `9465X` | 512 KiB |
| NXTPAPER 11 Gen 2 | 9465X6/X7 | `9465X6_X7` | 8 MiB |
| NXTPAPER 11 Plus | 9469X1/X2 | `9469X1_X2` | 512 KiB |

The archive's `9465X` configuration refers to `9465G` and a DA version absent from its own folder. Treat this pair as **unverified**. The `9166G` folder appears to belong to TCL TAB 11, so it is excluded. Firehose programmers concern Qualcomm devices; these NXTPAPER 11 folders contain MediaTek DA/AUTH files. No full firmware or generic vendor executables are committed.

## Windows Offline AIO release

Download `tclrootN-Offline-AIO.exe` from [GitHub Releases](https://github.com/dviree/tclrootN/releases). No Python installation or internet connection is needed at runtime, even on first launch. ADB, fastboot, their Windows DLLs, Antumbra v1.1.0, MTKClient from upstream tag v2.1.4.1 and the model-labeled DA/AUTH files are embedded. The upstream MTKClient GUI and CLI, verified UsbDk x64 installer, live Antumbra logs and passive USB monitoring are included. The executable verifies and extracts tools into a versioned cache under `%LOCALAPPDATA%\\tclrootN\\tools`; **Check Windows tools** verifies the embedded files again. Third-party notices and source links are included in that directory. The build downloads tools from their official sources and checks Antumbra's pinned SHA-256. CI tests the packaged tools with an empty cache before publishing.

Signed OEM USB drivers may still be needed; matching stock firmware and a Magisk-patched image are separate requirements. The unsigned executable and experimental unlock have not been verified on physical hardware.

The manual setup instructions below are for running from source.

Desktop and CLI toolkit for the TCL NXTPAPER 11 Plus (9469X, 9469X1, 9469X2). **Bootloader unlocking is not confirmed on this model.** The Windows app can attempt the Antumbra `seccfg unlock` method with model-specific DA/AUTH files. It can flash a Magisk-patched image only when fastboot explicitly reports an unlocked bootloader and its serial matches the previously identified ADB tablet. Use only with a device you own.

## Portable controls

- **Install UsbDk (offline)**: verifies the embedded MSI and requests UAC; no silent or automatic driver changes.
- **Open MTKClient GUI / CLI**: launch the original advanced tools with explicit confirmation; guided tclrootN safeguards do not apply inside these tools. Close them before resuming the guided workflow.
- USB status polls Windows PnP and shows matching MediaTek/TCL/Google device identifiers, names, status, and UsbDk service registration. Brief USB transitions can be missed; PnP names are not proof of device identity or boot mode.
- Antumbra and MTKClient stream available stdout/stderr. Read-only diagnostics can be cancelled; backup/unlock operations cannot be cancelled through the GUI. A tool may buffer its own output.
- CI tests the embedded GUI without hardware and verifies the UsbDk MSI hash; it does not install a kernel driver or test actual bootloader unlock.

## Windows + MTKClient (experimental)

The [official MTKClient project](https://github.com/bkerler/mtkclient/tree/v2.1.4.1) is built from source, not from an unverified portable archive. [MTKClientPortable](https://github.com/the-curious-2025/MTKClientPortable) was reviewed as a reference only. Install the embedded official UsbDk x64 MSI using **Install UsbDk (offline)**; Windows asks for administrator approval. The installer hash is pinned to the Microsoft winget manifest. If the stock MediaTek port driver is missing, obtain a signed OEM driver separately.

1. Identify the authorized tablet with ADB, then power it off and unplug USB.
2. Start **MTKClient diagnostic**, then reconnect the powered-off tablet. For MT6789, upstream recommends preloader mode without pressing buttons. A 4PDA report of Volume Up + Power in BROM applies to 9466X, not verified on 9469X.
3. Review live chipset and GPT output. Diagnostic may load a DA into RAM; no partition write is requested. Cancel is available for diagnostics only.
4. Proceed with **MTKClient back up seccfg** only if the probe confirms MT6789 and seccfg. A complete 524288-byte backup is required.
5. The experimental unlock requires a recent backup, explicit confirmation and the same tablet. It may erase data or brick the device. Verify actual unlocked fastboot status before flashing any image.

The TCL DA/AUTH pair is supplied to MTKClient as an experimental loader/auth combination. Its compatibility with upstream V6 is not established. Do not substitute loaders for unrelated devices. The GUI does not claim successful unlocking from an exit code alone. Source and license notices accompany the release.

## Windows + Antumbra v1.1.0

The unverified TCL archive (per `manifest.json`) contains `9469X1_X2` DA and AUTH files; the GUI selects that model's decrypted DA/AUTH pair, with SHA-256 checks. Its scatter identifies `seccfg` as a 524288-byte partition; its `flash.xml` points to another device and is excluded. File labels and hashes do **not** prove that the DA will load on a particular firmware or that `seccfg unlock` will unlock this tablet. The Reddit commenter reported success on **9491G** with Antumbra but did not publish their exact command; `seccfg unlock` is an inference from Antumbra's official documentation. The offline release embeds the official Antumbra executable; source checkouts do not include it.

1. Install [Python 3 for Windows](https://www.python.org/downloads/windows/), [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools), and the appropriate MediaTek USB driver. Download `antumbra.exe` **v1.1.0** from [Penumbra's official release](https://github.com/shomykohai/penumbra/releases/tag/v1.1.0). The app verifies SHA-256 `d7f12b2d03687c79bb24cccd01e96cc5a9fb960fb9de42470b74ab788c61ecbb` before running it.
2. Double-click `run_windows.cmd` for the GUI. To build a standalone `.exe` on Windows, install PyInstaller using `py -3 -m pip install pyinstaller` and double-click `build_windows.cmd`; the result is `dist\tclrootN.exe`. The `.exe` has not been built or tested on a Windows device here.
3. Connect the 9469X tablet with USB debugging enabled and authorize the PC. Select **Identify tablet (ADB)** while Android is running. Back up personal data and keep original firmware.
4. Power off the tablet and enter MediaTek preloader USB mode. Select **Antumbra diagnostic**. The offline release selects the bundled executable automatically; source users may need to select the official `antumbra.exe`. The app runs `pgpt` with the model-matched DA/AUTH. Review the chip and partition information returned by the device. It must report `compatible_probe: true`, including MT6789 and `seccfg`.
5. Reconnect the same tablet in preloader mode and use **Back up seccfg**. Save this file somewhere safe. The app requires a complete 524288-byte backup with a verified SHA-256 before it offers the write command. Never send this backup to others.
6. Reconnect the same tablet in preloader mode. **Unlock seccfg** executes `antumbra.exe seccfg unlock --da ... --auth ...` after file hash checks, backup verification, and explicit confirmation. Use **Verify fastboot unlock** after rebooting into fastboot. A zero exit code alone does not prove it is unlocked. The USB connection itself cannot establish model identity in preloader mode; verify it is the same tablet.
7. Only after a demonstrated full bootloader unlock, patch the matching stock image in Magisk and use the guarded fastboot flash step.

Antumbra's authors warn that `seccfg` does not unlock every OEM and that DA extensions must load. Errors `0x7024` or `0x7017` indicate signature/auth issues; do not substitute another model's DA. Bootloader changes can wipe data or prevent boot.

## Mac app

Install [Python 3 for macOS from python.org](https://www.python.org/downloads/macos/) (includes Tkinter) and [Android SDK Platform-Tools for Mac](https://developer.android.com/tools/releases/platform-tools). Install the latter in `~/Library/Android/sdk/platform-tools`, `/opt/homebrew/bin`, `/usr/local/bin`, or your shell PATH. From Terminal on your Mac:

```sh
sh build_macos_app.sh
open dist/tclrootN.app
```

The build script creates `dist/tclrootN.app`, a macOS application bundle that launches the Python GUI; Python and Android Platform-Tools are external prerequisites. The bundle is unsigned and has not been tested on macOS hardware. If macOS blocks a downloaded archive, use Finder → right-click → Open after reviewing the source.

### Root sequence

1. Enable USB debugging; connect the 11 Plus and accept the authorization on the tablet. Use **Identify tablet (ADB)**. Back up data and save the exact stock firmware before proceeding.
2. Establish a real unlocked bootloader using a procedure demonstrated for *your exact 9469X variant*. The [Reddit guide](https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/) does not confirm this model; neither the OEMBIN byte change nor ECID method is enabled as an automatic flash here.
3. Extract the original `boot.img` or `init_boot.img` from the same firmware build. Patch it using [Magisk's official installation instructions](https://topjohnwu.github.io/Magisk/install.html) **on the tablet**. Copy the resulting `magisk_patched*.img` to your Mac. Determine which partition Magisk patched. Never patch an image from another model or build.
4. Boot to bootloader fastboot on the same tablet. Select **Verify fastboot unlock**, then **Flash patched Magisk image**. The app checks the serial, unlocked status and fastboot mode before flashing `boot` or `init_boot`, with explicit confirmation. Reboot manually and confirm root in Magisk. If the serial differs, the app blocks flashing.

This is not one-click root for a locked tablet. The root path cannot be completed until its bootloader is actually unlocked. Unlocking typically erases user data; keep the original image and a usable recovery path.

## Run

Install Python 3.10+ (including Tkinter for the GUI) and [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). On Windows, install the appropriate OEM USB driver and add platform-tools to PATH. On Debian/Ubuntu the GUI may require `python3-tk`.

```sh
python app.py
python tclroot.py --help
python tclroot.py probe --mode adb
python tclroot.py probe --mode fastboot
python -m unittest discover -s tests -v
```

The GUI offers ADB and fastboot diagnostics, local firmware inventory, SHA-256 and byte-pattern inspection, PLLK log analysis, ECID little-endian conversion, guarded local image patching, guarded Magisk image flashing and report export. ADB needs USB debugging and the user's authorization. Enter fastboot manually if available.

## Research notes / workflow

Source: [GamingMK's Reddit thread](https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/). This is community research, not a verified 9469X procedure.

1. Record model, firmware fingerprint and verified boot state. Make personal data backups and obtain matching stock recovery firmware before considering modifications. Do not use firmware from a similarly named model.
2. Inventory the downloaded firmware directory. The thread describes TCL Mobile Upgrade's partition mappings in scatter files (.sca or newer XML variants); filenames may not match partition names. Verify the exact storage variant and actual mapping. The toolkit lists files but does not rewrite scatter files.
3. Inspect an original OEMBIN dump and compare it with the source author's research. The author corrected the proposed value to `7B3C01`, not `19BA02`. No offset or original bytes have been validated for 9469X. Do not treat a matching byte pattern as proof. Local copy patching requires an independently verified offset, source SHA-256 and exact original bytes; the original is untouched. No automatic truncation or partition substitution.
4. The thread reports partial unlock on a TCL 40 NXTPAPER, not on an 11 Plus. A reported `ro.boot.flash.locked=0` alone does not establish full bootloader unlock. Compare the fastboot unlock and verified boot states as well.
5. The thread proposes searching PLLK logs / LK for an ECID allowlist. The log analyzer displays candidate context, not validated unlock codes. The ECID converter only converts decimal to little-endian hex. Do not assume an allowlist exists on the tablet.
6. Magisk flashing is possible only after a real unlock is demonstrated and the correct stock boot/init_boot image and recovery procedure are known. Do not flash generic images or disable AVB blindly. [Official Magisk instructions](https://topjohnwu.github.io/Magisk/install.html).

Official model support: https://www.tcl.com/global/en/support-mobile/model/tcl-nxtpaper-11-plus

A separate [community report](https://www.reddit.com/r/nxtpaper/comments/1wwkc0d/tcl_mobile_upgrade_is_crash_when_connect_nxtpaper/) describes Mobile Upgrade crashing for 9469X2. Recovery cannot be assumed available. Bootloader unlocking may wipe data, reduce device integrity, affect Widevine/Netflix playback, and cause an unrecoverable boot failure. Do not relock with modified partitions.

## Compatibility status

| Device | Status |
|---|---|
| NXTPAPER 11 Plus 9469X / X1 / X2 | Untested on hardware; root not confirmed |
| TCL 40 NXTPAPER | Partial unlock reported by community; not tested by this project |
| Other TCL models | Not supported or tested |

## Project files

- `app.py`: Tkinter GUI
- `tclroot.py`: CLI and core
- `tests/`: synthetic unit tests; no device required

Reports are stored locally. Review them before sharing; firmware fingerprints and logs can contain device information. Do not publish proprietary firmware or service credentials.

## Research och dokumentation (docs/)

Projektets sammanställda research ligger i `docs/`. **Inget externt material är
verifierat** – behandla firmware, DA/AUTH/Firehose, scatter och EXE-filer som
otillförlitliga tills de granskats.

- [`docs/resurser.md`](docs/resurser.md) – samtliga länkar från Reddit-tråden, ordnade.
- [`docs/fynd.md`](docs/fynd.md) – tekniska fynd (OEMBIN `7B3C01`, PROINFO, PLLK/ECID, SP Flash Tool).
- [`docs/verktyg.md`](docs/verktyg.md) – open source-verktyg (mtkclient, antumbra, qdl/edl, Magisk, DSU).
- [`docs/antumbra.md`](docs/antumbra.md) – antumbra/penumbra CLI-referens (verbatim) + varningar.
- [`docs/firmware.md`](docs/firmware.md) – firmware-länkar (TCL Tab 8 9048S m.fl.).
- [`docs/upstream.md`](docs/upstream.md) – upstream-noteringar.

### Minnes-/kontextfiler

- [`CLAUDE.md`](CLAUDE.md) – stående instruktioner och arbetssätt.
- [`SNAPSHOT.md`](SNAPSHOT.md) – aktuell arkitektur-blueprint.
- [`BACKLOG.md`](BACKLOG.md) – buggar, idéer och `>RESUME HERE`.

### Legacy-appar

`mac-app/` och `win-app/` är tidigare fristående GUI-prototyper (tkinter). De är
**ersatta** av den enhetliga portable-appen (`app.py` / `tclroot.py`) ovan, men
ligger kvar som referens tills de tas bort.
