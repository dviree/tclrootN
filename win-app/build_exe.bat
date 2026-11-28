@echo off
REM Bygger en fristaende TCLRootHelper.exe med PyInstaller.
REM Kräver: pip install pyinstaller
setlocal
cd /d "%~dp0"

where pyinstaller >nul 2>&1
if not %errorlevel%==0 (
    echo PyInstaller saknas. Installerar...
    python -m pip install pyinstaller || goto :fail
)

pyinstaller --noconfirm --windowed --onefile ^
    --name "TCLRootHelper" ^
    --add-data "tclroot;tclroot" ^
    app.py || goto :fail

echo.
echo Klart: dist\TCLRootHelper.exe
goto :eof

:fail
echo Bygget misslyckades.
pause
exit /b 1
