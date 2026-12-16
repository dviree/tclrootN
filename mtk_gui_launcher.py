"""Launcher for upstream MTKClient GUI, with a device-free UI smoke test."""
import os
import sys
import traceback

def main():
    # Set before importing Qt or upstream GUI. The console build is launched
    # without a console window by tclrootN, with stdout/stderr redirected.
    testing = len(sys.argv) == 3 and sys.argv[1] == "--ui-self-test"
    if testing:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
    import mtk_gui
    if testing:
        from pathlib import Path
        from PySide6.QtWidgets import QApplication, QMainWindow
        from mtkclient.gui.main_gui import Ui_MainWindow
        app = QApplication([])
        window = QMainWindow()
        ui = Ui_MainWindow()
        ui.setupUi(window)
        window.show()
        app.processEvents()
        window.close()
        app.processEvents()
        app.quit()
        Path(sys.argv[2]).write_text("gui-ok", encoding="utf-8")
    else:
        mtk_gui.main()
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
    except Exception:
        traceback.print_exc()
        exit_code = 1
    sys.exit(exit_code)
