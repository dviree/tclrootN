#!/usr/bin/env python3
"""TCL Root Helper — macOS GUI.

Kör med:  python3 app.py
Kräver macOS Python med tkinter (följer med python.org-bygget och Homebrew
python-tk). Appen driver riktiga verktyg; den utför ingen magi.
"""
from __future__ import annotations

import queue
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tclroot import device, steps, tools


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("TCL Root Helper")
        self.geometry("820x620")
        self.minsize(720, 520)

        self._log_queue: queue.Queue[str] = queue.Queue()
        self._dev: device.Device = device.Device(device.Mode.NONE)
        self._patched_img: str | None = None
        self._da_path: str | None = None

        self._build_ui()
        self.after(100, self._drain_log)
        self._log("Välkommen. Varning: rooting kan bricka enheten och radera data.")
        self._log("Börja med att kontrollera verktyg och ansluta enheten.\n")
        self._refresh_tools()

    # ---- UI -------------------------------------------------------------
    def _build_ui(self) -> None:
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="TCL Root Helper", font=("Helvetica", 18, "bold")).pack(side="left")
        self.status_var = tk.StringVar(value="Ingen enhet")
        ttk.Label(top, textvariable=self.status_var, foreground="#555").pack(side="right")

        # Verktygsrad
        toolbar = ttk.Frame(self, padding=(10, 0))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="Kontrollera verktyg", command=self._refresh_tools).pack(side="left")
        ttk.Button(toolbar, text="Upptäck enhet", command=self._detect).pack(side="left", padx=4)
        self.tools_var = tk.StringVar(value="")
        ttk.Label(toolbar, textvariable=self.tools_var, foreground="#777").pack(side="left", padx=10)

        # Stegknappar
        steps_frame = ttk.LabelFrame(self, text="Root-flöde", padding=10)
        steps_frame.pack(fill="x", padx=10, pady=8)
        buttons = [
            ("1. Till bootloader", self._reboot_bootloader),
            ("2. Kontrollera lås", self._check_unlock),
            ("3. Lås upp (fastboot)", self._unlock),
            ("3b. Lås upp (MTK)", self._unlock_mtk),
            ("3c. Välj DA-fil", self._choose_da),
            ("3d. Lås upp (antumbra)", self._unlock_antumbra),
            ("4. Patcha boot (guide)", self._patch_guide),
            ("5. Välj patchad img", self._choose_img),
            ("6. Flasha boot", self._flash),
            ("7. Starta om", self._reboot),
        ]
        for i, (label, cmd) in enumerate(buttons):
            b = ttk.Button(steps_frame, text=label, command=cmd)
            b.grid(row=i // 5, column=i % 5, sticky="ew", padx=4, pady=4)
        for c in range(5):
            steps_frame.columnconfigure(c, weight=1)

        # Loggruta
        log_frame = ttk.LabelFrame(self, text="Logg", padding=6)
        log_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log_text = tk.Text(log_frame, wrap="word", height=18, bg="#111", fg="#0f0",
                                insertbackground="#0f0", font=("Menlo", 11))
        self.log_text.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scroll.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scroll.set, state="disabled")

    # ---- logg ----------------------------------------------------------
    def _log(self, line: str) -> None:
        self._log_queue.put(line)

    def _drain_log(self) -> None:
        try:
            while True:
                line = self._log_queue.get_nowait()
                self.log_text.configure(state="normal")
                self.log_text.insert("end", line + "\n")
                self.log_text.see("end")
                self.log_text.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(100, self._drain_log)

    # ---- bakgrundskörning ----------------------------------------------
    def _run_async(self, fn, *args) -> None:
        def worker():
            try:
                result = fn(*args)
                if isinstance(result, steps.StepResult):
                    self._log(("✅ " if result.ok else "⚠️ ") + result.message)
            except Exception as exc:  # pragma: no cover - GUI-skydd
                self._log(f"❌ Fel: {exc}")
        threading.Thread(target=worker, daemon=True).start()

    # ---- handlingar -----------------------------------------------------
    def _refresh_tools(self) -> None:
        status = tools.tool_status()
        parts = []
        for name, info in status.items():
            mark = "✓" if info["found"] else "✗"
            parts.append(f"{mark} {name}")
        self.tools_var.set("   ".join(parts))
        missing = tools.missing_required()
        if missing:
            hints = "\n".join(f"  • {t.name}: {t.install_hint}" for t in missing)
            self._log("Saknade nödvändiga verktyg:\n" + hints)

    def _detect(self) -> None:
        def do():
            self._dev = device.detect(log=self._log)
            if self._dev.connected:
                self.status_var.set(f"{self._dev.mode.value}: {self._dev.serial}")
                self._log(f"Hittade enhet i {self._dev.mode.value}-läge: {self._dev.serial}")
                if self._dev.mode is device.Mode.ADB:
                    props = device.read_props(self._dev.serial, log=None)
                    model = props.get("ro.product.model", "okänd")
                    plat = device.guess_platform(props)
                    self._log(f"Modell: {model} · plattform: {plat}")
            else:
                self.status_var.set("Ingen enhet")
                self._log("Ingen enhet hittad. Kontrollera kabel, USB-felsökning och drivrutiner.")
        self._run_async(do)

    def _reboot_bootloader(self) -> None:
        self._run_async(steps.reboot_bootloader, self._dev, self._log)

    def _check_unlock(self) -> None:
        self._run_async(steps.check_unlock_state, self._log)

    def _unlock(self) -> None:
        if not messagebox.askyesno(
            "Lås upp bootloader",
            "Upplåsning RADERAR all data på enheten och kan upphäva garantin.\n"
            "Fortsätta?",
        ):
            return
        self._run_async(steps.unlock_bootloader, self._log)

    def _unlock_mtk(self) -> None:
        if not messagebox.askyesno(
            "Lås upp (MediaTek)",
            "MTK seccfg unlock RADERAR all data. Enheten ska vara i BROM/preloader.\n"
            "Fortsätta?",
        ):
            return
        self._run_async(steps.unlock_mediatek, self._log)

    def _choose_da(self) -> None:
        path = filedialog.askopenfilename(
            title="Välj DA-fil (Download Agent)",
            filetypes=[("Binary/DA", "*.bin *.da"), ("Alla filer", "*.*")],
        )
        if path:
            self._da_path = path
            self._log(f"Vald DA-fil: {path}")

    def _unlock_antumbra(self) -> None:
        if not self._da_path:
            messagebox.showwarning("Ingen DA-fil", "Välj en DA-fil först (steg 3c).\n"
                                   "Se docs/antumbra.md och resurser.md för var du hittar den.")
            return
        if not messagebox.askyesno(
            "Lås upp (antumbra)",
            "antumbra seccfg unlock RADERAR all data. Enheten ska vara i BROM/preloader.\n"
            "OBS: UsbDk stöds INTE – använd WinUSB/LibUSB via Zadig.\n"
            "Fortsätta?",
        ):
            return
        self._run_async(steps.unlock_antumbra, self._da_path, self._log)

    def _patch_guide(self) -> None:
        res = steps.patch_instructions()
        self._log(res.message)

    def _choose_img(self) -> None:
        path = filedialog.askopenfilename(
            title="Välj patchad boot.img",
            filetypes=[("Disk-image", "*.img"), ("Alla filer", "*.*")],
        )
        if path:
            self._patched_img = path
            self._log(f"Vald img: {path}")

    def _flash(self) -> None:
        if not self._patched_img:
            messagebox.showwarning("Ingen fil", "Välj en patchad boot.img först (steg 5).")
            return
        if not messagebox.askyesno("Flasha boot", f"Flasha {self._patched_img} till boot?"):
            return
        self._run_async(steps.flash_boot, self._patched_img, self._log)

    def _reboot(self) -> None:
        self._run_async(steps.reboot, self._log)


def main() -> int:
    try:
        app = App()
    except tk.TclError as exc:
        print(f"Kunde inte starta GUI (tkinter): {exc}", file=sys.stderr)
        print("Installera tkinter: brew install python-tk", file=sys.stderr)
        return 1
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
