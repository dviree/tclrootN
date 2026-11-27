# Upstream projects

The GamingMK Reddit thread (https://www.reddit.com/r/androidroot/comments/1n5ptjm/guide_to_unlocking_tcl_devices_and_additional_info/) directly links to https://github.com/vehoelite/tcl-fota-tool.

The project is distributed as https://pypi.org/project/tcl-fw/ (4.5.2, published 2026-11-24; MIT license, Python >=3.9). Its documented capabilities include TCL/REVVL firmware discovery/download, MediaTek MBN header inspection and decryption, and signature verification. It credits Littlenine Ennea, vehoelite, and predecessor protocol research. See upstream documentation for supported devices and modes.

Proposed integration: optional independent dependency for locating matching stock firmware, followed by manual confirmation of model/CUREF/build and local inventory/hash checks in tclrootN. Do not copy upstream code or automatically run unverified downloads. No upstream dependency is currently installed or invoked by tclrootN.

Compatibility with 9469X, 9469X1 and 9469X2 is unconfirmed. Direct GitHub page retrieval timed out during this review; PyPI metadata and indexed documentation were accessible. No confirmed bootloader unlock or root procedure for these models was found.

Other tools mentioned by name in the thread include MTKClient and Penumbra; these are not validated for the target tablet. The thread also links archives of vendor service files, which are not bundled here. 
