# Upstream projects

The GamingMK Reddit thread (https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/) directly links to https://github.com/vehoelite/tcl-fota-tool.

The project is distributed as https://pypi.org/project/tcl-fw/ (4.5.2, published 2026-11-24; MIT license, Python >=3.9). Its documented capabilities include TCL/REVVL firmware discovery/download, MediaTek MBN header inspection and decryption, and signature verification. It credits Littlenine Ennea, vehoelite, and predecessor protocol research. See upstream documentation for supported devices and modes.

Proposed integration: optional independent dependency for locating matching stock firmware, followed by manual confirmation of model/CUREF/build and local inventory/hash checks in tclrootN. Do not copy upstream code or automatically run unverified downloads. No upstream dependency is currently installed or invoked by tclrootN.

Compatibility with 9469X, 9469X1 and 9469X2 is unconfirmed. Direct GitHub page retrieval timed out during this review; PyPI metadata and indexed documentation were accessible. No confirmed bootloader unlock or root procedure for these models was found.

Antumbra is Penumbra's CLI. The GUI invokes an independently downloaded official Antumbra 1.1.0 executable and checks its hash. It has not been tested on a physical NXTPAPER 11. Model-specific DA/AUTH files are cataloged in `assets/manifest.json`; the original 410 MB archive contains many unrelated TCL models and is not committed. The Reddit report of unlocking a NXTPAPER 14 did not publish the exact command, so `seccfg unlock` in this app remains an inference from Antumbra's documentation.
