"""MTKClient integration for a user's own identified tablet."""
import os
import queue
import re
import subprocess
import threading
import time
from pathlib import Path
import windows_tools
import tclroot as core

def executable():
    p = windows_tools.tools_dir() / "mtkclient" / "mtkclient.exe"
    if not p.is_file():
        raise RuntimeError("Embedded MTKClient missing. Use Check Windows tools or obtain the new release.")
    return p

def command(args, da, auth, output, timeout=180, cancel=None):
    for p in (Path(da), Path(auth)):
        if core.ASSET_HASHES.get(p.name) != core.file_sha256(p):
            raise ValueError("DA/AUTH hash mismatch: " + p.name)
    exe = executable()
    cmd = [str(exe), *args, "--loader", str(da), "--auth", str(auth)]
    output("MTKClient: " + " ".join(args) + "\nConnect the powered-off tablet in preloader mode; no buttons for MT6789.\n")
    lines = []
    pending = queue.Queue()
    cwd = exe.parent
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    with subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace",
                          bufsize=1, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) as p:
        def reader():
            try:
                for line in p.stdout:
                    pending.put(line)
            finally:
                pending.put(None)
        threading.Thread(target=reader, daemon=True).start()
        deadline = time.monotonic() + timeout
        try:
            while True:
                if cancel is not None and cancel.is_set():
                    raise RuntimeError("Diagnostic cancelled.")
                if time.monotonic() > deadline:
                    raise RuntimeError("MTKClient timed out. Check USB driver and preloader connection.")
                try:
                    line = pending.get(timeout=0.2)
                except queue.Empty:
                    continue
                if line is None:
                    break
                lines.append(line)
                output(line)
            rc = p.wait(timeout=10)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
    return {"exit_code": rc, "output": "".join(lines)}

def diagnostic(da, auth, identity, output, cancel):
    if not identity or not identity.get("target_model"):
        raise ValueError("Identify the target 9469X in ADB first.")
    result = command(["printgpt"], da, auth, output, cancel=cancel)
    text = result["output"]
    result["compatible_probe"] = (result["exit_code"] == 0 and
        bool(re.search(r"\\bMT6789\\b", text, re.I)) and
        bool(re.search(r"\\bseccfg\\b", text, re.I)))
    result.update(model=identity["properties"]["ro.product.model"], serial=identity["serial"],
                  checked_at=time.time())
    return result

def require_probe(identity, probe):
    if not identity or not identity.get("target_model") or not probe or not probe.get("compatible_probe"):
        raise ValueError("Successful MTKClient diagnostic required.")
    if probe.get("serial") != identity["serial"] or time.time()-probe.get("checked_at", 0)>1800:
        raise ValueError("Run diagnostics again for the same device.")

def backup(da, auth, identity, probe, filename, output):
    require_probe(identity, probe)
    p = Path(filename).resolve()
    if p.exists() or p.suffix.lower() != ".bin" or not p.parent.is_dir():
        raise ValueError("Select a new .bin backup file.")
    result = command(["r", "seccfg", str(p)], da, auth, output)
    if result["exit_code"] or not p.is_file() or p.stat().st_size != 0x80000:
        raise RuntimeError("Backup failed or partition size differs; unlock not permitted.")
    return {"file": str(p), "sha256": core.file_sha256(p), "serial": identity["serial"], "checked_at": time.time()}

def unlock(da, auth, identity, probe, saved, phrase, output):
    require_probe(identity, probe)
    if not saved or saved.get("serial") != identity["serial"] or time.time()-saved.get("checked_at",0)>1800:
        raise ValueError("Recent MTKClient backup required.")
    p = Path(saved["file"])
    if not p.is_file() or p.stat().st_size != 0x80000 or core.file_sha256(p) != saved["sha256"]:
        raise ValueError("Backup changed or is incomplete.")
    if phrase != "UNLOCK 9469X":
        raise ValueError("Unlock not confirmed.")
    result = command(["da", "seccfg", "unlock"], da, auth, output)
    result["note"] = "Experimental. Verify fastboot unlock; exit code alone is not proof."
    return result
