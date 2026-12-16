"""Stream subprocess logs without opening a console window."""
import queue
import subprocess
import threading
import time

def run_live(args, cwd, output, timeout=180, cancel=None,
             idle_notice="Still waiting for the tablet over USB (preloader/BROM). Keep it powered off and connected; press Cancel to stop.",
             idle_interval=10):
    pending = queue.Queue()
    lines = []
    with subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, errors="replace", bufsize=1,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) as p:
        def reader():
            try:
                for line in p.stdout:
                    pending.put(line)
            finally:
                pending.put(None)
        threading.Thread(target=reader, daemon=True).start()
        deadline = time.monotonic() + timeout
        last_beat = time.monotonic()
        try:
            while True:
                if cancel is not None and cancel.is_set():
                    raise RuntimeError("Diagnostic cancelled.")
                if time.monotonic() >= deadline:
                    raise RuntimeError("Tool timed out. Check the USB connection and driver.")
                try:
                    line = pending.get(timeout=0.2)
                except queue.Empty:
                    if idle_notice and time.monotonic() - last_beat >= idle_interval:
                        output(idle_notice + "\n")
                        last_beat = time.monotonic()
                    continue
                if line is None:
                    break
                last_beat = time.monotonic()
                lines.append(line)
                output(line)
            rc = p.wait(timeout=10)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
    return rc, "".join(lines).strip()
