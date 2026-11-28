"""TCL Root Helper (Windows) — guidad orkestrerare för TCL-upplåsning/root.

Appen utför ingen magi: den driver riktiga verktyg (adb/fastboot, mtkclient,
edl, Magisk, antumbra) och guidar genom stegen. Faktisk rooting kräver en
upplåst bootloader, vilket på TCL är enhetsspecifikt och ofta overifierat.
"""

__version__ = "0.1.0"
__all__ = ["runner", "tools", "device", "steps"]
