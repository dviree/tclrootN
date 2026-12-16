"""Launch separately frozen helpers without inheriting the AIO bootloader state."""
import os
import subprocess
import sys

def child_env():
    env = os.environ.copy()
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    return env

def stop_tree(process):
    """Stop only this tool's process tree (onefile can have a child process)."""
    if process.poll() is not None:
        return
    if sys.platform == "win32":
        try:
            subprocess.run(
                [os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "taskkill.exe"),
                 "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=10, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError):
            pass
    if process.poll() is None:
        process.kill()
    process.wait(timeout=10)
