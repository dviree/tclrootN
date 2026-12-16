"""Strict, device-free self-test with persistent progress/error log."""
import subprocess
import traceback
from pathlib import Path
import windows_tools
import mtk_tools
import usb_tools
from child_process import child_env, stop_tree

def run_logged(args, log, timeout):
    log.write("Running: " + Path(args[0]).name + "\n")
    log.flush()
    with subprocess.Popen(args, cwd=str(Path(args[0]).parent), env=child_env(),
                          stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) as process:
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            stop_tree(process)
            raise RuntimeError(Path(args[0]).name + " timed out")
        if code:
            raise RuntimeError(f"{Path(args[0]).name} exited with code {code}")
    log.write("Passed\n")
    log.flush()

def self_test(marker):
    marker = Path(marker).resolve()
    marker.unlink(missing_ok=True)
    with marker.with_suffix(".log").open("w", encoding="utf-8", buffering=1) as log:
        try:
            log.write("Extracting and verifying embedded tools\n")
            result = windows_tools.install_bundled()
            for tool in ("adb", "fastboot", "antumbra"):
                run_logged([result[tool], "--version"], log, 30)
            run_logged([str(mtk_tools.executable()), "--help"], log, 60)
            gui_marker = marker.with_name("mtk-gui-ok.txt")
            gui_marker.unlink(missing_ok=True)
            run_logged([str(windows_tools.tools_dir() / "mtkclient" / "mtk_gui.exe"),
                        "--ui-self-test", str(gui_marker)], log, 90)
            if not gui_marker.is_file() or gui_marker.read_text(encoding="utf-8") != "gui-ok":
                raise RuntimeError("MTKClient GUI did not create its success marker")
            log.write("Checking native USB enumeration (no device required)\n")
            usb_tools.fast_usb_snapshot()
            marker.write_text("offline-ok", encoding="utf-8")
            log.write("All offline checks passed\n")
            return 0
        except Exception:
            traceback.print_exc(file=log)
            return 1
