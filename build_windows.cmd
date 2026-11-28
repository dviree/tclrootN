@echo off
cd /d "%~dp0"
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name tclrootN --add-data "assets;assets" app.py
if errorlevel 1 (
  echo Build failed. Install Python 3 and run: py -3 -m pip install pyinstaller
  pause
  exit /b 1
)
echo Built dist\tclrootN.exe
pause
