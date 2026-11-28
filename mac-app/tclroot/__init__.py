"""TCL Root Helper — guidad orkestrerare för att låsa upp och rota TCL-enheter.

Appen utför ingen magi: den driver riktiga verktyg (adb/fastboot, mtkclient,
qdl, Magisk) och guidar genom stegen. Faktisk rooting kräver en upplåst
bootloader, vilket på TCL är enhetsspecifikt och fortfarande overifierat.
"""

__version__ = "0.1.0"
__all__ = ["runner", "tools", "device", "steps"]
