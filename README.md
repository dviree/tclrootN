# tclrootN

Experimental desktop and CLI research toolkit for the TCL NXTPAPER 11 Plus (9469X, 9469X1, 9469X2). **Not a confirmed root or unlock tool. No automatic flashing.** Only use with a device you own. No firmware, credentials, signed service loaders or vendor binaries are bundled.

## Run

Install Python 3.10+ (including Tkinter for the GUI) and [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). On Windows, install the appropriate OEM USB driver and add platform-tools to PATH. On Debian/Ubuntu the GUI may require `python3-tk`.

```sh
python app.py
python tclroot.py --help
python tclroot.py probe --mode adb
python tclroot.py probe --mode fastboot
python -m unittest discover -s tests -v
```

The GUI offers ADB and fastboot read-only diagnostics, local firmware inventory, SHA-256 and byte-pattern inspection, PLLK log analysis, ECID little-endian conversion, guarded local image patching and report export. It never reboots, unlocks or writes to a connected tablet. ADB needs USB debugging and the user's authorization. Enter fastboot manually if available.

## Research notes / workflow

Source: [GamingMK's Reddit thread](https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/). This is community research, not a verified 9469X procedure.

1. Record model, firmware fingerprint and verified boot state. Make personal data backups and obtain matching stock recovery firmware before considering modifications. Do not use firmware from a similarly named model.
2. Inventory the downloaded firmware directory. The thread describes TCL Mobile Upgrade's partition mappings in scatter files (.sca or newer XML variants); filenames may not match partition names. Verify the exact storage variant and actual mapping. The toolkit lists files but does not rewrite scatter files.
3. Inspect an original OEMBIN dump and compare it with the source author's research. The author corrected the proposed value to `7B3C01`, not `19BA02`. No offset or original bytes have been validated for 9469X. Do not treat a matching byte pattern as proof. Local copy patching requires an independently verified offset, source SHA-256 and exact original bytes; the original is untouched. No automatic truncation or partition substitution.
4. The thread reports partial unlock on a TCL 40 NXTPAPER, not on an 11 Plus. A reported `ro.boot.flash.locked=0` alone does not establish full bootloader unlock. Compare the fastboot unlock and verified boot states as well.
5. The thread proposes searching PLLK logs / LK for an ECID allowlist. The log analyzer displays candidate context, not validated unlock codes. The ECID converter only converts decimal to little-endian hex. Do not assume an allowlist exists on the tablet.
6. Magisk is a possible later step only after a real unlock is demonstrated and the correct stock boot/init_boot image and recovery procedure are known. Do not flash generic images or disable AVB blindly. [Official Magisk instructions](https://topjohnwu.github.io/Magisk/install.html).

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
