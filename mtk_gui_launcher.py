"""Launcher for upstream MTKClient GUI, with a device-free UI smoke test."""
import sys
import mtk_gui

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--ui-self-test":
        import os
        from pathlib import Path
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication, QMainWindow
        from mtkclient.gui.main_gui import Ui_MainWindow
        app = QApplication([])
        window = QMainWindow()
        ui = Ui_MainWindow()
        ui.setupUi(window)
        window.show()
        app.processEvents()
        Path(sys.argv[2]).write_text("gui-ok", encoding="utf-8")
        window.close()
        app.quit()
    else:
        mtk_gui.main()
