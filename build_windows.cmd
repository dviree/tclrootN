@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_mtkclient.ps1"
if errorlevel 1 exit /b 1
py -3 windows_tools.py
if errorlevel 1 exit /b 1
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name tclrootN-Offline-AIO --add-data "assets;assets" --add-data "bundled_tools;bundled_tools" app.py
if errorlevel 1 (
  echo Build failed. Install Python 3 and run: py -3 -m pip install pyinstaller
  pause
  exit /b 1
)
echo Built dist\tclrootN-Offline-AIO.exe
pause
